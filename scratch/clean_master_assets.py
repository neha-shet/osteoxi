import os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

def create_clean_hero_assets():
    p1 = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_2_img_1_FormXob.3f785c7938d272122683dcb22b31a32b.jpg'
    p2 = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_3_img_1_FormXob.460b863fee8280779a2548ab667e138c.jpg'
    
    im1 = Image.open(p1).convert('RGB')
    arr1 = np.array(im1, dtype=float)
    
    # 1. Clean Top Nav & Logo (y: 0 to 75, full width)
    # Background across y 0-75 is near black atmospheric void
    # Create smooth gradient between left and right void
    top_strip = arr1[0:75, :].copy()
    # Mask text in top strip: any brightness > 35
    top_bright = np.max(top_strip, axis=-1)
    mask_top = top_bright > 30
    # Replace top text with atmospheric void background
    bg_top_color = np.array([10.0, 8.0, 7.0])
    for y in range(75):
        # subtle radial blend
        for x in range(1536):
            if mask_top[y, x]:
                # blend with surrounding dark void
                arr1[y, x] = bg_top_color
                
    # 2. Clean Left Side Track and Editorial Text (x: 0 to 455, y: 70 to 400)
    # In this region, background is deep dark void with soft falloff toward x=450
    # Any pixel with brightness > 40 or high saturation (red text 'THE BONE.') is text
    left_roi = arr1[70:400, 0:455]
    left_bright = np.max(left_roi, axis=-1)
    # Red text has high R and low G,B
    left_red = (left_roi[:, :, 0] > 70) & (left_roi[:, :, 1] < 50)
    left_mask = (left_bright > 36) | left_red
    
    # Fill left text with deep dark void gradient
    for y_idx in range(left_roi.shape[0]):
        for x_idx in range(left_roi.shape[1]):
            if left_mask[y_idx, x_idx]:
                # Sample local dark void (from x=10-30 at same y)
                ref_color = arr1[70 + y_idx, max(0, min(25, x_idx))]
                # Add tiny natural noise
                noise = np.random.uniform(-1.5, 1.5, 3)
                arr1[70 + y_idx, x_idx] = np.clip(ref_color + noise, 0, 255)

    # 3. Clean Bottom Right Metadata Column (x: 1300 to 1536, y: 250 to 360)
    br_roi = arr1[250:360, 1300:1536]
    br_bright = np.max(br_roi, axis=-1)
    br_mask = br_bright > 35
    for y_idx in range(br_roi.shape[0]):
        for x_idx in range(br_roi.shape[1]):
            if br_mask[y_idx, x_idx]:
                ref_color = arr1[250 + y_idx, 1535]
                noise = np.random.uniform(-1.0, 1.0, 3)
                arr1[250 + y_idx, 1300 + x_idx] = np.clip(ref_color + noise, 0, 255)

    # 4. Clean Reticle (x: 750 to 845, y: 195 to 285)
    # The reticle circle and cursor arrows are thin white/red pixels (intensity > 140, or high contrast)
    ret_roi = arr1[195:285, 750:845]
    ret_gray = np.mean(ret_roi, axis=-1)
    # The reticle lines are distinctly white (gray > 160)
    ret_mask = ret_gray > 155
    # Dilate mask slightly by 1 pixel
    from scipy.ndimage import binary_dilation
    ret_mask_dil = binary_dilation(ret_mask, iterations=2)
    
    # Inpaint reticle using surrounding pixels
    # For each masked pixel, interpolate from nearest unmasked neighbor
    coords_y, coords_x = np.nonzero(ret_mask_dil)
    if len(coords_y) > 0:
        # Use simple gaussian-weighted inpaint from unmasked neighbors
        for y_idx, x_idx in zip(coords_y, coords_x):
            # 5x5 window
            y1 = max(0, y_idx - 3)
            y2 = min(ret_roi.shape[0], y_idx + 4)
            x1 = max(0, x_idx - 3)
            x2 = min(ret_roi.shape[1], x_idx + 4)
            win = ret_roi[y1:y2, x1:x2]
            win_mask = ret_mask_dil[y1:y2, x1:x2]
            unmasked = win[~win_mask]
            if len(unmasked) > 0:
                ret_roi[y_idx, x_idx] = np.mean(unmasked, axis=0)
            else:
                ret_roi[y_idx, x_idx] = np.array([80.0, 10.0, 15.0]) # deep ruby cavity color
        arr1[195:285, 750:845] = ret_roi

    clean_im1 = Image.fromarray(np.clip(arr1, 0, 255).astype(np.uint8))
    # Apply subtle 0.5 blur to inpainting seams if needed
    clean_im1.save(r'c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\investigational_5class\assets\images\hero_bone_cavern_p01.jpg', quality=98)
    clean_im1.save(r'c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\hero_bone_cavern_p01.jpg', quality=98)
    print("Cleaned hero_bone_cavern_p01.jpg created successfully!")

    # Process Phase 02
    im2 = Image.open(p2).convert('RGB')
    arr2 = np.array(im2, dtype=float)
    # Clean top nav & left text on p02
    top_strip2 = arr2[0:75, :].copy()
    mask_top2 = np.max(top_strip2, axis=-1) > 30
    for y in range(75):
        for x in range(1536):
            if mask_top2[y, x]:
                arr2[y, x] = bg_top_color
                
    left_roi2 = arr2[70:400, 0:455]
    left_mask2 = (np.max(left_roi2, axis=-1) > 36) | ((left_roi2[:, :, 0] > 70) & (left_roi2[:, :, 1] < 50))
    for y_idx in range(left_roi2.shape[0]):
        for x_idx in range(left_roi2.shape[1]):
            if left_mask2[y_idx, x_idx]:
                ref_color = arr2[70 + y_idx, max(0, min(25, x_idx))]
                noise = np.random.uniform(-1.5, 1.5, 3)
                arr2[70 + y_idx, x_idx] = np.clip(ref_color + noise, 0, 255)

    clean_im2 = Image.fromarray(np.clip(arr2, 0, 255).astype(np.uint8))
    clean_im2.save(r'c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\investigational_5class\assets\images\hero_bone_cavern_p02.jpg', quality=98)
    clean_im2.save(r'c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\images\hero_bone_cavern_p02.jpg', quality=98)
    print("Cleaned hero_bone_cavern_p02.jpg created successfully!")

if __name__ == '__main__':
    create_clean_hero_assets()
