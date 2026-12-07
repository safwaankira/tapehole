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

amber = mat("amber", srgb("#f2b84b"), metal=0.85, rough=0.28)
void = mat("void", srgb("#050506"), rough=0.9)
glow = mat("glow", srgb("#ff5a4f"), emit=srgb("#ff3b2f"), strength=9.0)
gold = mat("gold", srgb("#ffd27a"), metal=1.0, rough=0.18)
floor_m = mat("floor", srgb("#08090a"), rough=0.85)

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
reel = cyl("reel", 1.0, 0.26)
cut(reel, cyl("c0", 0.46, 1.0))
for k in range(3):
    a = math.radians(90 + k * 120)
    cut(reel, cyl(f"h{k}", 0.13, 1.0, (0.72 * math.cos(a), 0.72 * math.sin(a), 0), 64))
bev = reel.modifiers.new("bev", "BEVEL"); bev.width = 0.025; bev.segments = 4
reel.data.materials.append(amber)
bpy.ops.object.shade_smooth()

# the hole: a dark well with a red glow at the bottom
well = cyl("well", 0.47, 0.01, (0, 0, -0.128))
well.data.materials.append(void)
bpy.ops.mesh.primitive_torus_add(major_radius=0.40, minor_radius=0.025, location=(0, 0, -0.115))
ring = bpy.context.object; ring.data.materials.append(glow)
bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.012, location=(0, 0, -0.118))
r2 = bpy.context.object; r2.data.materials.append(glow)

# coin slipping into the hole
coin = cyl("coin", 0.24, 0.05, (0.16, -0.02, 0.06), 96)
coin.rotation_euler = (math.radians(62), math.radians(-30), math.radians(20))
cb = coin.modifiers.new("bev", "BEVEL"); cb.width = 0.012; cb.segments = 3
coin.data.materials.append(gold)
bpy.context.view_layer.objects.active = coin
bpy.ops.object.shade_smooth()

# ground
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.14))
bpy.context.object.data.materials.append(floor_m)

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
area((0, 3.5, 1.0), 120, 1.5, (1.0, 0.5, 0.45))

# world
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (*srgb("#0e0f11"), 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.05

# camera
bpy.ops.object.camera_add(location=(0, -3.1, 3.4))
cam = bpy.context.object; sc.camera = cam
from mathutils import Vector
cam.rotation_mode = "QUATERNION"
cam.rotation_quaternion = (Vector((0, 0, -0.05)) - cam.location).to_track_quat("-Z", "Y")
cam.data.lens = 62

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 96
sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 1024
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = "/home/claude/work/logo_render.png"
bpy.ops.render.render(write_still=True)
print("done")
