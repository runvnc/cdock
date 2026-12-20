import bpy
import json
import math
import os
import sys
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

GLB_PATH = "/home/runvnc/cdock/cdock_riscv_previs.glb"
OUT_DIR = "/home/runvnc/cdock/previs_frames"
os.makedirs(OUT_DIR, exist_ok=True)

TEST_ONLY = "--test" in sys.argv

# 1. Reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# 2. Import GLB
bpy.ops.import_scene.gltf(filepath=GLB_PATH)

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
scale_mm = 1.0 if max(size) > 10.0 else 0.001
print(f"IMPORTED {len(meshes)} meshes | size={size} | scale_mm={scale_mm}")

def mm(x, y, z):
    return Vector((x * scale_mm, y * scale_mm, z * scale_mm))

# 3. Replace small floating desk_ref slab with a FULL architectural desk + legs + studio room
for obj in list(meshes):
    if "desk_ref" in obj.name.lower():
        obj.hide_render = True
        obj.hide_viewport = True

def make_mat(name, color, roughness=0.5, metallic=0.0):
    m = bpy.data.materials.new(name=name)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return m

desk_mat = make_mat("FullDeskTop", (0.12, 0.13, 0.15), roughness=0.45, metallic=0.05)
leg_mat = make_mat("DeskLegs", (0.06, 0.07, 0.08), roughness=0.35, metallic=0.7)
floor_mat = make_mat("StudioFloor", (0.09, 0.10, 0.12), roughness=0.8)

def add_box(name, size_mm, center_mm, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=mm(*center_mm))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_mm[0] * scale_mm, size_mm[1] * scale_mm, size_mm[2] * scale_mm)
    obj.data.materials.append(mat)
    return obj

# Half-width architectural desk top (1100 mm wide x 720 mm deep x 26 mm thick — compact workstation desk!)
add_box("FullDeskTop", (1100, 720, 26), (0, 362, -13), desk_mat)
# Four sturdy desk legs descending to floor at Z = -720 mm (clearly showing open legroom under keyboard!)
add_box("DeskLegFL", (44, 44, 700), (-460,  58, -376), leg_mat)
add_box("DeskLegFR", (44, 44, 700), ( 460,  58, -376), leg_mat)
add_box("DeskLegBL", (44, 44, 700), (-460, 660, -376), leg_mat)
add_box("DeskLegBR", (44, 44, 700), ( 460, 660, -376), leg_mat)
# Subtle cross-bar under rear of desk + studio floor far below
add_box("DeskCrossbar", (920, 28, 36), (0, 600, -180), leg_mat)
add_box("StudioFloor", (6000, 6000, 20), (0, 400, -736), floor_mat)

# 4. Crisp 3D Vector Wireframe Hologram Spaceship (ZERO fog/blur!)
bpy.context.view_layer.update()
holo_objs = [o for o in meshes if "holo_core" in o.name.lower() or "holo_orbit" in o.name.lower()]
h_min = Vector((1e9, 1e9, 1e9))
h_max = Vector((-1e9, -1e9, -1e9))
for ho in holo_objs:
    for c in ho.bound_box:
        wc = ho.matrix_world @ Vector(c)
        for i in range(3):
            h_min[i] = min(h_min[i], wc[i])
            h_max[i] = max(h_max[i], wc[i])
holo_center = (h_min + h_max) * 0.5

holo_pivot = bpy.data.objects.new("HoloPivot", None)
scene.collection.objects.link(holo_pivot)
holo_pivot.location = holo_center
bpy.context.view_layer.update()

# Crisp shader-based 3D vector wireframe material (zero geometry spikes, razor-sharp cyan lines!)
wire_mat = bpy.data.materials.new(name="CrispVectorWire")
wn = wire_mat.node_tree.nodes
wl = wire_mat.node_tree.links
wn.clear()
out_n = wn.new("ShaderNodeOutputMaterial")
mix_n = wn.new("ShaderNodeMixShader")
trans_n = wn.new("ShaderNodeBsdfTransparent")
emit_n = wn.new("ShaderNodeEmission")
emit_n.inputs["Color"].default_value = (0.12, 0.96, 1.0, 1.0)
emit_n.inputs["Strength"].default_value = 4.5
wf_n = wn.new("ShaderNodeWireframe")
wf_n.use_pixel_size = True
wf_n.inputs["Size"].default_value = 1.6
wl.new(wf_n.outputs["Fac"], mix_n.inputs["Fac"])
wl.new(trans_n.outputs["BSDF"], mix_n.inputs[1])
wl.new(emit_n.outputs["Emission"], mix_n.inputs[2])
wl.new(mix_n.outputs["Shader"], out_n.inputs["Surface"])

