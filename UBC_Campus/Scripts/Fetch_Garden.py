"""Fetch CC0 photo scans for the offline Blender Garden study. Validate against source MD5."""
from pathlib import Path
import requests, hashlib, json, time, concurrent.futures as fut
dest=Path(__file__).resolve().parents[1]/'Textures'/'Garden'
hdr={'User-Agent':'PointGreyExterior/1.0 (offline Blender scene)'}
def data(url):
    for n in range(4):
        try:
            r=requests.get(url,headers=hdr,timeout=80)
            r.raise_for_status()
            return r.content
        except Exception:
            if n==3: raise
            time.sleep(n+1)
def fetch(name):
    a=assets[name]
    folder=dest/name
    folder.mkdir(parents=True,exist_ok=True)
    if (folder/'source.json').exists():return
    info=json.loads(data('https://api.polyhaven.com/files/'+name))
    task={}
    if a['type']==0:
        task[name+'.hdr']=info['hdri']['4k']['hdr']
    elif a['type']==1:
        for p in ['Diffuse','Rough','nor_gl']:
            row=info[p]['2k']
            t='jpg' if 'jpg' in row else 'png'
            task[p+'.'+t]=row[t]
    else:
        gl=info['gltf']['1k']['gltf']
        task[name+'.gltf']=gl
        task.update(gl['include'])
    for file,entry in task.items():
        path=folder/file
        assert path.resolve().is_relative_to(folder)
        path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists() and hashlib.md5(path.read_bytes()).hexdigest()==entry['md5']:continue
        b=data(entry['url'])
        assert hashlib.md5(b).hexdigest()==entry['md5']
        path.write_bytes(b)
    meta={'asset':'https://polyhaven.com/a/'+name,'license':'CC0','authors':a['authors'],'dimensions_mm':a.get('dimensions'),'files':{k:{x:v[x] for x in ['md5','url']} for k,v in task.items()}}
    (folder/'source.json').write_text(json.dumps(meta,indent=2))
    print(name,'ready')
if __name__=='__main__':
    assets=json.loads(data('https://api.polyhaven.com/assets'))
    jobs='kloofendal_48d_partly_cloudy_puresky kloofendal_overcast_puresky concrete_wall_008 concrete_wall_007 concrete_pavement_02 concrete_pavers_02 gravel_concrete_02 leafy_grass yellow_flower_mulch sandy_gravel fern_02 shrub_01 shrub_03 shrub_04 grass_medium_02 rock_moss_set_01 periwinkle_plant shrub_02'.split()
    jobs.extend(['fine_grained_wood','kloofendal_28d_misty_puresky'])
    with fut.ThreadPoolExecutor(5) as ex:
        todo={ex.submit(fetch,k):k for k in jobs}
        for f in fut.as_completed(todo):
            if f.exception(): print(todo[f],f.exception())
