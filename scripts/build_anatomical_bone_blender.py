import bpy
import mathutils
import math
import os
import random

print("=== [OSTEOXAI] BUILDING GENUINE ANATOMICAL BONE MODEL IN BLENDER 5.2 ===")

# Reset to empty factory scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Load genuine human skeleton anatomy
skeleton_path = 'c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/assets/models/skeleton.glb'
print(f"[1/6] Loading anatomical atlas from {skeleton_path}...")
bpy.ops.import_scene.gltf(filepath=skeleton_path)

# Extract anatomical knee & long bones
knee_bones = {
    'Femur.l.001': 'Anatomical_Femur',
    'Tibia.l.001': 'Anatomical_Tibia',
    'Patella.l.001': 'Anatomical_Patella',
    'Fibula.l.001': 'Anatomical_Fibula'
}

kept_objects = []
for orig_name, new_name in knee_bones.items():
    obj = bpy.data.objects.get(orig_name)
    if obj:
        obj.name = new_name
        kept_objects.append(obj)
        print(f"Extracted {new_name} ({len(obj.data.vertices)} vertices)")

# Delete all other objects from the skeleton
to_delete = [o for o in bpy.data.objects if o not in kept_objects]
for o in to_delete:
    bpy.data.objects.remove(o, do_unlink=True)

# Purge unused mesh blocks
for m in list(bpy.data.meshes):
    if m.users == 0:
        bpy.data.meshes.remove(m)

# 2. Compute Knee Joint Center & Transform
knee_center = mathutils.Vector((0.084, 0.025, 0.480))

# Create Root Assembly Object
root = bpy.data.objects.new("LivingBoneAssembly", None)
root.empty_display_type = 'PLAIN_AXES'
bpy.context.scene.collection.objects.link(root)

for obj in kept_objects:
    # Offset by knee center so knee joint is at (0, 0, 0)
    obj.location -= knee_center
    obj.parent = root

# Orient and position the root assembly for OsteoXAI Hero Composition:
# Y is up, Z is depth (towards viewer), X is horizontal.
# Rotated so femur points up (+Y), anterior faces viewer (+Z), and tibia points down (-Y).
root.rotation_mode = 'XYZ'
root.rotation_euler = (math.radians(-90), 0, math.radians(-15))

# Scale to medical hero proportion (~2.6x makes the knee complex ~2.2 units tall)
root.scale = (2.6, 2.6, 2.6)

# Position on the right side of the frame matching the reference photo
# (Camera looks at X=1.02, Y=0.04, Z=0.0)
root.location = (1.25, 0.05, -0.08)

print("[2/6] Knee assembly oriented and positioned successfully.")

# 3. Create Natural Mineral-Grey Bone Material
mat_bone = bpy.data.materials.new(name="Material_MineralGreyBone")
mat_bone.use_nodes = True
nodes = mat_bone.node_tree.nodes

