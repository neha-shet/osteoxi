import bpy
import mathutils
import math
import os

print("=== [OSTEOXAI] STARTING BLENDER BONE SYNTHESIS ===")

# 1. Clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# 2. Import genuine human anatomy from skeleton.glb
skeleton_path = 'c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/assets/models/skeleton.glb'
print(f"Loading anatomy from {skeleton_path}...")
bpy.ops.import_scene.gltf(filepath=skeleton_path)

# Extract key anatomical leg bones
bone_names = ['Femur.l.001', 'Tibia.l.001', 'Patella.l.001', 'Fibula.l.001']
extracted = {}
for name in bone_names:
    obj = bpy.data.objects.get(name)
    if obj:
        extracted[name] = obj
        print(f"Extracted {name}: {len(obj.data.vertices)} vertices")

# Collect objects to keep vs remove
to_keep = set(extracted.values())
for obj in list(bpy.data.objects):
    if obj not in to_keep:
        bpy.data.objects.remove(obj, do_unlink=True)

print(f"Kept {len(bpy.data.objects)} anatomical bones. Cleaning unused data...")
for block in bpy.data.meshes:
    if block.users == 0:
        bpy.data.meshes.remove(block)

# 3. Check orientation and dimensions of kept bones
for name, obj in extracted.items():
    print(f"{name}: loc={obj.location}, dims={obj.dimensions}")

print("=== EXTRACTION COMPLETE ===")
