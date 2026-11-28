import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/assets/models/skeleton.glb')

femur = bpy.data.objects.get('Femur.l.001')
tibia = bpy.data.objects.get('Tibia.l.001')
patella = bpy.data.objects.get('Patella.l.001')

print("FOUND:")
print("Femur:", femur.name if femur else None)
print("Tibia:", tibia.name if tibia else None)
print("Patella:", patella.name if patella else None)

if femur:
    print("Femur matrix:", femur.matrix_world)
    print("Femur vertices:", len(femur.data.vertices))
    # Bounding box in world coordinates
    bbox = [femur.matrix_world @ bpy.mathutils.Vector(corner) for corner in femur.bound_box]
    min_x = min(v.x for v in bbox)
    max_x = max(v.x for v in bbox)
    min_y = min(v.y for v in bbox)
    max_y = max(v.y for v in bbox)
    min_z = min(v.z for v in bbox)
    max_z = max(v.z for v in bbox)
    print(f"Femur World BBox: X[{min_x:.3f}, {max_x:.3f}], Y[{min_y:.3f}, {max_y:.3f}], Z[{min_z:.3f}, {max_z:.3f}]")

if tibia:
    bbox = [tibia.matrix_world @ bpy.mathutils.Vector(corner) for corner in tibia.bound_box]
    print(f"Tibia World BBox: X[{min(v.x for v in bbox):.3f}, {max(v.x for v in bbox):.3f}], Y[{min(v.y for v in bbox):.3f}, {max(v.y for v in bbox):.3f}], Z[{min(v.z for v in bbox):.3f}, {max(v.z for v in bbox):.3f}]")
