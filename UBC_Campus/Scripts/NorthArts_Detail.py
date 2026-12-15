"""Shared facade details for the existing north campus exterior meshes."""
import bpy


def out(b,depth):
    """Translate a façade plane clear of a retained pier or stepped plinth."""
    def shifted(form,u,d,z,w,t,h,key):
        b(form,u,d+depth,z,w,t,h,key)
    shifted.point=lambda u,d,z:b.point(u,d+depth,z)
    return shifted


def lettering(form,b,u,d,z,words,size,key,tracking=1.08):
    """Solid raised text on a local elevation using Blender's bundled font."""
    data=bpy.data.curves.new("North words","FONT")
    data.body=words
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.space_character=tracking
    data.resolution_u=5
    data.extrude=.031
    temp=bpy.data.objects.new(data.name,data)
    mesh=bpy.data.meshes.new_from_object(temp)
    mesh.calc_loop_triangles()
    pts=[b.point(u+v.co.x*size,d+v.co.z*size,z+v.co.y*size) for v in mesh.vertices]
    faces=[]
    for f in mesh.loop_triangles:
        i,j,k=f.vertices
        if (pts[j]-pts[i]).cross(pts[k]-pts[i]).length>1e-8:
            faces.append((i,j,k))
    form.add(pts,faces,key)
    bpy.data.meshes.remove(mesh)
    bpy.data.objects.remove(temp)
    bpy.data.curves.remove(data)


def glass_canopy(m,b,u,z,width,reach,n=3):
    """Projecting glass with fascia, paired anchor plates and stainless ties."""
    for j in range(n):
        t=u+width*((j+.5)/n-.5)
        b(m.panes,t,reach*.5,z,width/n-.038,reach,.039,m.glass[2])
    b(m.trim,u,reach+.027,z-.034,width+.147,.109,.127,m.zinc)
    for j in range(n+1):
        t=u+width*(j/n-.5)
        b(m.trim,t,reach*.5,z-.065,.102,reach+.141,.118,m.zinc)
        if j in (0,n):
            b(m.trim,t,.071,z+.536,.176,.118,.32,m.steel)
            m.rail.stem(b.point(t,.113,z+.557),b.point(t,.844*reach,z+.009),.033,.033,m.zinc,8)
            for h in (.443,.612):
                m.rail.stem(b.point(t,.124,z+h),b.point(t,.169,z+h),.031,.031,m.iron,6)
