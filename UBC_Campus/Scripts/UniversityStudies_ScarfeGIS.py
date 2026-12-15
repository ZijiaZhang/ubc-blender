"""Pinned geometry and repeatable checks for the Scarfe exterior.

Run outside Blender with the repository's GIS interpreter and -B. No output
files. Rings use the campus Garden basis in metres, not north-up coordinates.
"""

# UBC buildings VBL10095. Vertices 6..27 also bound VSBL10284.
RING = (
    (-116.674,-302.994),(-180.785,-303.134),(-180.736,-325.894),(-134.843,-325.984),
    (-134.839,-334.619),(-146.345,-334.606),(-146.330,-352.899),(-153.834,-350.721),
    (-152.265,-338.846),(-167.099,-334.535),(-181.319,-338.779),(-180.029,-348.833),
    (-181.617,-348.840),(-181.617,-355.000),(-179.203,-355.018),(-177.987,-363.959),
    (-181.681,-363.953),(-181.681,-370.049),(-177.317,-370.099),(-175.638,-381.835),
    (-166.849,-384.087),(-157.953,-382.039),(-156.585,-372.146),(-154.235,-372.434),
    (-152.999,-362.553),(-155.303,-362.256),(-154.911,-359.233),(-146.338,-359.234),
    (-146.369,-383.882),(-134.902,-383.883),(-134.895,-392.848),(-150.436,-392.829),
    (-150.451,-405.269),(-103.760,-405.301),(-103.753,-392.584),(-128.455,-392.592),
    (-123.561,-383.919),(-119.527,-383.914),(-119.534,-377.531),(-116.621,-377.536),
    (-115.949,-381.813),(-101.869,-381.882),(-101.874,-367.038),(-116.035,-367.045),
    (-116.640,-371.455),(-119.542,-371.460),(-119.552,-362.664),(-102.649,-361.017),
    (-102.666,-345.424),(-119.400,-343.873),(-119.411,-334.629),(-123.077,-334.662),
    (-125.639,-325.793),(-116.307,-325.773),(-116.329,-315.795),(-112.629,-315.787),
    (-112.643,-308.841),(-116.660,-308.849),
)

# Zero-based rows of ubcv_building_entraces.geojson, count and facing edge.
DOORS = {
    80: (-134.778,-386.361,1,29), 124: (-124.644,-325.665,1,52),
    165: (-133.734,-404.212,1,32), 202: (-167.250,-379.707,1,19),
    398: (-125.952,-328.693,1,51), 524: (-121.468,-339.768,4,49),
    540: (-146.379,-337.252,1,5), 586: (-127.328,-387.960,1,35),
    865: (-161.221,-337.958,1,8),
}

# HRDEM 2 m DSM sample boxes, kept back from tree crowns and roof edges.
PROFILES = {
    'Classrooms': (-177,-323,-142,-306), 'North plant': (-136,-322,-129,-307),
    'Lecture block': (-144,-381,-121,-368), 'Central plant': (-139,-360,-131,-349),
    'Theatre': (-116,-359,-106,-347), 'Lounge': (-114,-379,-104,-370),
    'Offices': (-126,-402,-107,-395), 'Office plant': (-141,-398,-132,-395),
    'Library south': (-172,-378,-162,-372), 'Library ridge': (-169,-350,-165,-340),
}


def check():
    from Geo import Heights, ROT, TOWER, np, project, read, s
    local = lambda g: s.transform(g, lambda xy: (xy-TOWER) @ ROT.T)
    survey = local(next(g for p,g in read('buildings') if p['BLDG_UID']=='VBL10095'))
    library = local(next(g for p,g in read('subbuildings') if p['SBLDG_UID']=='VSBL10284'))
    for official,points in ((survey,RING),(library,RING[6:28])):
        shell = s.Polygon(points)
        err = s.hausdorff_distance(shell.boundary,official.boundary)
        print('area, pin drift (m)',round(official.area,3),round(err,6))
        assert shell.is_valid and err < .001
    for row,(x,y,count,edge) in DOORS.items():
        p,g = read('building_entraces')[row]
        assert p['BLDG_UID'] in ('VBL10095','VSBL10284') and p['NUM_DOORS']==count
        assert local(g).distance(s.Point(x,y)) < .001
        line = s.LineString(RING[edge:edge+2])
        print(row,p['ENTRANCE_TYPE'],'outer edge offset (m)',round(local(g).distance(line),3))
    for row,kind,stairs in ((4177,'Ramp','N'),(5825,'Local Access Pathway','Y'),(6886,'Local Access Pathway','Y')):
        p,g = read('routes')[row]
        assert (p['ROAD_TYPE'],p['STAIRS']) == (kind,stairs)
        print(row,s.to_wkt(local(g),rounding_precision=3))
    dt = Heights()
    for key,bounds in PROFILES.items():
        pts = dt.cells(s.transform(s.box(*bounds),lambda xy: xy @ ROT + TOWER))
        print(key,len(pts),np.quantile(dt.sample(pts,True),[.1,.5,.9]).round(3))
    viewpoints = project(np.array([[-123.252325,49.2642603],[-123.2523308,49.2642626],
                                   [-123.2526421,49.2641752]]))
    print('F14, resolved, close',((viewpoints - TOWER) @ ROT.T).round(3))
    print('F14 replacement delta (m)', round(np.linalg.norm(viewpoints[1]-viewpoints[0]),3))


if __name__ == '__main__':
    check()
