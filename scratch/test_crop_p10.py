from PIL import Image

im10 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_10_img_1_FormXob.3846ad11d19c076ea5d7060f8900b5b0.png")
# Let's inspect the cards on the left of page 10:
# Card 1 (Grad-CAM++): around top left
# Let's crop candidate regions and save to scratch:
c1 = im10.crop((195, 65, 275, 245))
c1.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c1.png")

c2 = im10.crop((155, 260, 235, 435))
c2.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c2.png")

c3 = im10.crop((140, 460, 220, 630))
c3.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c3.png")

c4 = im10.crop((175, 675, 255, 845))
c4.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\crop_c4.png")

print("Cropped 4 candidate regions from page 10.")
