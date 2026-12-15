"""Selected crosswalks outside the four central sectors, Blender exterior only.

Preprocess in project .venv with --prepare. Blender build(scene) reads a compact
mesh cache. All geometry from UBC routes and our own campus TIN. OSM serves
as an independent veto against unmarked or indeterminate UBC crossings.
Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
"""
from pathlib import Path
import sys
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT/'Build'/'Crossings'
MODULE = '36 | Campus · Confirmed road crossings'
CREDIT = 'Map data © OpenStreetMap contributors · https://www.openstreetmap.org/copyright · ODbL 1.0'
sys.path.insert(0,str(ROOT/'Scripts'))


def _crosscheck(geo, paths):
    """Require both a marked OSM crossing node and a matching marked way."""
    import osmium
    import shapely as sh
    class Audit(osmium.SimpleHandler):
        def __init__(self):
            super().__init__()
            self.nodes=[]
            self.ways=[]

        def node(self,n):
            if n.tags.get('highway')=='crossing':
                xy = sh.Point(geo.project(np.array([[n.location.lon,n.location.lat]]))[0])
                self.nodes.append((n.id,xy,n.tags.get('crossing:markings'),n.tags.get('crossing')))

        def way(self,w):
            if w.tags.get('footway')=='crossing' or 'crossing:markings' in w.tags:
                points = np.array([(n.location.lon,n.location.lat) for n in w.nodes if n.location.valid()])
                if len(points)>1:
                    self.ways.append((w.id,sh.LineString(geo.project(points)),w.tags.get('crossing:markings'),w.tags.get('crossing')))
    audit = Audit()
    audit.apply_file(str(geo.REF/'GIS'/'OSM'/'ubc.osm.pbf'),locations=True)
    nodes = sh.STRtree([n[1] for n in audit.nodes])
    ways = sh.STRtree([w[1] for w in audit.ways])
    skip = sh.box(-260,-260,260,260)
    for path in paths.geoms:
        if not 5.<path.length<28. or path.intersects(skip):
            continue
        a,b = path.coords[0],path.coords[-1]
        if path.hausdorff_distance(sh.LineString([a,b]))>.49:
            continue
        nn = [audit.nodes[i] for i in nodes.query(path,predicate='dwithin',distance=1.35)]
        ww = [audit.ways[i] for i in ways.query(path,predicate='dwithin',distance=1.35)]
        nn = [n for n in nn if .15<path.project(n[1],normalized=True)<.85]
        if len(nn)!=1 or nn[0][2] not in ('zebra','lines') or nn[0][3]=='unmarked':
            continue
        node, pos, style, _ = nn[0]
        matches=[w for w in ww if w[1].distance(pos)<.05 and w[1].hausdorff_distance(path)<2.7]
        if len(matches)!=1 or matches[0][2]!=style or matches[0][3]=='unmarked':
            continue
        wid, line, _, _ = matches[0]
        d = np.subtract(b,a)
        e = np.subtract(line.coords[-1],line.coords[0])
        if abs(d@e) < .963*np.linalg.norm(d)*np.linalg.norm(e):
            continue
        yield path, style, dict(node=node,way=wid,markings=style,
                                residual_m=round(float(line.hausdorff_distance(path)),3))


