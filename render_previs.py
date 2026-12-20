import bpy
import math
import os
import sys
from mathutils import Vector, Euler

GLB_PATH = "/home/runvnc/cdock/cdock_riscv_previs.glb"
OUT_DIR = "/home/runvnc/cdock/previs_frames"
os.makedirs(OUT_DIR, exist_ok=True)

TEST_ONLY = "--test" in sys.argv

# 1. Reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# 2. Import GLB
bpy.ops.import_scene.gltf(filepath=GLB_PATH)

# Inspect imported bounds & locate holo objects
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
min_v = Vector((1e9, 1e9, 1e9))
max_v = Vector((-1e9, -1e9, -1e9))
for obj in meshes:
    for corner in obj.bound_box:
        wc = obj.matrix_world @ Vector(corner)
        for i in range(3):
            min_v[i] = min(min_v[i], wc[i])
            max_v[i] = max(max_v[i], wc[i])

size = max_v - min_v
center = (min_v + max_v) * 0.5
print(f"IMPORTED {len(meshes)} meshes | min={min_v} max={max_v} size={size} center={center}")

# Determine scale factor relative to mm (if imported in meters, max_dim ~ 0.76; if mm, ~ 760)
scale_mm = 1.0 if max(size) > 10.0 else 0.001
print(f"Detected scale_mm = {scale_mm}")

def mm(x, y, z):
    return Vector((x * scale_mm, y * scale_mm, z * scale_mm))

# 3. Enhance hologram materials & create pivot for spinning spacecraft at exact mesh center
holo_objs = [o for o in meshes if "holo_core" in o.name.lower() or "holo_orbit" in o.name.lower()]
print("Holo spin objects:", [o.name for o in holo_objs])

# Compute exact world-space center of holo_core so it spins in place inside the chamber!
bpy.context.view_layer.update()
h_min = Vector((1e9, 1e9, 1e9))
h_max = Vector((-1e9, -1e9, -1e9))
for ho in holo_objs:
    for c in ho.bound_box:
        wc = ho.matrix_world @ Vector(c)
        for i in range(3):
            h_min[i] = min(h_min[i], wc[i])
            h_max[i] = max(h_max[i], wc[i])
holo_center = (h_min + h_max) * 0.5
print("Exact holo_center:", holo_center)

holo_pivot = bpy.data.objects.new("HoloPivot", None)
scene.collection.objects.link(holo_pivot)
holo_pivot.location = holo_center
bpy.context.view_layer.update()

for ho in holo_objs:
    world_mat = ho.matrix_world.copy()
    ho.parent = holo_pivot
    ho.matrix_parent_inverse = holo_pivot.matrix_world.inverted()
    ho.matrix_world = world_mat

# Tune emissive strength so glowing cyan holo & OLED pop cleanly without washing out the chamber
for mat in bpy.data.materials:
    if not mat.node_tree:
        continue
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        name = mat.name.lower()
        if any(k in name for k in ("holo_proj", "holo_orbit", "teal_glow")):
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 1.6
        elif "ceiling_src" in name:
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 0.7
        elif "oled" in name:
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 0.8

# 4. Studio Lighting & Moody Clean Cyclorama World (sculptural contrast, zero blowouts)
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.16, 0.19, 0.23, 1.0)
    bg.inputs[1].default_value = 0.35

e_mult = 1.0 if scale_mm < 0.01 else 1e6
def add_light(name, loc_mm, target_mm, watts, size_mm, color=(1.0, 1.0, 1.0)):
    ldata = bpy.data.lights.new(name=name, type='AREA')
    ldata.energy = watts * e_mult
    ldata.size = size_mm * scale_mm
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    scene.collection.objects.link(lobj)
    lobj.location = mm(*loc_mm)
    direction = mm(*target_mm) - lobj.location
    lobj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return lobj

add_light("KeyLight",  (-680, -820, 780), (0, 60, 60),  18.0, 650, (1.00, 0.98, 0.95))
add_light("FillLight", ( 820, -600, 380), (0, 60, 40),   6.5, 850, (0.86, 0.93, 1.00))
add_light("RimLight",  ( 150,  860, 740), (0, 80, 120), 14.0, 600, (0.88, 0.95, 1.00))

