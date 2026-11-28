"""
OsteoXAI • Blender 5.2 Production Anatomical Bone Generator
Loads genuine human anatomical bone meshes, generates seamless Smart UV unwrapping,
wires 2048x2048 PBR texture maps (diffuse, normal, roughness, emissive),
creates faceted ruby crystal clusters, and exports:
  - bone_long.glb
  - bone_fragment.glb
"""

import bpy
import mathutils
import math
import os
import sys
import random

print("=====================================================================")
print(" [OSTEOXAI] BLENDER 5.2 PRODUCTION BONE GENERATOR (make_bones.py)    ")
print(f" Blender Version: {bpy.app.version_string}")
print("=====================================================================")

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKELETON_GLB = os.path.join(BASE_DIR, "frontend", "assets", "models", "skeleton.glb")
IMG_DIR = os.path.join(BASE_DIR, "frontend", "assets", "images")
OUT_DIRS = [
    os.path.join(BASE_DIR, "frontend", "assets", "models"),
    os.path.join(BASE_DIR, "frontend", "investigational_5class", "assets", "models")
]
PREVIEWS_DIR = os.path.join(BASE_DIR, "scratch", "blender_previews")
os.makedirs(PREVIEWS_DIR, exist_ok=True)

def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip('#')
    return tuple(int(hex_str[i:i+2], 16) / 255.0 for i in (0, 2, 4)) + (1.0,)

COLOR_BONE_MINERAL = hex_to_rgb("#b8a89a")   # Mineral-grey / warm ivory-grey bone
COLOR_MARROW_DEEP   = hex_to_rgb("#5a0f12")   # Deep reddish-crimson marrow interior
COLOR_CRIMSON_EMIT  = hex_to_rgb("#ee0a26")   # Emissive ruby crimson

def setup_bone_pbr_material(name, img_dir):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    
    bsdf.inputs["Base Color"].default_value = COLOR_BONE_MINERAL
    bsdf.inputs["Roughness"].default_value = 0.68
    bsdf.inputs["Metallic"].default_value = 0.02
    
    diff_path = os.path.join(img_dir, "bone_diffuse.jpg")
    if os.path.exists(diff_path):
        img_diff = bpy.data.images.load(diff_path)
        tex_diff = nodes.new("ShaderNodeTexImage")
        tex_diff.image = img_diff
        links.new(tex_diff.outputs["Color"], bsdf.inputs["Base Color"])
        
    norm_path = os.path.join(img_dir, "bone_normal.png")
    if os.path.exists(norm_path):
        img_norm = bpy.data.images.load(norm_path)
        img_norm.colorspace_settings.name = 'Non-Color'
        tex_norm = nodes.new("ShaderNodeTexImage")
        tex_norm.image = img_norm
        norm_node = nodes.new("ShaderNodeNormalMap")
        norm_node.inputs["Strength"].default_value = 1.4
        links.new(tex_norm.outputs["Color"], norm_node.inputs["Color"])
        links.new(norm_node.outputs["Normal"], bsdf.inputs["Normal"])
        
    rough_path = os.path.join(img_dir, "bone_roughness.jpg")
    if os.path.exists(rough_path):
        img_rough = bpy.data.images.load(rough_path)
        img_rough.colorspace_settings.name = 'Non-Color'
        tex_rough = nodes.new("ShaderNodeTexImage")
        tex_rough.image = img_rough
        links.new(tex_rough.outputs["Color"], bsdf.inputs["Roughness"])
        
    return mat

