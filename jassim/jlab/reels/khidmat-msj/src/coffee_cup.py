import bpy,math,random,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(n,c,r=.3,coat=0,sss=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    b.inputs['Coat Weight'].default_value=coat;return m
def lathe(n,prof,m,seg=96,sub=2):
    v=[];f=[]
    for r,z in prof:
        for i in range(seg):
            a=2*math.pi*i/seg;v.append((r*math.cos(a),r*math.sin(a),z))
    k=len(prof)
    for j in range(k-1):
        for i in range(seg):
            i2=(i+1)%seg;f.append((j*seg+i,j*seg+i2,(j+1)*seg+i2,(j+1)*seg+i))
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.validate()
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    if sub:
        s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    me.materials.append(m);return o
white=mat('w',(.86,.84,.8),.18,.6);orange=mat('o',(.85,.13,.025),.5);grey=mat('g',(.62,.62,.62),.9)
bean=mat('b',(.075,.026,.01),.35,.2)
e=.001
lathe('pod',[(e,-.62),(1.9,-.62),(2.0,-.6),(2.0,-.55),(2.0,-.07),(1.98,-.02),(1.93,0),(1.85,0),(e,0)],orange)
lathe('saucer',[(e,.03),(.7,.03),(.75,0.01),(.8,.03),(1.35,.2),(1.42,.24),(1.42,.27),(1.36,.26),(.85,.1),(.7,.08),(e,.08)],white)
z=.08
lathe('cup',[(e,z+.03),(.5,z+.03),(.52,z),(.57,z),(.6,z+.05),(.78,z+.3),(.93,z+.7),(1.0,z+1.2),(1.02,z+1.45),(1.0,z+1.48),(.97,z+1.45),(.94,z+1.2),(.87,z+.7),(.7,z+.3),(.5,z+.12),(e,z+.1)],white)
# coffee with latte heart
m=bpy.data.materials.new('coffee');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.25
W=512;img=bpy.data.images.new('l',W,W);px=[]
for y in range(W):
    for x in range(W):
        u=(x/W-.5)*2;w=(y/W-.5)*2;X=u*2.0;Y=w*1.75+.05
        h=(X*X+Y*Y-1)**3-X*X*Y**3
        r=math.hypot(u,w);t=max(0,min(1,.5-h*22));ring=.5+.5*math.sin(r*26);c0=(.42,.2,.075);c1=(.95,.84,.68)
        if r>.78:t=max(t,.25*ring)
        px+= [c0[i]*(1-t)+c1[i]*t for i in range(3)]+[1]
img.pixels=px;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=img;nt.links.new(tx.outputs[0],b.inputs['Base Color'])
bpy.ops.mesh.primitive_circle_add(vertices=96,radius=.965,fill_type='NGON',calc_uvs=True,location=(0,0,z+1.32));o=bpy.context.object;o.data.materials.append(m)
o.rotation_euler[2]=math.radians(8)
# handle
cu=bpy.data.curves.new('h','CURVE');cu.dimensions='3D';cu.bevel_depth=.105;cu.bevel_resolution=8;cu.resolution_u=24;sp=cu.splines.new('BEZIER')
P=[(.95,1.28),(1.52,1.12),(1.42,.6),(.82,.42)];sp.bezier_points.add(3)
for q,(x,h) in zip(sp.bezier_points,P):q.co=(x,0,z+h);q.handle_left_type=q.handle_right_type='AUTO'
o=bpy.data.objects.new('h',cu);sc.collection.objects.link(o);cu.materials.append(white);o.rotation_euler[2]=math.radians(-18)
# beans
random.seed(4)
for x,y in [(-1.62,-.55),(-1.45,-.95),(-1.18,-1.15),(1.3,-1.15),(1.55,-.8),(.95,-1.5),(-.75,-1.62)]:
    a=random.random()*6.28
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(x,y,.09));o=bpy.context.object
    for vv in o.data.vertices:
        c=vv.co
        if c.z>0:c.z-=.38*math.exp(-((c.y+.12*math.sin(c.x*3))/.13)**2)
    o.scale=(.19,.13,.095);o.rotation_euler=(random.uniform(-.25,.25),0,a);bpy.ops.object.shade_smooth();o.data.materials.append(bean)
# backdrop sweep
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.62));bpy.context.object.is_shadow_catcher=True;sc.render.film_transparent=True
def light(loc,en,size,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.energy=en;l.size=size;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;sc.collection.objects.link(o)
    o.rotation_euler=(Vector((0,0,.6))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light((-4,-3.5,5),420,2.5,(1,.96,.9));light((5,-4,3),130,4);light((0,4,6),200,3)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
c=bpy.data.cameras.new('c');c.lens=70;co=bpy.data.objects.new('c',c);co.location=(0,-11.2,5.0);sc.collection.objects.link(co);sc.camera=co
co.rotation_euler=(Vector((0,0,.95))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=int(sys.argv[-1]);sc.cycles.use_denoising=True
sc.render.resolution_x=784;sc.render.resolution_y=1072;sc.view_settings.view_transform='Standard'
sc.render.filepath='/tmp/claude-0/s/095281137808/scratchpad/cup.png';bpy.ops.render.render(write_still=True)