for ho in holo_objs:
    world_mat = ho.matrix_world.copy()
    ho.parent = holo_pivot
    ho.matrix_parent_inverse = holo_pivot.matrix_world.inverted()
    ho.matrix_world = world_mat
    if "holo_core" in ho.name.lower():
        ho.data.materials.clear()
        ho.data.materials.append(wire_mat)

# Make 3D haptic pen clearly distinct from white deck (satin titanium-grey body + bright teal collar)
pen_body_mat = make_mat("PenTitanium", (0.48, 0.54, 0.62), roughness=0.28, metallic=0.35)
for po in meshes:
    if po.name.lower() in ("haptic_pen", "pen_fins"):
        po.data.materials.clear()
        po.data.materials.append(pen_body_mat)

# Make Pepper's Ghost glass ultra-clean subtle tint & keep chamber interior pitch black
for mat in bpy.data.materials:
    if not mat.node_tree:
        continue
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        name = mat.name.lower()
        if "holo_orbit" in name or "teal_glow" in name:
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 2.4
        elif "beamsplitter" in name:
            if "Alpha" in bsdf.inputs:
                bsdf.inputs["Alpha"].default_value = 0.08
        elif "ceiling_src" in name:
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 0.4
        elif "holo_black" in name:
            bsdf.inputs["Base Color"].default_value = (0.005, 0.007, 0.01, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.98

# 5. Group CAD Cartridge parts so we can animate plugging it into the front-left USB-A bay!
cad_objs = [o for o in meshes if o.name.lower().startswith("cad_")]
print("CAD cartridge animated parts:", [o.name for o in cad_objs])
cad_pivot = bpy.data.objects.new("CadCartPivot", None)
scene.collection.objects.link(cad_pivot)
cad_pivot.location = mm(-125, 0, 26)
bpy.context.view_layer.update()

for co in cad_objs:
    world_mat = co.matrix_world.copy()
    co.parent = cad_pivot
    co.matrix_parent_inverse = cad_pivot.matrix_world.inverted()
    co.matrix_world = world_mat

# 6. Studio Lighting & Clean Architectural Backdrop
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.13, 0.15, 0.19, 1.0)
    bg.inputs[1].default_value = 0.30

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

add_light("KeyLight",  (-680, -820, 780), (0, 60, 60),  15.0, 650, (1.00, 0.98, 0.95))
add_light("FillLight", ( 820, -600, 380), (0, 60, 40),   5.5, 850, (0.86, 0.93, 1.00))
add_light("RimLight",  ( 150,  860, 740), (0, 80, 120), 12.0, 600, (0.88, 0.95, 1.00))
add_light("UnderFill", (   0, -520, -240),(0, 40, -100), 2.5, 600, (0.85, 0.92, 1.00))
# Subtle realistic screen bounce lights: cyan OLED glow, cyan Pepper's Ghost glow, warm e-paper page front-light
add_light("OledGlow",    (-178, 122, 158), (-178,  40, 70),  1.4, 150, (0.15, 0.88, 0.95))
add_light("HoloGlow",    (   0, 138, 152), (   0,  50, 68),  1.6, 120, (0.14, 0.92, 0.96))
add_light("EpaperLight", ( 172, 136, 224), ( 172, 145, 150), 0.9,  85, (1.00, 0.95, 0.86))