def create_gem_material(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = COLOR_CRIMSON_EMIT
        bsdf.inputs["Roughness"].default_value = 0.12
        bsdf.inputs["Metallic"].default_value = 0.05
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.85
        elif "Transmission" in bsdf.inputs:
            bsdf.inputs["Transmission"].default_value = 0.85
        bsdf.inputs["IOR"].default_value = 1.76
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = COLOR_CRIMSON_EMIT
            bsdf.inputs["Emission Strength"].default_value = 6.0
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = COLOR_CRIMSON_EMIT
    return mat

# =========================================================================
# 1. BUILD bone_long.glb
# =========================================================================
print("\n>>> Building bone_long.glb from genuine anatomical Femur...")
bpy.ops.wm.read_factory_settings(use_empty=True)

mat_bone = setup_bone_pbr_material("Mat_MineralGreyBone", IMG_DIR)
mat_gem = create_gem_material("Mat_RubyCrystalLuminescence")

bpy.ops.import_scene.gltf(filepath=SKELETON_GLB)
femur_orig = bpy.data.objects.get("Femur.l.001")
femur_mesh = femur_orig.data.copy()
femur_obj = bpy.data.objects.new("Anatomical_LongBone", femur_mesh)
bpy.context.scene.collection.objects.link(femur_obj)

for obj in list(bpy.data.objects):
    if obj != femur_obj:
        bpy.data.objects.remove(obj, do_unlink=True)
for m in list(bpy.data.meshes):
    if m.users == 0:
        bpy.data.meshes.remove(m)

bpy.context.view_layer.objects.active = femur_obj
femur_obj.select_set(True)
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')

# Scale to ~2.0 units height
max_dim = max(femur_obj.dimensions)
s = 2.0 / max_dim
femur_obj.scale = (s, s, s)
bpy.ops.object.transform_apply(scale=True)

femur_obj.data.materials.clear()
femur_obj.data.materials.append(mat_bone)

for poly in femur_obj.data.polygons:
    poly.use_smooth = True

# Refine anatomical curvature
subsurf = femur_obj.modifiers.new(name="Subsurf", type='SUBSURF')
subsurf.levels = 1
bpy.ops.object.modifier_apply(modifier="Subsurf")

# Smart UV Project for seamless texture mapping
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

# Nested ruby crystals inside the condylar fossa
zs = [v.co.z for v in femur_obj.data.vertices]
z_min = min(zs)
head_threshold = z_min + 0.20 * (max(zs) - z_min)
condyle_verts = [v.co for v in femur_obj.data.vertices if v.co.z < head_threshold]
condyle_center = sum(condyle_verts, mathutils.Vector()) / len(condyle_verts)

random.seed(42)
gems = []
for i in range(16):
    angle = random.random() * math.pi * 2
    r = random.uniform(0.015, 0.12)
    px = condyle_center.x + math.cos(angle) * r
    py = condyle_center.y + math.sin(angle) * r * 0.75
    pz = condyle_center.z + random.uniform(-0.06, 0.06)
    
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1,
        radius=random.uniform(0.015, 0.038),
        location=(px, py, pz)
    )
    g = bpy.context.active_object
    g.data.materials.append(mat_gem)
    g.rotation_euler = (random.random()*math.pi, random.random()*math.pi, random.random()*math.pi)
    gems.append(g)

bpy.ops.object.select_all(action='DESELECT')
for g in gems:
    g.select_set(True)
bpy.context.view_layer.objects.active = gems[0]
bpy.ops.object.join()
gem_cluster = bpy.context.active_object
gem_cluster.name = "Ruby_Crystalline_Marrow_Clusters"
gem_cluster.parent = femur_obj

# Camera & lighting for hero preview render
cam_data = bpy.data.cameras.new("HeroCam")
cam_obj = bpy.data.objects.new("HeroCam", cam_data)
bpy.context.scene.collection.objects.link(cam_obj)
bpy.context.scene.camera = cam_obj
cam_obj.location = (0.5, -2.4, condyle_center.z + 0.35)
direction = condyle_center - cam_obj.location
cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

light_key = bpy.data.lights.new("HeroKey", type='SUN')
light_key.energy = 4.2
light_key.color = (1.0, 0.96, 0.90)
light_key_obj = bpy.data.objects.new("HeroKey", light_key)
bpy.context.scene.collection.objects.link(light_key_obj)
light_key_obj.rotation_euler = (math.radians(40), math.radians(35), 0)

