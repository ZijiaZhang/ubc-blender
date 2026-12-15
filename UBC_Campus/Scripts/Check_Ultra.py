"""Read full-size Godot capture PNGs at Library Garden. Write only Comparison.json."""
from pathlib import Path
import json
import re
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'Documentation/Previews/Ultra'
STAGES = ['01_Original', '02_DirectLightingFixed', '03_ShadowsImproved',
          '04_GlobalIllumination', '05_AmbientOcclusion', '06_MaterialsCorrected',
          '07_VegetationImproved', '08_AtmosphereImproved', '09_FinalDaytime',
          '10_FinalSunset', '11_FinalNight', '12_FinalRain']
TESTS = ['OriginalWithSite','MatchedNoGeometry','Morning','Sunrise','Noon','Cloud','Golden','Sunset','Blue','Night','Rain','Ambient30','Ambient45','Ambient60','Autumn','NoAO','NoGI','NoSSIL',
         'Debug_Final','Debug_Shadow','Debug_Albedo','Debug_Sky','Debug_Direct',
         'Debug_GI','Debug_Roughness','Debug_Normals','Fill30','Fill45','Fill60']
# Coordinates refer to the full 2560 x 1440 locked frame. Exclude the sky, bevels
# and foreground crossing rails from the small light/dark reference samples.
BOXES = {
    'clock_concrete': (660,491,692,842),
    'clock_louvre_area': (665,408,722,455),
    'ikb_stone': (783,679,1062,850),
    'ikb_white': (1284,737,1346,749),
    'ikb_glass': (1133,727,1268,790),
    'ikb_recess': (979,766,992,787),
    'ikb_sun': (869,761,896,787),
    'foliage': (214,694,367,843),
    'canopy_shade': (1780,554,1809,631),
    'lawn': (307,940,580,960),
    'terrace_or_pond': (1036,1208,1119,1232),
    'sky': (276,230,443,321),
}
AA_PATCHES = {
    'ikb': (776,658,1066,850), 'clock': (650,320,750,462),
    'panes': (1134,726,1268,790), 'foliage': (210,680,390,844),
}
SRGB = np.arange(256, dtype=np.float32)/255.
LINEAR = np.where(SRGB <= .04045, SRGB/12.92, ((SRGB+.055)/1.055)**2.4)
WEIGHTS = np.array([.2126,.7152,.0722],dtype=np.float32)


def number(v):
    return round(float(v),5)


def region_views(rgb, scale):
    def box(bounds):
        a,b,c,d=(round(v*scale) for v in bounds)
        return rgb[b:d,a:c]
    for key, rect in BOXES.items():
        yield key,box(rect)
    def masked(bounds,test):
        a,b,c,d=(round(v*scale) for v in bounds)
        y,x=np.ogrid[b:d,a:c]
        return rgb[b:d,a:c][test((x+.5)/scale,(y+.5)/scale)]
    yield 'clock_dial',masked((675,352,717,390),
          lambda x,y: ((x-696)/18)**2+((y-371)/15)**2<1.)
    yield 'front_rail',masked((48,1101,1288,1309),
          lambda x,y: (y>1253-.113*x)&(y<1306-.132*x))


def luminance(rgb):
    # Rec.709-weighted display codes for edge contrast (not radiance).
    return np.einsum('...c,c->...',rgb,WEIGHTS)


def measure(rgb):
    pix=rgb.reshape(-1,3)
    y=luminance(pix)
    # Fixed-width histograms avoid sorting 8 million UHD pixels per frame.
    hist=np.bincount(np.rint(y).astype(np.int32),minlength=256)
    p5,p50,p95,p99=np.searchsorted(hist.cumsum(),np.ceil(y.size*np.array([.05,.5,.95,.99])))
    means=pix.mean(axis=0)
    lin=np.array([(np.bincount(ch,minlength=256)@LINEAR)/len(ch) for ch in pix.T])
    return dict(pixels=y.size,mean_rgb=[number(x) for x in means],mean_y=number(y.mean()),
                linear_display_y=number(lin@WEIGHTS),std_y=number(y.std()),
                p05=int(p5),p50=int(p50),p95=int(p95),p99=int(p99),
                channel_clip_pct=number(100*np.mean(pix.max(axis=1)==255)),
                white_pct=number(100*np.mean(y>=250)),black_pct=number(100*np.mean(y<=5)))


