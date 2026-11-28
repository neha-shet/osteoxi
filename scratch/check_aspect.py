from PIL import Image
im = Image.open(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\p05_radiograph_reference.png")
print("Size:", im.size, "Aspect ratio:", im.size[0] / im.size[1])
