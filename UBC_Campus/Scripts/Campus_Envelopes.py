"""Modular study surfaces outside extant survey shells. No replacement of source solids.
Exposed wall bands and fitted entrance offsets prepared by Elevation_Plan.py.
"""
import bpy,sys,math,json,random,collections
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Campus_Access import group
import Garden_Materials as gm
BASE=Path(__file__).resolve().parents[1]
STORE=BASE/'Build/Elevations'
SCANS={}
PREFIX='Campus skin | '
BASES={'Chalk':(1.19,1.19,1.21),'Pearl':(.87,.92,.97),'Ash':(.58,.61,.62),
       'Sand':(1.025,.88,.71),'Sienna':(.68,.313,.185),'Iron':(.36,.37,.40),'Ochre':(.98,.64,.32),
       'Basalt':(.217,.24,.25),'Russet':(.505,.195,.141),'Seafoam':(.45,.62,.62)}
for k,v in BASES.items():SCANS[PREFIX+k+' concrete']=('Architecture/concrete_wall_007_base.jpg',list(v))
SCANS[PREFIX+'Cedar']=('Architecture/fine_grained_wood_base.jpg',[.75,.59,.48])
def prep():
    for k,tint in BASES.items():
        m=bpy.data.materials['Garden | Coping'].copy()
        m.name=PREFIX+k+' concrete';m.diffuse_color=(*(x*.204 for x in tint),1)
        bs=m.node_tree.nodes.get('Principled BSDF')
        c=bs.inputs['Base Color']
        n=m.node_tree.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1.;n.inputs[2].default_value=(*(t/r for t,r in zip(tint,(1.03,1.11,1.36))),1)
        m.node_tree.links.new(c.links[0].from_socket,n.inputs[1])
        m.node_tree.links.new(n.outputs[0],c)
        gm.materials['EL'+k]=m;gm.meters['EL'+k]=3.82
    m=bpy.data.materials['Garden | Cedar'].copy();m.name=PREFIX+'Cedar'
    gm.materials['ELCedar']=m;gm.meters['ELCedar']=2.6
    for k,c in [('White',(.62,.65,.66)),('Black',(.034,.04,.044)),('Nickel',(.24,.25,.24)),
                ('Oxblood',(.186,.037,.021)),('Brass',(.355,.207,.107)),('Slate',(.053,.077,.094))]:
        gm.basic('EL'+k,c,.364,.52,PREFIX+k)
    for j,c in enumerate([(.029,.058,.071),(.061,.105,.13),(.044,.079,.097),(.114,.157,.156),(.085,.118,.125),(.029,.037,.043)]):
        m,b=gm.basic('ELG'+str(j),c,.167,.45,PREFIX+'Reflections '+str(j));b.inputs['Coat Weight'].default_value=.38

class Panels:
    def __init__(self):
        self.vertices=[];self.indices=[];self.slots={}
    def edge(self,e):
        self.x,self.y=e['a'];x,y=e['b']
        ln=math.hypot(x-self.x,y-self.y)
        self.u=(x-self.x)/ln;self.v=(y-self.y)/ln
    def pt(self,x,y,z):return (self.x+self.u*x+self.v*y,self.y+self.v*x-self.u*y,z)
    def quad(self,slot,*p):
        self.vertices.extend(p)
        ix=self.slots.setdefault(slot,len(self.slots))
        self.indices.append(ix)
    def panel(self,x0,x1,z0,z1,d,k,back=None):
        if x1<=x0+.0008 or z1<=z0+.0008:return
        p=self.pt
        a,b,c,h=p(x0,d,z0),p(x1,d,z0),p(x1,d,z1),p(x0,d,z1)
        self.quad(k,a,b,c,h)
        if back is None:return
        # Keep the jambs, head and underside in silhouette. No hidden backs.
        i,j,l,m=p(x0,back,z0),p(x1,back,z0),p(x1,back,z1),p(x0,back,z1)
        self.quad(k,i,a,h,m);self.quad(k,b,j,l,c)
        self.quad(k,h,c,l,m);self.quad(k,i,j,b,a)
    def mesh(self,col,src,uid,key):
        o=src.matrix_world.translation
        pts=np.array(self.vertices,'f')-np.asarray(o,'f')
        assert np.isfinite(pts).all() and len(pts)>0
        name=key+' | Campus envelope'
        me=bpy.data.meshes.new(name)
        me.vertices.add(len(pts));me.vertices.foreach_set('co',pts.ravel())
        me.loops.add(len(pts));me.loops.foreach_set('vertex_index',np.arange(len(pts),dtype='i'))
        me.polygons.add(len(self.indices));me.polygons.foreach_set('loop_start',np.arange(0,len(pts),4,dtype='i'))
        me.update(calc_edges=True)
        gm.assign(me,['EL'+k for k in self.slots],self.indices)
        obj=bpy.data.objects.new(name,me);obj.location=o;col.objects.link(obj)
        obj['source_building']=uid;obj['assessment']='Inferred exterior study, no interiors'
        return obj