# 7. Camera + Target Empty
cam_data = bpy.data.cameras.new("PrevisCam")
cam_data.lens = 42.0
cam_data.clip_start = 10.0 * scale_mm
cam_data.clip_end = 15000.0 * scale_mm
cam_obj = bpy.data.objects.new("PrevisCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

target_empty = bpy.data.objects.new("CamTarget", None)
scene.collection.objects.link(target_empty)
track = cam_obj.constraints.new(type='TRACK_TO')
track.target = target_empty
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

# 8. Render Engine Config
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in engines else 'CYCLES'
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 24

scene.render.resolution_x = 768
scene.render.resolution_y = 768
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'

# 9. Simple, Clean ±40° Square 1:1 Orbit (240 frames @ 24fps = 10.0s)
# Fits entire cDock + half-width desk (1100 mm) cleanly inside 1:1 square frame at every angle!
TARGET_MM = Vector((0.0, 75.0, 34.0))
ORBIT_DIST_MM = 1520.0
ELEV_DEG = 21.0
MAX_AZ_DEG = 40.0
CAM_LENS = 44.0

def sample_orbit(t_norm):
    az_deg = -MAX_AZ_DEG * math.sin(2.0 * math.pi * t_norm)
    az = math.radians(az_deg)
    el = math.radians(ELEV_DEG)
    horiz = ORBIT_DIST_MM * math.cos(el)
    cam_x = TARGET_MM.x + horiz * math.sin(az)
    cam_y = TARGET_MM.y - horiz * math.cos(az)
    cam_z = TARGET_MM.z + ORBIT_DIST_MM * math.sin(el)
    return Vector((cam_x, cam_y, cam_z)), TARGET_MM, CAM_LENS

def cad_insert_offset_y(t_norm):
    # Starts clearly pulled far out (-105 mm) so viewer unmistakably sees it poised to plug in;
    # Smoothly slides ALL THE WAY IN (-105 mm -> 0 mm) between t=0.20 (2.0s) and t=0.50 (5.0s)!
    t_start, t_end = 0.20, 0.50
    if t_norm <= t_start:
        return -105.0
    if t_norm >= t_end:
        return 0.0
    u = (t_norm - t_start) / (t_end - t_start)
    u = u * u * (3.0 - 2.0 * u)
    return -105.0 * (1.0 - u)

TOTAL_FRAMES = 240  # 10.0s @ 24fps
frames_to_render = [0, 60, 96, 180] if TEST_ONLY else list(range(TOTAL_FRAMES))

anchors_out = {}

def proj_px(pt_mm):
    co_ndc = world_to_camera_view(scene, cam_obj, mm(*pt_mm))
    px = co_ndc.x * scene.render.resolution_x
    py = (1.0 - co_ndc.y) * scene.render.resolution_y
    return [round(px, 2), round(py, 2)]

for f in frames_to_render:
    t = f / float(TOTAL_FRAMES)
    c_mm, tg_mm, lens = sample_orbit(t)
    cam_obj.location = mm(*c_mm)
    target_empty.location = mm(*tg_mm)
    cam_data.lens = lens
    # Spin 3D vector wireframe spacecraft 1 full revolution over 10s
    holo_pivot.rotation_euler = Euler((0.0, 0.0, t * math.pi * 2.0), 'XYZ')
    # Slide CAD cartridge smoothly into the front-left USB-A bay
    cad_dy = cad_insert_offset_y(t)
    cad_pivot.location = mm(-125.0, cad_dy, 26.0)
    scene.frame_set(f)
    bpy.context.view_layer.update()

    # Record exact 3D-projected pixel anchors for razor-sharp HUD callout labels
    anchors_out[f"frame_{f:04d}.png"] = {
        "oled":      proj_px((-178, 138, 178)),
        "holo":      proj_px((   0, 144, 228)),
        "epaper":    proj_px(( 172, 143, 178)),
        "cad":       proj_px((-125, -18 + cad_dy, 26)),
        "debug":     proj_px((-174,  78,  86)),
        "pen":       proj_px((  48,  82,  75)),
        "keyboard":  proj_px((-116, -34, -84)),
        "trackpad":  proj_px(( -24, -34, -95)),
        "trackball": proj_px(( 186, -48, -82)),
        "dial":      proj_px(( 186,   2, -84)),
    }

    scene.render.filepath = os.path.join(OUT_DIR, f"frame_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    if f % 40 == 0 or TEST_ONLY:
        print(f"Rendered frame {f:04d}/{TOTAL_FRAMES-1} (cad_dy={cad_dy:.1f}mm)")

with open(os.path.join(OUT_DIR, "anchors.json"), "w") as af:
    json.dump(anchors_out, af, indent=2)

print("DONE")