def prepare():
    import Geo as geo
    import shapely as sh
    import itertools
    from functools import lru_cache
    CACHE.mkdir(exist_ok=True,parents=True)
    routes=[(i,g) for i,(p,g) in enumerate(geo.read('routes'))
            if p.get('ROAD_TYPE')=='Crosswalk' and p.get('JURISDICTION') in ('UBC','UNA')]
    paths=sh.line_merge(sh.MultiLineString([s for _,s in routes]))
    @lru_cache(maxsize=8)
    def road_faces(sector):
        with np.load(ROOT/'Build'/'Campus'/(sector+'.npz')) as mesh:
            idx=mesh['tri'][mesh['mat']==13]
            return mesh['xyz'][idx].astype(float)

    legal=sh.union_all([s for _,s in geo.read('legal_boundary')])
    roads=[(p['NAME'],s) for p,s in geo.read('roads_simple') if p.get('NAME')]
    output=[]
    comparisons=[]
    cache={}
    for path,style,record in _crosscheck(geo,paths):
        start,end=np.asarray(path.coords)[[0,-1]]
        u=end-start
        length=float(np.linalg.norm(u))
        u=u/length
        v=np.array([-u[1],u[0]])
        centre=(start+end)/2
        nearby=sorted((s.distance(sh.Point(centre)),name) for name,s in roads)
        if not legal.covers(path) or not nearby or nearby[0][0]>7.:continue
        pts=lambda t,k: start+t*u+k*v
        def rect(a,b,c,d):
            return sh.Polygon([pts(a,c),pts(b,c),pts(b,d),pts(a,d)])
        region=rect(-1.,length+1.,-3.,3.)
        x0,y0,x1,y1=region.bounds
        sectors=sorted(set(geo.owner(x,y) for x,y in itertools.product([x0,x1],[y0,y1])))
        xyz=np.concatenate([road_faces(k) for k in sectors])
        if len(xyz)==0:continue
        xyz=xyz[((xyz[:,:,0].max(1)>x0)&(xyz[:,:,0].min(1)<x1)&
                 (xyz[:,:,1].max(1)>y0)&(xyz[:,:,1].min(1)<y1))]
        if not len(xyz):continue
        polygons=sh.polygons(xyz[:,:,:2])
        valid=sh.is_valid(polygons)&(sh.area(polygons)>1.e-7)
        polygons,xyz=polygons[valid],xyz[valid]
        road=sh.union_all(polygons).buffer(-.14)
        # Reject partial spans, islands and pedestrian plazas. The entire
        # walking-width corridor must sit on one continuous road segment.
        limits=[]
        for lane in (-1.50,-.75,0.,.75,1.50):
            section=road.intersection(sh.LineString([pts(.08,lane),pts(length-.08,lane)]))
            if section.geom_type!='LineString' or section.is_empty:break
            limits.append((np.asarray(section.coords)[[0,-1]]-start)@u)
        if len(limits)!=5:continue
        left=max(min(k) for k in limits)+.06
        right=min(max(k) for k in limits)-.06
        dist=right-left
        if dist<max(4.25,length*.49):continue
        if not road.covers(rect(left,right,-1.43,1.43)):continue
        if style=='zebra':
            n=max(4,round(dist/.94))
            pitch=dist/n
            stripes=[rect(left+(j+.255)*pitch,left+(j+.745)*pitch,-1.425,1.425) for j in range(n)]
        else:
            stripes=[rect(left,right,*pair) for pair in [(-1.425,-1.245),(1.245,1.425)]]
        # Clip every strip to each triangle. Lift 5 mm vertically and validate
        # coverage, including sector seams, before creating the Blender mesh.
        painted=sh.union_all(stripes)
        chunks=sh.intersection(polygons,painted)
        triangles=[]
        total=0.
        for t,part in zip(xyz,chunks):
            if part.is_empty:continue
            nrm=np.cross(t[1]-t[0],t[2]-t[0])
            for geom in geo.parts(part):
                xy=np.array(geom.exterior.coords[:-1])
                z=t[0,2]+.005-((xy-t[0,:2])@nrm[:2])/nrm[2]
                points=np.column_stack((xy,z))
                for i in range(1,len(points)-1):
                    tr=points[[0,i,i+1]]
                    cross=np.cross(tr[1]-tr[0],tr[2]-tr[0])[2]
                    if abs(cross)<1.e-7: continue
                    triangles.append(tr if cross>0 else tr[::-1])
                    total+=abs(cross)/2.
        if abs(total-painted.area)>.002 or not triangles:continue
        route_ids=[i for i,g in routes if g.difference(path.buffer(.002)).is_empty]
        assert route_ids
        key='UBC_'+'_'.join(map(str,route_ids))
        vertices=np.array(triangles).reshape(-1,3)
        cache[key]=vertices
        output.append(dict(key=key,routes=route_ids,style=style,road=nearby[0][1],
                           span_m=round(dist,3),width_m=2.85,strips=len(stripes),
                           area_m2=round(total,4),sectors=sectors,
                           centre=vertices.mean(0).tolist(),axis=u.tolist()))
        comparisons.append(dict(routes=route_ids,**record))
    assert output, 'No sufficiently supported crossings'
    with (CACHE/'Projected.npz').open('wb') as fp:np.savez_compressed(fp,**cache)
    info=dict(source='UBC routes (Crosswalk) · class 13 road faces only',
              credit=CREDIT,offset_m=.005,crossings=output)
    (CACHE/'Crossings.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    (CACHE/'Comparison.json').write_text(json.dumps(dict(
        credit=CREDIT,license='https://opendatacommons.org/licenses/odbl/1-0/',
        extract='References/GIS/OSM/ubc.osm.pbf',snapshot='2026-12-05',
        matching='One marked node and one agreeing way, no OSM vertices exported',
        checks=comparisons),indent=2),encoding='utf8')
    print(len(output),'crossings')
    for info in output:
        print(info['key'],info['style'],info['span_m'],np.round(info['centre'],1),np.round(info['axis'],3))