def portal(p,ent,trim,wall,kind):
    sheet=p.panel
    x=ent['at'];w=ent['width'];a=x-w/2;b=a+w;z=ent['z'];n=ent['leaves']
    sheet(a,b,z-.14,z+2.58,.088,'Black',.009)
    frame='Cedar' if kind in ('wood','residence','low') else trim
    for j in range(n):
        u=a+.148+(w-.296)*j/n;v=a+.148+(w-.296)*(j+1)/n
        sheet(u+.009,v-.009,z+.011,z+2.205,.109,frame)
        sheet(u+.069,v-.069,z+.211,z+2.118,.119,'G1')
        sheet(u+.06,v-.06,z+.055,z+.165,.122,'Nickel')
        handle=u+.143 if j%2 else v-.143
        sheet(handle-.021,handle+.021,z+.77,z+1.29,.179,'Nickel',.114)
        sheet(u+.014,v-.014,z+2.26,z+2.49,.112,'G3')
    for u in (a,b-.104):sheet(u,u+.104,z-.12,z+2.58,.161,trim,.076)
    sheet(a-.1,b+.1,z-.068,z+.033,.249,'Ash',.008)
    if ent['kind'].startswith('Main'):
        depth=1.18 if kind not in ('plant','greenhouse','residence') else .74
        sheet(a-.18,b+.18,z+2.565,z+2.68,depth,trim,.006)
        sheet(a-.145,b+.145,z+2.537,z+2.568,depth-.043,'Cedar' if kind=='wood' else 'Slate',.03)
        for u in (a+.015,b-.072):sheet(u,u+.057,z+2.43,z+2.54,depth*.79,'Black',.12)
def palette(k,b,rng):
    t=b['kind'];notes=''.join(x[2] for x in b['notes'])
    wall=rng.choice(['Sand','Ash','Pearl','Chalk']) if t not in ['plant','deck'] else 'Ash'
    frame=rng.choice(['Nickel','Black','Slate'])
    if t=='residence':wall=rng.choice(['Pearl','Sand','Chalk','Sienna']);frame=rng.choice(['White','Nickel','Black'])
    if '白' in notes:wall='Chalk'
    if '灰' in notes:wall='Pearl'
    if any(x in notes for x in ['红砖','红褐','红色砖','砖红','赭色']):wall='Russet'
    if '黄砖' in notes or '暖黄' in notes:wall='Ochre'
    if '白框' in notes or '白色窗框' in notes:frame='White'
    if '深框' in notes or '黑框' in notes:frame='Black'
    if t=='wood':wall='Ash'
    accent='Cedar' if t=='wood' else 'Ash'
    if k in ('CIRS','PPAV','KENN','UCEN','ECHO'):accent='Oxblood'
    if k in ('ALUM','NEST','ICCS','ALSC','KAIS'):wall='Pearl';frame='White' if k in ('ALSC','ICCS') else 'Nickel'
    if k in ('SPPA','FORW','LSC','THR5','MAR4'):wall='Sienna'
    if k in ('CHEB','BRIM','MOA','IRC','CHAN'):wall='Ash'
    return wall,frame,accent