def sharpness(patch):
    centre=patch[1:-1,1:-1]
    lap=patch[:-2,1:-1]+patch[2:,1:-1]+patch[1:-1,:-2]+patch[1:-1,2:]-4*centre
    grad=np.hypot(patch[1:-1,2:]-patch[1:-1,:-2],patch[2:,1:-1]-patch[:-2,1:-1])*.5
    return dict(laplacian_rms=number(np.sqrt(np.mean(lap*lap))),
                gradient_p95=number(np.percentile(grad,95)),contrast=number(patch.std()))


def aa_patch(rgb, scale, rect):
    x,y,u,v=(round(z*scale) for z in rect)
    a=luminance(rgb[y:v,x:u])
    if scale==1.5:
        # Area-weighted integration for the UHD reference metrics only.
        # Three input samples span two 1440p pixel footprints on each axis.
        for _ in range(2):
            t=a.reshape(a.shape[0],-1,3)
            a=((t[:,:,[0,2]]*2.+t[:,:,1:2])/3.).reshape(a.shape[0],-1).T
    return a


def numbers(s):
    return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',str(s))]


def camera_matches(meta,ref):
    if not ref or not meta:
        return None
    q=numbers(meta.get('eye',meta.get('pos','')))+numbers(meta.get('basis'))+numbers(meta.get('fov'))
    r=numbers(ref.get('pos'))+numbers(ref.get('basis'))+numbers(ref.get('fov'))
    return bool(len(q)==len(r)==13 and np.allclose(q,r,rtol=0.,atol=.0001))


def light_record(label,reports):
    if label=='01_Original' or label.startswith('Ambient'):
        base=reports.get('Original',{})
        data={k:base[k] for k in ('exposure','ambient','sun','sun_angles','bake') if k in base}
        if label.startswith('Ambient') and 'ambient' in data:
            data['ambient']=data['ambient']*int(label[7:])*.01
            data['inferred_from']='Build/UltraBaseVP.gd'
        return 'Original',data
    for source,d in reports.items():
        if isinstance(d.get(label),dict) and 'resolution' in d[label]:
            return source,d[label]
    return '',{}