def _finish():
    import bpy
    mat=bpy.data.materials.new('Crossings | Abraded white road paint')
    mat.diffuse_color=(.52,.51,.448,1.)
    mat.use_nodes=True
    tree=mat.node_tree
    link=tree.links.new
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.81
    bs.inputs['Specular IOR Level'].default_value=.24
    def node(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    geo=node('NewGeometry',-1430,380)
    def noise(scale,y):
        n=node('TexNoise',-1190,y)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=4.
        n.inputs['Roughness'].default_value=.67
        link(geo.outputs['Position'],n.inputs['Vector'])
        return n.outputs['Fac']
    faded=noise(2.83,760)
    aggregate=noise(77.,50)
    mix=node('MixRGB',-895,580)
    mix.inputs[0].default_value=.60
    link(faded,mix.inputs[1])
    link(aggregate,mix.inputs[2])
    pigment=node('ValToRGB',-601,598)
    ramp=pigment.color_ramp
    ramp.elements[0].position=.307
    ramp.elements[0].color=(.112,.114,.106,1.)
    ramp.elements[1].position=.668
    ramp.elements[1].color=(.682,.674,.631,1.)
    ramp.elements.new(.45).color=(.423,.414,.378,1.)
    link(mix.outputs[0],pigment.inputs['Fac'])
    link(pigment.outputs[0],bs.inputs['Base Color'])
    erode=node('MapRange',-532,273)
    erode.inputs['From Min'].default_value=.341
    erode.inputs['From Max'].default_value=.382
    link(mix.outputs[0],erode.inputs['Value'])
    link(erode.outputs[0],bs.inputs['Alpha'])
    bump=node('Bump',-502,-140)
    bump.inputs['Strength'].default_value=.45
    bump.inputs['Distance'].default_value=.0035
    link(aggregate,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return mat


def build(scene):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    assert scene.unit_settings.scale_length==1. and MODULE not in bpy.data.collections
    data=json.loads((CACHE/'Crossings.json').read_text(encoding='utf8'))
    assert data['crossings'] and data['offset_m']==.005
    col=bpy.data.collections.new(MODULE)
    scene.collection.children.link(col)
    col['credit']=CREDIT
    col['licence']='https://opendatacommons.org/licenses/odbl/1-0/'
    col['location_source']='UBC ubcv_routes Crosswalk lines, fit to road triangles only'
    col['reference']='OSM 2026-12-05 · comparison of markings only'
    col['status']='Paint widths, stripe counts, wear and edge setbacks estimated'
    mat=_finish()
    probe_count=0
    max_error=0.
    terrain={}
    def tree(key):
        # Verify against the actual loaded Blender source. A changed TIN
        # invalidates the cache and must be reviewed before attaching paint.
        if key in terrain:return terrain[key]
        obj=scene.objects['ENV_'+key+'_Ground']
        me=obj.data
        codes=np.array([m.get('surface_index',-1) for m in me.materials])
        indices=np.empty(len(me.polygons),'i')
        me.polygons.foreach_get('material_index',indices)
        coords=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',coords.ravel())
        rot=np.array(obj.matrix_world)
        coords=coords@rot[:3,:3].T+rot[:3,3]
        tri=np.empty(len(me.loops),'i')
        me.loops.foreach_get('vertex_index',tri)
        tri=tri.reshape(-1,3)[codes[indices]==13]
        pts,idx=np.unique(tri,return_inverse=True)
        mesh=BVHTree.FromPolygons(coords[pts].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
        terrain[key]=mesh
        return mesh
    def cast(keys,x,y):
        for sector in keys:
            hit=tree(sector).ray_cast((x,y,150.),(0,0,-1.),200.)[0]
            if hit is not None:return hit.z
        raise ValueError(('Off road',keys,x,y))

    with np.load(CACHE/'Projected.npz') as projected:
        for info in data['crossings']:
            coords=projected[info['key']]
            assert np.isfinite(coords).all() and np.all(np.abs(coords[:,:2]).max(1)>256)
            centre=coords.mean(0)
            me=bpy.data.meshes.new('Marking | '+info['key'])
            me.from_pydata((coords-centre).tolist(),[],np.arange(len(coords)).reshape(-1,3).tolist())
            me.materials.append(mat)
            me.update()
            obj=bpy.data.objects.new(info['road']+' | '+info['key'],me)
            obj.location=centre
            col.objects.link(obj)
            for attr in ('style','strips','routes','width_m','span_m','area_m2','road'):
                obj[attr]=info[attr]
            obj['road_sector']=', '.join(info['sectors'])
            for x,y,z in coords.reshape(-1,3,3).mean(1):
                diff=abs(z-cast(info['sectors'],x,y)-data['offset_m'])
                max_error=max(max_error,diff)
                probe_count+=1
            if info['key']=='UBC_730_2352':
                u=np.asarray(info['axis'])
                v=np.array([-u[1],u[0]])
                x,y=centre[:2]+1.72*u-7.45*v
                eye=Vector((x,y,cast(info['sectors'],x,y)+1.62))
                c=bpy.data.cameras.new('CampusCrossing')
                c.lens=27.5
                c.clip_start=.05
                c.clip_end=16000.
                cam=bpy.data.objects.new(c.name,c)
                col.objects.link(cam)
                cam.location=eye
                cam.rotation_euler=(Vector(centre)+Vector((0,0,.28))-eye).to_track_quat('-Z','Y').to_euler()
                cam['site']='Health Sciences Mall'
    assert probe_count and max_error<.002, (probe_count,max_error)
    assert 'CampusCrossing' in col.objects
    result=dict(crossings=len(data['crossings']),cameras=['CampusCrossing'],
                zebra=sum(it['style']=='zebra' for it in data['crossings']),
                lines=sum(it['style']=='lines' for it in data['crossings']),
                strips=sum(it['strips'] for it in data['crossings']),
                area_m2=round(sum(it['area_m2'] for it in data['crossings']),3),
                triangle_probes=probe_count,max_error_m=round(max_error,7))
    print('Road marking QA',result,flush=True)
    return result


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    else:
        import bpy
        build(bpy.context.scene)