# 5. Camera + Target Empty
cam_data = bpy.data.cameras.new("PrevisCam")
cam_data.lens = 42.0
cam_data.clip_start = 10.0 * scale_mm
cam_data.clip_end = 10000.0 * scale_mm
cam_obj = bpy.data.objects.new("PrevisCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

target_empty = bpy.data.objects.new("CamTarget", None)
scene.collection.objects.link(target_empty)

track = cam_obj.constraints.new(type='TRACK_TO')
track.target = target_empty
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

# 6. Render Engine Config (Blender 5.3 EEVEE)
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
print("Available engines:", engines)
if 'BLENDER_EEVEE' in engines:
    scene.render.engine = 'BLENDER_EEVEE'
elif 'BLENDER_EEVEE_NEXT' in engines:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
else:
    scene.render.engine = 'CYCLES'

if hasattr(scene, "eevee"):
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 24

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'

# 7. Cinematic One-Take Camera Choreography (240 frames @ 24fps = 10.0s)
# Keyframes: (t in 0..1, cam_loc_mm, target_loc_mm, lens_mm)
KEYFRAMES = [
    # 0.0s: Establishing 3/4 front-left hero shot with breathing room
    (0.00, (-640, -860, 420), (  0,  55,  55), 40.0),
    # 2.0s: Smooth glide inward toward front-left cartridges & speaker
    (0.20, (-340, -490, 210), (-95,  40,  55), 45.0),
    # 3.8s: Close-up hero on DEBUG USB-C passthrough, FLASH bay, CAD USB-A & left speaker
    (0.38, (-225, -305, 168), (-132, 35,  55), 50.0),
    # 5.5s: Sweep right & up to showcase 8" Pepper's Ghost rotating spacecraft + OLED + 3D pen
    (0.55, ( -35, -360, 200), (  0, 160, 152), 46.0),
    # 7.0s: Continue right across vertical e-paper, elbow pad & into low ergonomic keyboard/trackball
    (0.70, ( 395, -430, 165), ( 55,  15, -25), 44.0),
    # 8.4s: Low front-right sweep highlighting grey/blue/teal Sofle keys, trackball, dial & under-desk clamp
    (0.84, ( 485, -575, 125), (  0,  20, -20), 42.0),
    # 10.0s: Pull back to commanding front-right 3/4 hero reveal
    (1.00, ( 630, -880, 430), (  0,  55,  60), 40.0),
]

def catmull_rom(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )

def sample_spline(t_norm):
    # Find segment
    n = len(KEYFRAMES)
    if t_norm <= 0.0:
        _, c, tg, ln = KEYFRAMES[0]
        return Vector(c), Vector(tg), ln
    if t_norm >= 1.0:
        _, c, tg, ln = KEYFRAMES[-1]
        return Vector(c), Vector(tg), ln

    for i in range(n - 1):
        t0 = KEYFRAMES[i][0]
        t1 = KEYFRAMES[i + 1][0]
        if t0 <= t_norm <= t1:
            local_t = (t_norm - t0) / max(1e-6, (t1 - t0))
            # Smoothstep ease for buttery motion
            local_t = local_t * local_t * (3.0 - 2.0 * local_t)
            i0 = max(0, i - 1)
            i1 = i
            i2 = i + 1
            i3 = min(n - 1, i + 2)
            c = catmull_rom(Vector(KEYFRAMES[i0][1]), Vector(KEYFRAMES[i1][1]), Vector(KEYFRAMES[i2][1]), Vector(KEYFRAMES[i3][1]), local_t)
            tg = catmull_rom(Vector(KEYFRAMES[i0][2]), Vector(KEYFRAMES[i1][2]), Vector(KEYFRAMES[i2][2]), Vector(KEYFRAMES[i3][2]), local_t)
            ln = KEYFRAMES[i1][3] + (KEYFRAMES[i2][3] - KEYFRAMES[i1][3]) * local_t
            return c, tg, ln
    return Vector(KEYFRAMES[-1][1]), Vector(KEYFRAMES[-1][2]), KEYFRAMES[-1][3]

TOTAL_FRAMES = 240
frames_to_render = [0, 90, 132, 185, 239] if TEST_ONLY else list(range(TOTAL_FRAMES))

for f in frames_to_render:
    t = f / float(TOTAL_FRAMES - 1)
    c_mm, tg_mm, lens = sample_spline(t)
    cam_obj.location = mm(*c_mm)
    target_empty.location = mm(*tg_mm)
    cam_data.lens = lens
    # Gently spin holographic spacecraft 1.25 revolutions over 10 seconds
    holo_pivot.rotation_euler = Euler((0.0, 0.0, t * math.pi * 2.5), 'XYZ')
    scene.frame_set(f)
    scene.render.filepath = os.path.join(OUT_DIR, f"frame_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    if f % 30 == 0 or TEST_ONLY:
        print(f"Rendered frame {f:04d}/{TOTAL_FRAMES-1}")

print("DONE")
