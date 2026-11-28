from PIL import Image

p8 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_8_img_1_FormXob.6e7cfbb589b22a1d19cbae328b2fd837.png")
p10 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_10_img_1_FormXob.3846ad11d19c076ea5d7060f8900b5b0.png")

print(f"p8 size: {p8.size}, p10 size: {p10.size}")

# Let's locate the Grad-CAM image inside p8:
# In p8 (1672 x 941):
# The Grad-CAM card is roughly from X = 320 to 910, Y = 145 to 820.
# Inside it, the radiograph image is roughly from X = 345 to 885, Y = 245 to 695.
gradcam_crop = p8.crop((345, 243, 885, 696))
gradcam_crop.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\p06_gradcam_ref.png")
print("Saved p06_gradcam_ref.png, size:", gradcam_crop.size)

# In p10 (1774 x 887):
# Look at the 4 satellite cards on the left of p10:
# 1. Grad-CAM++ (top left)
# 2. Grad-CAM (second)
# 3. SHAP (third)
# 4. LIME (bottom)
# Let's inspect the positions of the 4 images in p10:
# Each card has an image area on its right side:
# Card 1 (Grad-CAM++): image roughly X = 350 to 480, Y = 70 to 250
# Card 2 (Grad-CAM): image roughly X = 275 to 405, Y = 265 to 445
# Card 3 (SHAP): image roughly X = 240 to 370, Y = 460 to 640
# Card 4 (LIME): image roughly X = 300 to 430, Y = 675 to 855
