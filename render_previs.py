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

# 7. Simple, Clean Hero Orbit (240 frames @ 24fps = 10.0s)
# Keeps the entire cDock + desk edge comfortably inside the 16:9 frame at every angle.
# Smoothly rotates from 0° -> -40° (left) -> +40° (right) -> 0° (seamless loop).
TARGET_MM = Vector((0.0, 65.0, 42.0))
ORBIT_DIST_MM = 1240.0
ELEV_DEG = 21.0
MAX_AZ_DEG = 40.0
CAM_LENS = 42.0

def sample_orbit(t_norm):
    # Smooth sine wave: 0 -> -40 deg (t=0.25) -> 0 (t=0.5) -> +40 deg (t=0.75) -> 0 (t=1.0)
    az_deg = -MAX_AZ_DEG * math.sin(2.0 * math.pi * t_norm)
    az = math.radians(az_deg)
    el = math.radians(ELEV_DEG)
    horiz = ORBIT_DIST_MM * math.cos(el)
    cam_x = TARGET_MM.x + horiz * math.sin(az)
    cam_y = TARGET_MM.y - horiz * math.cos(az)
    cam_z = TARGET_MM.z + ORBIT_DIST_MM * math.sin(el)
    return Vector((cam_x, cam_y, cam_z)), TARGET_MM, CAM_LENS

TOTAL_FRAMES = 240
# Test frames: 0=center(0°), 60=left(-40°), 180=right(+40°)
frames_to_render = [0, 60, 180] if TEST_ONLY else list(range(TOTAL_FRAMES))

for f in frames_to_render:
    t = f / float(TOTAL_FRAMES)
    c_mm, tg_mm, lens = sample_orbit(t)
    cam_obj.location = mm(*c_mm)
    target_empty.location = mm(*tg_mm)
    cam_data.lens = lens
    # Gently spin holographic spacecraft 1 full revolution over 10 seconds (seamless loop!)
    holo_pivot.rotation_euler = Euler((0.0, 0.0, t * math.pi * 2.0), 'XYZ')
    scene.frame_set(f)
    scene.render.filepath = os.path.join(OUT_DIR, f"frame_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    if f % 30 == 0 or TEST_ONLY:
        print(f"Rendered frame {f:04d}/{TOTAL_FRAMES-1}")

print("DONE")