def construct(k,b,src,col):
    t=b['kind'];seed=sum((i+7)**2*ord(c) for i,c in enumerate(k))
    rng=random.Random(seed)
    wall,trim,pier=palette(k,b,rng)
    p=Panels();q=p.panel
    # Width of structural repeat, vertical repeat, glazed fractions
    module,storey,aperture,glass={
        'plant':(5.8,6.,.62,.24),'hall':(5.5,5.3,.84,.58),'deck':(6.,3.05,.92,.54),
        'greenhouse':(1.62,6.5,.98,.86),'campus':(3.52,3.86,.70,.54),
        'curtain':(2.56,4.13,.97,.77),'ribbon':(3.15,3.94,.925,.52),
        'wood':(3.98,4.46,.90,.72),'residence':(3.32,3.04,.53,.53),
        'low':(3.63,3.79,.615,.49)}[t]
    h=b['height']
    module*=rng.uniform(.94,1.055)
    if t=='residence' and h>24:aperture=.76;glass=.681
    detail=b['central'] or k in 'CHAN THUN ESB KAIS FSC ICCS SCRF BIOL BETY ALRD UCEN CIRS ALUM PHRM'.split()
    ndoors=0;nbays=0;rows=0;walls=0
    for e in b['edges']:
        p.edge(e);L=e['length'];top=e['top']
        grade=b['grade'];z1,z2=e['ground']
        bottom=max(e['base'],min(z1,z2,grade)-.3)
        if top-bottom<.4:continue
        walls+=1
        q(.001,L-.001,bottom,top-.11,.013,wall)
        q(-.007,L+.007,top-.127,top-.008,.084,trim,.004)
        q(0,L,top-.182,top-.125,.025,'Black')
        q(.015,L-.015,bottom,min(top-.19,grade+.29),.029,'Basalt')
        if L<1.37:continue
        if e['base']>grade+.45:grade=e['base']
        n=max(1,round((top-grade-.19)/storey))
        if t=='greenhouse':n=1
        story=(top-grade-.19)/n
        margin=min(.26,L*.083)
        bays=max(1,round((L-2*margin)/module));w=(L-2*margin)/bays
        if t=='hall' and k in ('CHAN','FRWO','THUN','TENN','MGYM','BTC','SRC'):ap=.94
        else:ap=aperture
        for i in range(n):
            z=grade+i*story
            if story<2.22 or z+story<=min(z1,z2)+.38:continue
            rows+=1
            if i>0:
                q(.002,L-.002,z-.062,z+.095,.072 if t!='deck' else .155,wall if t!='wood' else pier,.011 if detail or t=='deck' else None)
                q(.006,L-.006,z-.112,z-.064,.037,'Black')
            for j in range(bays):
                x=margin+w*(j+.5);ground=z1+(z2-z1)*(x/L)
                if any(abs(x-ent['at'])<ent['width']/2+w*.5+.1 and z<ent['z']+2.69 and z+story>ent['z']-.32 for ent in e['gates']):continue
                # Avoid false continuous windows over service yards, halls and ice rinks.
                if t in ('hall','plant'):
                    q(x-w*.5,x-w*.5+.106,z+.12,z+story-.1,.157,wall if t=='hall' else trim,.011)
                    if t=='hall' and i>0 and (i!=n-1 or k in ('THUN','TENN','CHAN','FRWO','BTC','MGYM')):continue
                    if t=='plant' and (j%3 or i>0):continue
                    if t=='hall' and i==0 and not e['gates'] and not (k in ('AQUA','MOA','RCN') or k=='CHAN' and e['side']=='W'):continue
                if t in ('residence','low') and L<2.3:continue
                high=z+story*(.84 if t!='plant' else .83)
                low=max(ground+.20,high-story*glass)
                if high-low<.68:continue
                if t=='curtain' and i==0:low=max(ground+.13,z+.115)
                if t=='residence' and j%4==2 and i>0 and h>11:low=z+.187
                l=x-.5*w*ap;r=x+.5*w*ap
                q(l-.032,r+.032,low-.057,high+.06,.044,trim if t!='deck' else 'Basalt')
                colour='G'+str(rng.choices([0,1,2,3,4,5],[24,13,32,6,10,15])[0]) if t!='deck' else 'Black'
                q(l+.025,r-.025,low+.014,high-.026,.053,colour)
                if t!='deck' and w*ap>1.43:
                    c=x+(.135*w if t=='residence' else 0.)
                    q(c-.027,c+.027,low,high,.081,trim)
                if t in ('curtain','ribbon','wood','campus','deck') or detail:
                    lead=low+.744*(high-low)
                    q(l,r,lead-.021,lead+.021,.085,trim)
                if t in ('curtain','wood'):
                    f=x-w*.5
                    q(f-.054,f+.05,z+.09,z+story-.061,.16 if t=='wood' else .109,pier if t=='wood' else trim,.018 if detail else None)
                if t=='deck':
                    q(l-.02,r+.02,low-.28,low-.04,.136,wall,.026)
                    q(l,r,low+.17,low+.22,.106,'Nickel')
                elif t=='residence' and j%4==2 and i>0 and h>11 and w>2.51 and low<z+.26:
                    q(l-.13,r+.13,z-.041,z+.108,.739,wall,.026)
                    q(l-.124,r+.124,z+.175,z+.987,.683,'G4')
                    q(l-.132,r+.132,z+.981,z+1.021,.72,trim,.666)
                    for edge in [l-.095,r+.095]:q(edge-.019,edge+.019,z+.103,z+1.01,.692,trim)
                elif t!='greenhouse':
                    q(l-.05,r+.05,low-.106,low-.038,.122,wall if t!='curtain' else pier,.015 if detail else None)
                nbays+=1
        for ent in e['gates']:
            portal(p,ent,trim,wall,t);ndoors+=1
    assert ndoors==sum(len(e['gates']) for e in b['edges']),k
    obj=p.mesh(col,src,b['uid'],k)
    obj['window_units']=nbays;obj['portal_groups']=ndoors;obj['pattern']=t
    obj['field_sources']=' '.join(n[0] for n in b['notes'])
    return dict(code=k,uid=b['uid'],family=t,walls=walls,bays=nbays,entrances=ndoors,triangles=len(p.indices)*2,
         region=col['godot_module'],refs=obj['field_sources'],surface=wall)
def build(scene,limit=None):
    data=json.loads((STORE/'Plan.json').read_text(encoding='utf8'))
    shell={o['uid']:o for o in scene.objects if o.name.startswith('BLD_') and 'uid' in o}
    assert len(shell)==446
    prep()
    groups={'CentralSkin':group(scene,'58 | Central · context envelopes','CentralSkin'),
       'CampusSkin':group(scene,'59 | UBC · exterior studies','CampusSkin')}
    entries=[]
    for k,b in data['sites'].items():
        if limit and k not in limit:continue
        src=shell[b['uid']]
        region='CentralSkin' if b['central'] else 'CampusSkin'
        item=construct(k,b,src,groups[region])
        entries.append(item)
        if len(entries)%80==0:print('Envelope',len(entries),k,flush=True)
    for key in groups:
        rows=[x for x in entries if x['region']==key]
        print(key,len(rows),sum(r['triangles'] for r in rows),sum(r['bays'] for r in rows),flush=True)
    return dict(entries=entries,preserved=data['skipped'])
if __name__=='__main__':
    import time
    start=time.perf_counter()
    output=build(bpy.context.scene)
    bpy.context.view_layer.update()
    print('Elapsed',time.perf_counter()-start,len(output['entries']))
