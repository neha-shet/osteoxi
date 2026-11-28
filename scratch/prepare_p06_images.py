from PIL import Image

im10 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_10_img_1_FormXob.3846ad11d19c076ea5d7060f8900b5b0.png")
# Let's crop the 4 XAI image regions from page 10:
# 1. Grad-CAM++ (top left): X ~ 350 to 520, Y ~ 60 to 260
# In card 1: the image is roughly from X = 352 to 500, Y = 62 to 260
gcpp = im10.crop((352, 60, 498, 258))
gcpp.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\p06_gcpp_ref.png")

# 2. Grad-CAM (second card): X ~ 275 to 420, Y ~ 260 to 455
gcam = im10.crop((275, 260, 420, 455))
gcam.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\p06_gcam_p10.png")

# 3. SHAP (third card): X ~ 250 to 395, Y ~ 460 to 650
shap = im10.crop((250, 458, 395, 650))
shap.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\p06_shap_ref.png")

# 4. LIME (bottom card): X ~ 310 to 455, Y ~ 675 to 870
lime = im10.crop((310, 675, 455, 870))
lime.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\p06_lime_ref.png")

# And for Combined View, let's create a combined composite of gcpp and shap
im8 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_8_img_1_FormXob.6e7cfbb589b22a1d19cbae328b2fd837.png")
# In page 8, Card 4 (Combined View) is at the far right:
# Let's see Card 4 crop in page 8:
c4 = im8.crop((1420, 240, 1615, 735))
c4.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\p06_combined_raw.png")

print("Saved all reference crops successfully!")
