from PIL import Image

# Load original p01 image
im = Image.open('frontend/investigational_5class/assets/images/hero_bone_cavern_p01.jpg')
W, H = im.size # 1536, 512

# Simulate 1920x1080 viewport with background-size: cover; background-position: right center;
viewport_w = 1920
viewport_h = 1080

scale = viewport_h / H # 1080 / 512 = 2.109375
scaled_w = int(W * scale) # 3240
scaled_h = viewport_h # 1080

im_scaled = im.resize((scaled_w, scaled_h), Image.Resampling.LANCZOS)

# Align to right: crop [scaled_w - viewport_w, 0, scaled_w, viewport_h]
left_crop = scaled_w - viewport_w
frame_right = im_scaled.crop((left_crop, 0, scaled_w, viewport_h))
frame_right.save('scratch/test_framing_right.png')
print(f'Saved test_framing_right.png! Left crop offset was {left_crop} px (scaled) = {left_crop/scale} px (original).')

# Also test background-position: 75% center
pos_pct = 0.85
x_offset = int((scaled_w - viewport_w) * pos_pct)
frame_pct = im_scaled.crop((x_offset, 0, x_offset + viewport_w, viewport_h))
frame_pct.save('scratch/test_framing_pct85.png')
print('Saved test_framing_pct85.png!')