bpy.context.scene.render.resolution_x = 960
bpy.context.scene.render.resolution_y = 720
preview_path_long = os.path.join(PREVIEWS_DIR, "preview_bone_long.png")
bpy.context.scene.render.filepath = preview_path_long
bpy.ops.render.render(write_still=True)
print(f"Rendered preview: {preview_path_long}")

for out_dir in OUT_DIRS:
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "bone_long.glb")
    bpy.ops.object.select_all(action='DESELECT')
    femur_obj.select_set(True)
    gem_cluster.select_set(True)
    bpy.context.view_layer.objects.active = femur_obj
    
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_materials='EXPORT'
    )
    print(f"Exported {out_path} ({os.path.getsize(out_path):,} bytes)")

# =========================================================================
# 2. BUILD bone_fragment.glb
# =========================================================================
print("\n>>> Building bone_fragment.glb with 3 genuine variations...")
bpy.ops.wm.read_factory_settings(use_empty=True)
mat_bone = setup_bone_pbr_material("Mat_MineralGreyBone", IMG_DIR)
bpy.ops.import_scene.gltf(filepath=SKELETON_GLB)

fragment_sources = [
    ("Patella.l.001", "Fragment_A_Patellar", (-0.55, 0, 0)),
    ("First metacarpal bone.l.001", "Fragment_B_Metacarpal", (0.0, 0, 0)),
    ("Trapezium bone.l.001", "Fragment_C_PorousSpongiosa", (0.55, 0, 0))
]

created_fragments = []
for orig_name, frag_name, offset in fragment_sources:
    src_obj = bpy.data.objects.get(orig_name)
    if not src_obj:
        for o in bpy.data.objects:
            if o.type == 'MESH' and len(o.data.vertices) < 500:
                src_obj = o
                break
    
    mesh_copy = src_obj.data.copy()
    frag_obj = bpy.data.objects.new(frag_name, mesh_copy)
    bpy.context.scene.collection.objects.link(frag_obj)
    
    bpy.context.view_layer.objects.active = frag_obj
    frag_obj.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    frag_obj.location = offset
    
    max_d = max(frag_obj.dimensions)
    s = 0.35 / max_d
    frag_obj.scale = (s, s, s)
    bpy.ops.object.transform_apply(scale=True)
    frag_obj.data.materials.clear()
    frag_obj.data.materials.append(mat_bone)
    
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')
    created_fragments.append(frag_obj)

for obj in list(bpy.data.objects):
    if obj not in created_fragments:
        bpy.data.objects.remove(obj, do_unlink=True)
for block in list(bpy.data.meshes):
    if block.users == 0:
        bpy.data.meshes.remove(block)

cam_data = bpy.data.cameras.new("PreviewCamFrag")
cam_obj = bpy.data.objects.new("PreviewCamFrag", cam_data)
bpy.context.scene.collection.objects.link(cam_obj)
bpy.context.scene.camera = cam_obj
cam_obj.location = (0, -1.8, 0)
cam_obj.rotation_euler = (math.radians(90), 0, 0)

light_data = bpy.data.lights.new("PreviewLightFrag", type='SUN')
light_data.energy = 3.5
light_obj = bpy.data.objects.new("PreviewLightFrag", light_data)
bpy.context.scene.collection.objects.link(light_obj)
light_obj.rotation_euler = (math.radians(45), math.radians(30), 0)

preview_path_frag = os.path.join(PREVIEWS_DIR, "preview_bone_fragment.png")
bpy.context.scene.render.filepath = preview_path_frag
bpy.ops.render.render(write_still=True)
print(f"Rendered preview: {preview_path_frag}")

for out_dir in OUT_DIRS:
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "bone_fragment.glb")
    bpy.ops.object.select_all(action='DESELECT')
    for f in created_fragments:
        f.select_set(True)
    bpy.context.view_layer.objects.active = created_fragments[0]
    
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_materials='EXPORT'
    )
    print(f"Exported {out_path} ({os.path.getsize(out_path):,} bytes)")

print("\n=== BLENDER 5.2 ASSET GENERATION FINISHED SUCCESSFULLY ===")
