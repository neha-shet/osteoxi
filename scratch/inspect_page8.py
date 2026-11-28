from PIL import Image

im = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_8_img_1_FormXob.6e7cfbb589b22a1d19cbae328b2fd837.png")
print("Page 8 size:", im.size)

im10 = Image.open(r"C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_10_img_1_FormXob.3846ad11d19c076ea5d7060f8900b5b0.png")
print("Page 10 size:", im10.size)