def main():
    reports={}
    warnings=[]
    for path in sorted(OUT.glob('*.json')):
        if path.stem=='Comparison':
            continue
        try:
            d=json.loads(path.read_text(encoding='utf-8-sig'))
            if isinstance(d,dict):
                reports[path.stem]=d
        except (OSError,ValueError):
            warnings.append('Incomplete camera or settings report: '+path.name)
    rows={}
    patches={}
    labels=STAGES+TESTS+sorted(p.stem for p in OUT.glob('AA_*.png'))
    original=reports.get('Original',{})
    print('Frame                        mean    clock  stone   shade   dial99    rail99   rail clip%')
    for label in labels:
        path=OUT/(label+'.png')
        if not path.is_file():
            continue
        try:
            with Image.open(path) as im:
                width,height=im.size
                if im.size not in ((2560,1440),(3840,2160)) or im.mode not in ('RGB','RGBA'):
                    warnings.append('Skipped nonstandard capture: '+label)
                    continue
                rgb=np.asarray(im)[:,:,:3]
        except (ValueError,OSError):
            warnings.append('Skipped incomplete PNG: '+label)
            continue
        scale=width/2560.
        source,meta=light_record(label,reports)
        match=camera_matches(reports.get(source),original)
        if match is not True:
            warnings.append('Camera differs from original or unconfirmed: '+label)
        if meta.get('resolution',[width,height])!=[width,height]:
            warnings.append('Saved image size differs from metadata: '+label)
        rois={k:measure(p) for k,p in region_views(rgb,scale)}
        full=measure(rgb)
        row=dict(size=[width,height],camera_matches_original=match,source=source,
                 settings=meta,frame=full,regions=rois)
        rows[label]=row
        print(f"{label:27s} {full['mean_y']:6.1f}  {rois['clock_concrete']['mean_y']:6.1f} "
              f"{rois['ikb_stone']['mean_y']:6.1f}  {rois['ikb_recess']['mean_y']:6.1f} "
              f"{rois['clock_dial']['p99']:6d}  {rois['front_rail']['p99']:7d} "
              f"{rois['front_rail']['channel_clip_pct']:9.3f}", flush=True)
        if label.startswith('AA_'):
            patches[label]={k:aa_patch(rgb,scale,rect) for k,rect in AA_PATCHES.items()}
            row['sharpness']={k:sharpness(p) for k,p in patches[label].items()}
            row['benchmark']=reports.get(source,{}).get(label[3:],{})
        if label=='Debug_Shadow':
            # Tonemapping maps the white plateau below 255. Calibrate against
            # the broad sunlit shaft, excluding the sky holes of the belfry.
            plateau=rois['clock_concrete']['p95']
            if plateau>32:
                row['mask_reference_y']=plateau
                row['shadow_below_half_reference_pct']={
                    k:number(100*(luminance(region)<plateau*.5).mean())
                    for k,region in region_views(rgb,scale) if k not in ('sky','clock_louvre_area')}
            else:
                warnings.append('No reliable lit reference on clock shaft in shadow mask')
        del rgb
    aa={}
    for k,pats in patches.items():
        if k=='AA_UHD' or 'AA_UHD' not in patches:
            continue
        r=rows[k]
        if not r['camera_matches_original'] or not rows['AA_UHD']['camera_matches_original']:
            continue
        error={name:number(np.abs(p-patches['AA_UHD'][name]).mean()) for name,p in pats.items()}
        aa[k]=dict(mae_by_patch=error,
                   static_mae=number(np.mean([error[t] for t in ('clock','ikb','panes')])),
                   fps=r['benchmark'].get('fps'),gpu_ms=r['benchmark'].get('gpu_ms'),
                   cpu_render_ms=r['benchmark'].get('cpu_render_ms'))
    pairs=list(zip(STAGES,STAGES[1:]))+[(STAGES[0],STAGES[8])]
    pairs.extend((STAGES[0],x) for x in ['Ambient30','Ambient45','Ambient60','Autumn'])
    pairs.extend((x,'Debug_Final') for x in ['NoSSIL','NoAO','NoGI','Fill30','Fill45','Fill60'])
    pairs.extend([(STAGES[0],'MatchedNoGeometry'),('OriginalWithSite',STAGES[8]),('MatchedNoGeometry',STAGES[8])])
    pairs.append(('NoGI','NoSSIL'))  # isolates SDFGI while SSIL stays off
    deltas={}
    for old,new in pairs:
        if old not in rows or new not in rows:
            continue
        a,b=rows[old],rows[new]
        if a['size']!=b['size'] or not (a['camera_matches_original'] and b['camera_matches_original']):
            continue
        diff={k:number(b['regions'][k]['mean_y']-x['mean_y']) for k,x in a['regions'].items()}
        diff['frame']=number(b['frame']['mean_y']-a['frame']['mean_y'])
        deltas[new+' minus '+old]=diff
    report={
        'method':[
            'Only saved 2560x1440 and 3840x2160 PNGs from the locked Library Garden view. No synthetic stages.',
            'Y is weighted sRGB code value 0..255. linear_display_y uses inverse sRGB, not scene radiance.',
            'channel_clip_pct means any RGB code at 255. white_pct is Y>=250, black_pct Y<=5.',
            'Each 1440p box is x0,y0,x1,y1, end-exclusive. Clock ellipse and rail strip are defined in the script.',
            'Regions are fixed screen samples, not segmentation. Changes in visible geometry and weather can change content.',
            'The shadow metric is relative to the lit shaft after tone mapping. Belfry gaps include sky. A single frame cannot locate the complete clock ground shadow.',
            'AA compares edge response and mean absolute Y error on 1440p footprints. UHD uses area averages on matched patches. More high frequencies may indicate aliasing.',
            'UHD is a reference, not ground truth. Foliage moves during the benchmark and is excluded from static_mae. A single PNG cannot measure temporal stability.',
            'NoGI disables SDFGI and SSIL. Compare NoGI with NoSSIL for SDFGI alone.'
        ],
        'reference_camera':{k:original.get(k) for k in ('pos','basis','fov')},
        'boxes':BOXES,'aa_boxes':AA_PATCHES,'frames':rows,'delta_mean_y':deltas,
        'aa_vs_uhd':aa,'warnings':warnings}
    text=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)
    (OUT/'Comparison.json').write_text(text+'\n',encoding='utf8')
    print('AA vs UHD',json.dumps(aa))
    print('Compared',len(rows),'frames;',len(warnings),'warnings',warnings)


if __name__=='__main__':
    main()
