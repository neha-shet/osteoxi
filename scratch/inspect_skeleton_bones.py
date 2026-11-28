import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/assets/models/skeleton.glb')

mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
print(f"TOTAL MESH OBJECTS: {len(mesh_objs)}")

# Filter for long bones: femur, tibia, fibula, humerus, pelvis, etc.
keywords = ['femur', 'tibia', 'humerus', 'pelvis', 'radius', 'ulna', 'fibula', 'bone', 'knee', 'joint']
matches = []
for o in mesh_objs:
    lower_name = o.name.lower()
    if any(k in lower_name for k in keywords):
        matches.append((o.name, len(o.data.vertices)))

print(f"MATCHES FOUND: {len(matches)}")
for name, vcount in sorted(matches, key=lambda x: -x[1])[:30]:
    print(f"  {name}: {vcount} vertices")

if not matches:
    print("NO NAME MATCHES! Listing top 20 meshes by vertex count:")
    for o in sorted(mesh_objs, key=lambda x: -len(x.data.vertices))[:20]:
        print(f"  {o.name}: {len(o.data.vertices)} vertices")
