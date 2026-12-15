"""AMS Student Nest, the Knoll-facing upper facade and University Boulevard shades.

Built over UniversityStudies_Nest in the Garden frame. Photographic
observations and estimates in ThunderbirdHomes_NestCrown.md.
"""
import bpy
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
from Mall_Residence import Wall
from Maquette import Form
from UniversityStudies_Nest import RING
import Garden_Materials as gm


MODULE = 'NestCrown'
VIEWS = ('NestCrownWest','NestCrownSouth')
UIDS = ('VBL10407',)
RUBBER,FRAME,FIR,ALLOY = 'nc_black','nc_steel','nc_fir','nc_alu'
STRAW,SEA,BLUE,SLATE,OXIDE = 'nc_fascia','nc_mint','nc_blue','nc_shade','nc_casing'


def palette():
    for k,name,scale in [(FIR,'Nest | Fir',2.831),(ALLOY,'Garden | Aluminium',1.),
                         (RUBBER,'Nest | Neoprene',1.),(OXIDE,'Nest | Iron oxide',1.234),
                         (BLUE,'Nest | Ocean spandrel',1.)]:
        gm.materials[k] = bpy.data.materials[name]
        gm.meters[k] = scale
    for k,label,rgb,rough,metal in (
        (FRAME,'Anodized frame',(.137,.159,.174),.273,.647),
        (STRAW,'Ivory flash',(.713,.727,.722),.353,.461),
        (SEA,'Ceramic frit',(.174,.314,.283),.248,.236),
        (SLATE,'Shade rebate',(.057,.082,.107),.484,.268)):
        gm.basic(k,rgb,rough,metal,'Nest crown | '+label)


