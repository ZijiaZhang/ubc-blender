"""Register a released Blender export for the interactive Godot street.

Run after packing the new modules with --pack-only --edition=vNNN.
One record drives scene membership, launchers, cameras and survey retirement.
"""
from pathlib import Path
import argparse
import csv
import json
import re
import time

BASE=Path(__file__).resolve().parents[1]
STORE=BASE/'Exports/Central'


def publish(path,text):
    target=path.with_name(path.name+'.publishing')
    target.write_text(text,encoding='utf8',newline='\n')
    # Windows can hold the scene open during a live launch. Let the user
    # finish loading the old edition before offering the next one.
    for attempt in range(121):
        try:
            target.replace(path)
            return
        except PermissionError:
            if attempt==120:raise
            time.sleep(1)


def editions(latest):
    for revision in range(20,latest+1):
        key=f'v{revision:03d}'
        entry=json.loads((STORE/key/'Edition.json').read_text(encoding='utf8'))
        yield key,entry


def station_links(key,entry,links):
    """Index only unambiguous references, without loading meshes at startup."""
    source=BASE/'Documentation/Previews'/key/'Build.json'
    if not source.is_file():return
    report=json.loads(source.read_text(encoding='utf-8-sig'))
    if not isinstance(report,dict):return
    for tag,_,views in entry['studies']:
        row=report.get(tag,{})
        if not isinstance(row,dict):continue
        uids=set()
        for field in ('uid','uids','other_uids'):
            values=row.get(field,[])
            if isinstance(values,str):values=[values]
            if isinstance(values,(tuple,list)):
                uids.update(v for v in values if isinstance(v,str) and re.fullmatch(r'VBL[0-9]+',v))
        # Multi-building studies can include opposing cameras. Do not
        # imply that every viewpoint shows every address in their group.
        if len(uids)!=1:continue
        uid=next(iter(uids))
        if uid in links:links[uid].extend(views)


def generate(latest):
    street=BASE/'Godot/Scenes/Street.tscn'
    scene=street.read_text(encoding='utf8')
    registry=['extends RefCounted','## Generated from per-edition Blender manifests by Scripts/Street_Editions.py.']
    places=[]
    links={}
    with (BASE/'Documentation/Building_Inventory.csv').open(encoding='utf-8-sig') as file:
        for item in csv.DictReader(file):
            places.append([item['code'],item['name'],item['address'],
                           round(float(item['x_m']),2),round(-float(item['y_m']),2)])
            if latest>=58:
                links[item['uid']]=[]
                places[-1].append(links[item['uid']])
    places_path=BASE/'Godot/World/Street/CampusPlaces.json'
    tags=[]
    cameras=[]
    blocks=[]
    skins=[]
    replacements=[]
    folders={}
    rows=[]
    additions=[]
    regions=[]
    # Terrain is published separately so users can roam the surveyed sites
    # while their bespoke facades are still being produced.
    for revision in range(20,max(33,latest)+1):
        key=f'v{revision:03d}'
        ground=STORE/key/'Ground/index.json'
        if ground.exists():
            data=json.loads(ground.read_text(encoding='utf8'))
            region=data['grass']['file'].removesuffix('Turf.bin')
            tiles=data['tiles']
            # Turf indices use 8 m cells and Godot's south-positive Z.
            cells=[[int(t[4:7])-5,12-int(t[8:])] for t in tiles]
            regions.append(dict(version=key,region=region,cells=cells,
                                trees=sum(x['trees'] for x in tiles.values())))
            if f'[node name="{region}Terrain" parent="."' not in scene:
                additions.append(region+'Terrain')
    for key,entry in editions(latest):
        if links:station_links(key,entry,links)
        slug=entry['name'].lower()
        modules=[t for t,_,_ in entry['studies']]
        stations=[s for _,_,v in entry['studies'] for s in v]
        rows.append(dict(version=key,flag='--'+slug,modules=modules,views=stations,
                         blocks=[uid for _,uid in entry['masses']],fronts=entry['envelopes'],
                         visuals=entry['visuals']))
        for module in modules:
            if module in folders:raise ValueError('Conflicting module '+module)
            folders[module]=key
            if f'[node name="{module}" parent="."' in scene:continue
            additions.append(module)
        tags.extend(modules)
        cameras.extend(stations)
        blocks.extend(code for code,_ in entry['masses'])
        skins.extend(entry['envelopes'])
        replacements.extend(entry['visuals'])
        prefix=entry['name'].upper()
        registry.append(f'const {prefix}_MODULES := '+json.dumps(modules))
        registry.append(f'const {prefix}_VIEWS := '+json.dumps(stations))
        cmd=BASE/('Open_'+entry['name']+'.cmd')
        if not cmd.exists():
            starter=(BASE/'Open_University.cmd').read_text()
            cmd.write_text(starter.replace('--university','--'+slug),encoding='utf8',newline='\r\n')
    if additions:
        index=max(map(int,re.findall(r'ext_resource [^\n]*?id="(\d+)_',scene)))+1
        ext=[]
        nodes=[]
        for i,module in enumerate(additions,index):
            ext.append(f'[ext_resource type="PackedScene" path="res://World/Street/{module}.scn" id="{i}_{module}"]')
            nodes.append(f'[node name="{module}" parent="." instance=ExtResource("{i}_{module}")]')
        marker='[sub_resource type="ShaderMaterial"'
        walker='[node name="Walker"'
        if marker not in scene or walker not in scene:raise ValueError('Street root missing')
        scene=scene.replace(marker,'\n'.join(ext)+'\n'+marker,1)
        scene=scene.replace(walker,'\n\n'.join(nodes)+'\n\n'+walker,1)
        scene=re.sub(r'load_steps=(\d+)',lambda m:'load_steps='+str(int(m[1])+len(additions)),scene,count=1)
        publish(street,scene)
    for label,items in [('MODULES',tags),('VIEWS',cameras),('FOLDERS',folders),
                        ('BLOCKS',blocks),('FRONTS',skins),('VISUALS',replacements)]:
        registry.append('const '+label+' := '+json.dumps(items,ensure_ascii=False))
    podium=[]
    if latest>=33:
        corrections=json.loads((BASE/'Scripts/ExchangePodium.json').read_text(encoding='utf8'))
        for change in corrections:
            x,y,z=change['from']
            podium.append([x,z,-y,change['to'][2]])
    registry.append('const EXCHANGE_TREES := '+json.dumps(podium,separators=(',',':')))
    registry.append(f'const LATEST := "v{latest:03d}"')
    registry.append('const REGIONS := '+json.dumps(regions))
    registry.append('const EDITIONS := [')
    registry.extend('    '+json.dumps(row,ensure_ascii=False)+',' for row in rows)
    registry.append(']')
    publish(places_path,json.dumps(places,ensure_ascii=False,separators=(',',':'))+'\n')
    publish(BASE/'Godot/Scripts/StreetEditions.gd','\n'.join(registry)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('latest',type=int)
    generate(parser.parse_args().latest)