bsdf = nodes.get("Principled BSDF")
if bsdf:
    # Natural mineral bone grey/ivory (unbleached osteoid tone #c8beb3)
    bsdf.inputs["Base Color"].default_value = (0.78, 0.74, 0.70, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.68
    bsdf.inputs["Metallic"].default_value = 0.02
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.04
    elif "Subsurface" in bsdf.inputs:
        bsdf.inputs["Subsurface"].default_value = 0.04

# Assign material and smooth shading to anatomical bones
for obj in kept_objects:
    obj.data.materials.clear()
    obj.data.materials.append(mat_bone)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    subsurf = obj.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 1
    subsurf.render_levels = 1

print("[3/6] Natural mineral-grey bone material assigned to anatomical bones.")

# 4. Create Cancellous Trabecular Bone Bed (Spongy Osteoid Landscape)
print("[4/6] Creating cancellous trabecular osteoid landscape...")
bpy.ops.mesh.primitive_grid_add(
    x_subdivisions=96,
    y_subdivisions=72,
    size=2.8,
    location=(1.35, 0.06, -0.22)
)
grid_obj = bpy.context.active_object
grid_obj.name = "Cancellous_Trabecular_Bed"
grid_obj.data.materials.append(mat_bone)

# Procedural noise texture for cancellous trabecular porous texture
tex_clouds = bpy.data.textures.new("TrabecularPorosity", type='CLOUDS')
tex_clouds.noise_scale = 0.32
tex_clouds.noise_depth = 3

disp_mod = grid_obj.modifiers.new(name="TrabecularDisplace", type='DISPLACE')
disp_mod.texture = tex_clouds
disp_mod.strength = 0.16
disp_mod.mid_level = 0.5

smooth_mod = grid_obj.modifiers.new(name="TrabecularSmooth", type='SMOOTH')
smooth_mod.factor = 0.60
smooth_mod.iterations = 2

for poly in grid_obj.data.polygons:
    poly.use_smooth = True

grid_obj.parent = root

# 5. Create Deep Crimson Luminous Elements (Ruby Crystals & Vascular Nodes)
print("[5/6] Creating separate deep crimson luminous elements...")
mat_crimson = bpy.data.materials.new(name="Material_CrimsonLuminescence")
mat_crimson.use_nodes = True
c_nodes = mat_crimson.node_tree.nodes
c_bsdf = c_nodes.get("Principled BSDF")
if c_bsdf:
    c_bsdf.inputs["Base Color"].default_value = (0.88, 0.02, 0.08, 1.0)
    c_bsdf.inputs["Roughness"].default_value = 0.12
    if "Transmission Weight" in c_bsdf.inputs:
        c_bsdf.inputs["Transmission Weight"].default_value = 0.85
    elif "Transmission" in c_bsdf.inputs:
        c_bsdf.inputs["Transmission"].default_value = 0.85
    c_bsdf.inputs["IOR"].default_value = 1.76
    if "Emission Color" in c_bsdf.inputs:
        c_bsdf.inputs["Emission Color"].default_value = (1.0, 0.04, 0.10, 1.0)
        c_bsdf.inputs["Emission Strength"].default_value = 5.5
    elif "Emission" in c_bsdf.inputs:
        c_bsdf.inputs["Emission"].default_value = (1.0, 0.04, 0.10, 1.0)

crystal_sites = [
    {"name": "Crimson_Crystalline_Core", "loc": (1.25, 0.08, -0.15), "scale": 0.08, "count": 14},
    {"name": "Crimson_Metaphysis_Upper", "loc": (0.85, 0.82, -0.12), "scale": 0.06, "count": 8},
    {"name": "Crimson_Condyle_Cavity", "loc": (1.80, 0.88, -0.12), "scale": 0.06, "count": 8},
    {"name": "Crimson_Tibial_Bed", "loc": (1.28, -0.78, -0.12), "scale": 0.06, "count": 8},
]

random.seed(42)
created_crystal_meshes = []

for site in crystal_sites:
    cluster_pieces = []
    for i in range(site["count"]):
        angle = random.random() * math.pi * 2
        radius = random.uniform(0.02, 0.16)
        px = math.cos(angle) * radius
        py = math.sin(angle) * radius * 0.8
        pz = random.uniform(-0.03, 0.03)
        
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1,
            radius=site["scale"] * random.uniform(0.5, 1.2),
            location=(site["loc"][0] + px, site["loc"][1] + py, site["loc"][2] + pz)
        )
        gem = bpy.context.active_object
        gem.data.materials.append(mat_crimson)
        gem.rotation_euler = (random.random() * math.pi, random.random() * math.pi, random.random() * math.pi)
        cluster_pieces.append(gem)
    
    # Join cluster pieces into a single unified mesh object
    bpy.ops.object.select_all(action='DESELECT')
    for piece in cluster_pieces:
        piece.select_set(True)
    bpy.context.view_layer.objects.active = cluster_pieces[0]
    bpy.ops.object.join()
    
    cluster_obj = bpy.context.active_object
    cluster_obj.name = site["name"]
    cluster_obj.parent = root
    created_crystal_meshes.append(cluster_obj)

print("[5/6] Separate deep crimson luminous crystal elements created.")

# 6. Export to GLB
print("[6/6] Exporting optimized GLB asset...")
output_dirs = [
    'c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/assets/models',
    'c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/investigational_5class/assets/models'
]

bpy.ops.object.select_all(action='SELECT')

for d in output_dirs:
    os.makedirs(d, exist_ok=True)
    out_file = os.path.join(d, 'hero_bone_cavern.glb')
    bpy.ops.export_scene.gltf(
        filepath=out_file,
        export_format='GLB',
        export_apply=True,
        export_materials='EXPORT'
    )
    print(f"Exported: {out_file} ({os.path.getsize(out_file):,} bytes)")

print("=== [OSTEOXAI] BLENDER BONE MODEL GENERATION FINISHED SUCCESSFULLY ===")