class Upper:
    def __init__(self):
        self.timber = Form()
        self.shade = Form()
        self.hardware = Form()
        self.panels = Form()

    def beam(self,f,a,b,w,d,m):
        a,b = Vector(a),Vector(b)
        u = (b-a).normalized()
        v = Vector((0.,0.,1.)).cross(u)
        if v.length<.001:
            v = Vector((1.,0.,0.))
        v.normalize()
        f.box((a+b)*.5,((b-a).length,w,d),m,Matrix((u,v,u.cross(v))).transposed())

    def folds(self):
        # Ridges, valleys and the steep northlight slope remain on the
        # original eleven-fold timber and photovoltaic assembly.
        pitch = 52.96/11.
        lo,hi = 108.415,110.846
        for i in range(11):
            y = -163.434-pitch*i
            ridge = y-.236*pitch
            far = y-pitch
            for yl,zl,yr,zr in ((y,lo,ridge,hi),(ridge,hi,far,lo)):
                self.beam(self.timber,(178.181,yl,zl+.033),(178.181,yr,zr+.033),
                          .089,.286,STRAW)
                self.beam(self.hardware,(178.131,yl,zl-.073),(178.131,yr,zr-.073),
                          .021,.035,FRAME)
                self.beam(self.timber,(178.516,yl,zl-.242),(178.516,yr,zr-.242),
                          .177,.245,FIR)
                # Thin cap follows the triangular glazing above the atrium.
                if i>=3:
                    self.beam(self.hardware,(182.435,yl,zl-.238),(182.435,yr,zr-.238),
                              .087,.099,FRAME)
            # Split the timber web slightly inboard of the metal nose.
            # Cross ties and gussets stay visible from the Knoll.
            for u in (178.941,181.902):
                a = (u,y-.243,lo+.029)
                b = (u,ridge-.149,hi-.533)
                c = (u,far+.469,lo+.047)
                joint = (u,ridge-.419,lo+.038)
                for p,q in ((a,joint),(joint,c),(joint,b)):
                    self.beam(self.timber,p,q,.129,.154,FIR)
                self.timber.box(joint,(.163,.329,.184),FIR)
                for dy in (-.108,.108):
                    self.hardware.stem((u-.095,joint[1]+dy,joint[2]),
                                       (u-.076,joint[1]+dy,joint[2]),.019,.019,FRAME,8)
            self.timber.box((180.478,ridge,hi-.187),(3.862,.143,.217),FIR)
            self.timber.box((178.379,ridge,hi+.101),(.484,.176,.129),STRAW)
            self.hardware.box((178.209,y,lo-.074),(.134,.121,.364),ALLOY)
            if i>=3:
                # The triangular aperture has separate jambs. Do not add
                # opaque backing over the original glazed gable.
                for k in (1,2,3):
                    p = k/4.
                    s = lo+(hi-lo)*(p/.236 if p<.236 else (1.-p)/.764)
                    v = y-p*pitch
                    self.hardware.box((182.517,v,(s+108.037)/2-.097),
                                      (.092,.058,s-108.037-.194),FRAME)
        # A raised head frame follows the foyer transom, below the folds.
        for z in (107.884,108.137):
            self.hardware.box((182.389,-198.539,z),(.101,39.603,.068),ALLOY)

    def atrium(self):
        for i in range(14):
            y = -179.057-i*2.958
            high = (108.159,106.741,108.082)[i%3]
            # Face trim on the fourteen existing fin spines. Each skin laps
            # one support zone, revealing the joint at the next attachment.
            stations = (92.816,97.732,102.211,high)
            for k,(a,b) in enumerate(zip(stations,stations[1:])):
                cx = 181.941
                self.panels.box((cx,y,(a+b)/2),(.031,.367,b-a-.047),ALLOY)
                for s in (-1,1):
                    self.panels.box((181.975,y+s*.203,(a+b)/2),(.103,.027,b-a-.059),FRAME)
                self.hardware.box((181.952,y,a+.037),(.111,.446,.055),SLATE)
            for z in (93.307,97.732,102.211,106.189):
                for s in (-1,1):
                    v = y+s*.229
                    self.hardware.box((182.174,v,z),(.388,.086,.118),FRAME)
                    self.hardware.stem((181.956,v,z),(181.984,v,z),.038,.038,ALLOY,8)
            if i<13:
                for z in (97.732,102.211,106.189):
                    self.hardware.box((182.327,y-1.479,z),(.109,2.487,.056),FRAME)

                # September 2015 close view resolves three to four narrow blades
                # per glazed roof bay. The interleaved blades have interrupted
                # pairs of edges, unlike the original fourteen wide spines.
                v = y-1.479
                for k,(a,b) in enumerate(((92.877,97.659),(97.795,102.138),
                                           (102.278,106.116),(106.246,107.889))):
                    if k==0 and i%4==1 or k==3 and i%3==0:
                        continue
                    low = a+((0.,.342,.129)[(i+2*k)%3] if k!=3 else .0)
                    height = b-low
                    mid = (b+low)*.5
                    self.panels.box((182.153,v,mid),(.339,.073,height),FRAME)
                    self.panels.box((181.962,v,mid),(.051,.089,height-.016),ALLOY)
                    self.hardware.box((182.205,v,b-.084),(.424,.099,.082),SLATE)
                    self.hardware.box((182.205,v,low+.063),(.424,.099,.082),SLATE)

    def slots(self,a,b,n,ret=False):
        # Retain the centre lines and the grouped openings of NestMall.
        wall = Wall(RING[a],RING[b])
        pitch = wall.w/n
        for j in range(n):
            c = pitch*(j+.5)
            for side in (-1,1):
                wall.box(self.panels,.053,c+side*pitch*.247,102.412,.021,.015,1.142,OXIDE)
            openings = []
            for row,(lo,hi) in enumerate(((94.494,97.906),(98.836,101.573))):
                if not row and j%7==2 and j<n-4:
                    continue
                end = ret and j>=n-2
                span = pitch*.482
                u = c
                if end:
                    span = pitch-.032
                elif row==0 and j%7==3 and j<n-3:
                    span,u = pitch*1.648,c-pitch*.5
                if not row and j%5 in (1,3):
                    lo -= .696
                if (j+2)%5==0:
                    if row:
                        lo -= .887
                    else:
                        hi += .035
                openings.append((lo,hi,u,span))
                if end or span>pitch:
                    # Thin vertical pressure cover and two-tier corner light.
                    wall.box(self.hardware,.202,u,(lo+hi)*.5,.053,.042,hi-lo-.057,FRAME)
                    wall.box(self.hardware,.236,u,(lo+hi)*.5,.018,.014,hi-lo-.068,ALLOY)
                    wall.box(self.hardware,.218,u,hi-.483,.057,span-.057,.031,RUBBER)
                    continue
                # Mint side strip, pale edge returns and dark lower opening
                # ventilator. The centre of the reflected light stays clear.
                s = 1. if a!=11 else -1.
                edge = u+s*span*.302
                wall.box(self.panels,.186,edge,(lo+hi)/2,.023,.313*span,hi-lo-.073,SEA)
                wall.box(self.hardware,.208,u+s*span*.137,(lo+hi)/2,.048,.029,hi-lo-.041,STRAW)
                wall.box(self.hardware,.246,u,lo-.018,.046,span+.068,.047,ALLOY)
                wall.box(self.hardware,.249,u,hi+.019,.067,span+.073,.036,STRAW)
                vent = u-s*span*.172
                width = span*.535
                if j%4!=2:
                    for sign in (-1,1):
                        wall.box(self.hardware,.227,vent+sign*width/2,lo+.324,.042,.049,.438,STRAW)
                        wall.box(self.hardware,.229,vent,lo+.324+sign*.201,.062,width,.044,STRAW)
                    wall.box(self.panels,.197,vent,lo+.317,.021,width-.062,.334,SLATE)
                    wall.box(self.hardware,.258,vent,lo+.173,.051,.126,.021,FRAME)
                if row==0 and j%4==1:
                    # Short projected sash below the main fixed light.
                    wall.rod(self.hardware,.283,vent-width*.43,lo+.193,.283,vent+width*.43,
                             lo+.193,.018,ALLOY,8)
            # Recessed horizontal joints in the oxide end panels, clear of slots.
            for h in (93.238,97.967,102.075):
                if not any(lo-.102<h<hi+.102 for lo,hi,u,d in openings):
                    wall.box(self.panels,.056,c,h,.012,pitch-.018,.019,RUBBER)
        wall.box(self.hardware,.173,wall.w/2,92.817,.103,wall.w+.035,.119,OXIDE)
        wall.box(self.hardware,.181,wall.w/2,92.751,.103,wall.w+.035,.014,SLATE)
        wall.box(self.hardware,.162,wall.w/2,102.913,.117,wall.w+.038,.064,SLATE)

    def louvres(self,a,b,n):
        wall = Wall(RING[a],RING[b])
        pitch = wall.w/n
        # Return the seven existing interrupted horizontal shades, keeping
        # the gaps at the same stations as UniversityStudies_Nest.glasswall.
        for k in range(7):
            lo,hi = 0.,wall.w
            if k in (2,5):
                lo,hi = wall.w*.191,wall.w*.792
            if k==3:
                lo = wall.w*.339
            h = 96.853+k*.823
            for j in range(n):
                l,r = max(lo,pitch*j),min(hi,pitch*(j+1))
                if r-l<.021:
                    continue
                u = (l+r)*.5
                wall.box(self.shade,.828,u,h+.004,.043,r-l-.009,.097,STRAW)
                wall.box(self.shade,.788,u,h-.059,.111,r-l-.012,.016,FRAME)
                wall.box(self.shade,.717,u,h-.071,.029,r-l-.012,.028,ALLOY)
            for u in (lo+.013,hi-.013):
                wall.box(self.shade,.472,u,h-.016,.697,.027,.132,ALLOY)
            for j in range(1,n,2):
                u = j*pitch
                if not lo+.046<u<hi-.046:
                    continue
                wall.box(self.hardware,.202,u,h-.193,.104,.063,.301,SLATE)
                wall.rod(self.hardware,.197,u,h-.319,.674,u,h-.122,.019,FRAME,8)
                for sign in (-1,1):
                    wall.rod(self.hardware,.659,u+.018*sign,h-.121,
                             .659,u+.052*sign,h-.121,.027,ALLOY,8)
        for j in range(0,n,2):
            u = (j+.5)*pitch
            wall.box(self.hardware,.199,u,96.017,.039,pitch-.165,.039,FRAME)
            wall.box(self.hardware,.211,u,96.122,.059,.176,.028,ALLOY)
        # Pale return below a charcoal drip and the deep blue upper band.
        wall.box(self.shade,.185,wall.w*.5,102.993,.269,wall.w+.014,.084,FRAME)
        wall.box(self.shade,.317,wall.w*.5,102.936,.049,wall.w+.028,.041,STRAW)
        wall.box(self.shade,.163,wall.w*.5,92.749,.158,wall.w+.012,.061,ALLOY)
        for j in range(n):
            wall.box(self.panels,.133,pitch*(j+.5),102.727,.033,pitch-.086,.344,BLUE)

    def publish(self,col,frame):
        for f,title in ((self.timber,'Folded timber edge'),(self.shade,'Arrival shade returns'),
                        (self.hardware,'Upper reveal hardware'),(self.panels,'Fin faces and side strips')):
            ob = gm.asset(col,'NEST | '+title,f,0.,(201.413,-216.189,99.831))
            ob.parent = frame
            ob['uid_source'] = UIDS[0]
            ob['status'] = 'Exterior upper finish. Pending user testing.'



def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene,'612 | AMS Student Nest · Knoll and arrival court',MODULE)
    col['sources'] = ('VBL10407, UBC Planning, B+H and DIALOG, '
                      'September 2015, July and November 2019 Street View.')
    palette()
    m = Upper()
    m.folds()
    m.atrium()
    for a,b,n,ret in ((2,3,13,True),(10,11,15,True),(11,12,11,False)):
        m.slots(a,b,n,ret)
    for a,b,n in ((14,15,14),(17,18,13),(18,19,26)):
        m.louvres(a,b,n)
    m.publish(col,frame)
    for name,eye,aim,lens in (
        (VIEWS[0],(152.145,-217.426),(182.394,-199.728,102.483),23.146),
        (VIEWS[1],(209.478,-294.428),(218.518,-274.892,97.977),22.871)):
        ground = grade(*(frame.matrix_world @ Vector((*eye,0.))).xy)
        camera(col,name,(*eye,ground+1.642),aim,lens).parent = frame
    bpy.context.view_layer.update()
    return dict(cameras=list(VIEWS),uid=UIDS[0],walks=[],fin_stations=27,
                shade_rows=7,folded_bays=11,meshes=4)
