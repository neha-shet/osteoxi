from PIL import Image

im10 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_10_img_1_FormXob.3846ad11d19c076ea5d7060f8900b5b0.png")
# im10 is 1774 x 887
# Let's crop the 4 XAI heatmaps on the left of page 10:
# Card 1 (Grad-CAM++): top-left
gcpp = im10.crop((195, 60, 280, 260))
gcpp.save(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\scratch\test_gcpp.png")

# Let's inspect the cards in page 10 by finding their exact coordinates
print("Page 10 dimensions:", im10.size)
