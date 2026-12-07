import bpy, math

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, color, metal=0.0, rough=0.4, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

amber = mat("amber", srgb("#f2b84b"), metal=0.85, rough=0.3)
gun = mat("gun", srgb("#2a2f38"), metal=0.8, rough=0.35)
void = mat("void", (0,0,0), rough=1.0)
glow = mat("glow", (0.6,0,0.01), emit=(1,0,0.02), strength=3.5)
gold = mat("gold", srgb("#ffcf5c"), metal=1.0, rough=0.3)
floor_m = mat("floor", srgb("#07080b"), rough=0.9)

def cyl(name, r, d, loc=(0, 0, 0), verts=128):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc)
    o = bpy.context.object
    o.name = name
    return o

def cut(target, cutter):
    m = target.modifiers.new("cut", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = cutter
    m.solver = "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter)

# tape reel
import bmesh
def sector(name, r0, r1, a0, a1, h=1.0, n=24):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    pts=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n; pts.append((r1*math.cos(a), r1*math.sin(a)))
    for i in range(n,-1,-1):
        a=a0+(a1-a0)*i/n; pts.append((r0*math.cos(a), r0*math.sin(a)))
    bot=[bm.verts.new((x,y,-h/2)) for x,y in pts]
    top=[bm.verts.new((x,y,h/2)) for x,y in pts]
    bm.faces.new(bot[::-1]); bm.faces.new(top)
    k=len(pts)
    for i in range(k):
        bm.faces.new((bot[i],bot[(i+1)%k],top[(i+1)%k],top[i]))
    bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

reel = cyl("reel", 1.0, 0.16)
cut(reel, cyl("c0", 0.44, 1.0))
for k in range(6):
    c = math.radians(90 + k * 60)
    cut(reel, sector(f"w{k}", 0.55, 0.85, c - math.radians(18), c + math.radians(18)))
bev = reel.modifiers.new("bev", "BEVEL"); bev.width = 0.02; bev.segments = 4
reel.data.materials.append(gun)
bpy.context.view_layer.objects.active = reel
bpy.ops.object.shade_smooth()
reel.location.z = -0.02
bpy.ops.mesh.primitive_torus_add(major_radius=0.985, minor_radius=0.035, major_segments=192, minor_segments=24, location=(0, 0, 0.065))
lip = bpy.context.object; lip.data.materials.append(amber); bpy.ops.object.shade_smooth()

# the pit: a deep black shaft through the floor, one crimson ring at its lip
shaft = cyl("shaft", 0.44, 3.0, (0, 0, -1.58))
shaft.data.materials.append(void)
bpy.context.view_layer.objects.active = shaft
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
for p in shaft.data.polygons:
    p.select = p.normal.z > 0.9
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="FACE"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.mesh.primitive_torus_add(major_radius=0.425, minor_radius=0.018, location=(0, 0, -0.03))
ring = bpy.context.object; ring.data.materials.append(glow)

# coin tipping into the pit, top half above the lip
coin = cyl("coin", 0.31, 0.07, (0.08, -0.06, 0.16), 96)
cut(coin, cyl("face", 0.23, 0.03, (0.08, -0.06, 0.16 + 0.035), 96))
coin.rotation_euler = (math.radians(58), math.radians(-18), math.radians(12))
cb = coin.modifiers.new("bev", "BEVEL"); cb.width = 0.012; cb.segments = 3
coin.data.materials.append(gold)
bpy.context.view_layer.objects.active = coin
bpy.ops.object.shade_smooth()

# ground
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.13))
fl = bpy.context.object; fl.scale = (30, 30, 0.06)
bpy.ops.object.transform_apply(scale=True)
cut(fl, cyl("fh", 0.44, 2.0, (0, 0, -0.1)))
fl.data.materials.append(floor_m)

# lights
def area(loc, energy, size, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = energy; L.data.size = size; L.data.color = color
    d = (-loc[0], -loc[1], -loc[2])
    L.rotation_euler = (0, 0, 0)
    L.rotation_mode = "QUATERNION"
    from mathutils import Vector
    L.rotation_quaternion = Vector(d).to_track_quat("-Z", "Y")
area((-2.5, -2.5, 4), 500, 2)
area((3, 1, 2.5), 250, 1.5, (1.0, 0.85, 0.7))
area((0, 3.5, 1.4), 90, 1.5, (0.8, 0.85, 1.0))

# world
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (*srgb("#0e0f11"), 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.05

# camera
bpy.ops.object.camera_add(location=(0, -2.05, 4.1))
cam = bpy.context.object; sc.camera = cam
from mathutils import Vector
cam.rotation_mode = "QUATERNION"
cam.rotation_quaternion = (Vector((0, 0.02, 0.0)) - cam.location).to_track_quat("-Z", "Y")
cam.data.lens = 58

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 1024
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = "/home/claude/work/logo_render3.png"
bpy.ops.render.render(write_still=True)
print("done")
