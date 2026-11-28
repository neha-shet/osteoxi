from PIL import Image

im10 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_10_img_1_FormXob.3846ad11d19c076ea5d7060f8900b5b0.png")
# Width is 1774. The cards are on the left third (0 to 600)
# Card 1 (Grad-CAM++):
# Let's crop X = 320 to 520, Y = 50 to 260
c1 = im10.crop((345, 60, 520, 260))
c1.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c1_img.png")

# Card 2 (Grad-CAM):
c2 = im10.crop((260, 255, 435, 455))
c2.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c2_img.png")

# Card 3 (SHAP):
c3 = im10.crop((240, 460, 415, 660))
c3.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c3_img.png")

# Card 4 (LIME):
c4 = im10.crop((300, 675, 475, 875))
c4.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c4_img.png")
print("Saved 4 card images!")
