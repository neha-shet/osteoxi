"""
OsteoXAI • High-Resolution Anatomical Bone PBR Texture Synthesizer (2048x2048)
Creates authentic trabecular cancellous bone diffuse (#b8a89a with #5a0f12 deep marrow pores),
normal map (micro-trabecular depth), and roughness map.
"""

import os
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

def create_bone_pbr_textures(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    size = 2048
    print(f"[PBR] Generating 2048x2048 authentic bone PBR texture maps in {out_dir}...")
    
    np.random.seed(42)
    
    # 1. Base cellular trabecular lattice
    # Create random osteoid pore centers
    num_pores = 1200
    pts_y = np.random.randint(0, size, size=num_pores)
    pts_x = np.random.randint(0, size, size=num_pores)
    
    grid = np.ones((size, size), dtype=np.uint8)
    grid[pts_y, pts_x] = 0
    
    # Distance transform creates Voronoi cell walls
    dist1 = distance_transform_edt(grid)
    # Secondary micro-pores
    num_micro = 6000
    m_pts_y = np.random.randint(0, size, size=num_micro)
    m_pts_x = np.random.randint(0, size, size=num_micro)
    grid_m = np.ones((size, size), dtype=np.uint8)
    grid_m[m_pts_y, m_pts_x] = 0
    dist2 = distance_transform_edt(grid_m)
    
    # Normalized heightfield: 0 = deepest pore, 1 = surface cortical ridge
    h1 = np.clip(dist1 / 35.0, 0.0, 1.0)
    h2 = np.clip(dist2 / 16.0, 0.0, 1.0)
    
    # Combined trabecular porous heightfield
    height = 0.65 * h1 + 0.35 * h2
    height = gaussian_filter(height, 1.5)
    
    # Add subtle bone grain noise
    grain = np.random.randn(size // 4, size // 4).astype(np.float32)
    grain = cv2.resize(grain, (size, size), interpolation=cv2.INTER_CUBIC)
    grain = gaussian_filter(grain, 1.0)
    height += 0.04 * (grain - grain.mean())
    height = np.clip(height, 0.0, 1.0)
    
    # 2. Diffuse Map (BGR for OpenCV):
    # Mineral-grey cortical bone: #b8a89a -> RGB(184, 168, 154) -> BGR(154, 168, 184)
    # Warm ivory highlights: #c9bea0 -> BGR(160, 190, 201)
    # Deep marrow interior: #5a0f12 -> RGB(90, 15, 18) -> BGR(18, 15, 90)
    # Ruby glowing vascular nodes: #880014 -> BGR(20, 0, 136)
    
    diffuse = np.zeros((size, size, 3), dtype=np.float32)
    
    # Color interpolation based on height/pore depth:
    # Deep pores (height < 0.45): Deep crimson marrow #5a0f12
    # Medium depth (0.45 <= height < 0.70): transition from marrow to osteoid mineral
    # Ridges (height >= 0.70): Natural mineral-grey bone #b8a89a
    
    marrow_bgr = np.array([18.0, 15.0, 90.0], dtype=np.float32)
    ruby_bgr   = np.array([12.0, 5.0, 140.0], dtype=np.float32)
    bone_bgr   = np.array([154.0, 168.0, 184.0], dtype=np.float32)
    ivory_bgr  = np.array([168.0, 182.0, 198.0], dtype=np.float32)
    
    # Deepest marrow core
    t_marrow = np.clip(height / 0.50, 0.0, 1.0)
    # Add subtle ruby luminescence in the deepest pits
    core_mask = np.clip((0.25 - height) / 0.25, 0.0, 1.0)
    deep_color = marrow_bgr * (1.0 - core_mask[..., None]) + ruby_bgr * core_mask[..., None]
    
    # Bone surface color
    t_bone = np.clip((height - 0.50) / 0.50, 0.0, 1.0)
    surface_color = bone_bgr * (1.0 - t_bone[..., None]) + ivory_bgr * t_bone[..., None]
    
    # Final diffuse blend
    diffuse = deep_color * (1.0 - t_marrow[..., None]) + surface_color * t_marrow[..., None]
    diffuse = np.clip(diffuse, 0.0, 255.0).astype(np.uint8)
    
    diffuse_path = os.path.join(out_dir, "bone_diffuse.jpg")
    cv2.imwrite(diffuse_path, diffuse, [cv2.IMWRITE_JPEG_QUALITY, 96])
    print(f"Saved {diffuse_path}")
    
    # 3. Normal Map:
    # Compute gradients from heightfield
    height32 = height.astype(np.float32)
    sobel_x = cv2.Sobel(height32, cv2.CV_32F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(height32, cv2.CV_32F, 0, 1, ksize=3)
    
    strength = 3.5
    nx = -sobel_x * strength
    ny = -sobel_y * strength
    nz = np.ones_like(nx)
    norm = np.sqrt(nx**2 + ny**2 + nz**2) + 1e-6
    
    nx /= norm
    ny /= norm
    nz /= norm
    
    # Encode into standard tangent-space normal map [0, 255]
    # R = nx, G = ny, B = nz (in RGB) -> BGR: B=nz, G=ny, R=nx
    norm_r = ((nx * 0.5 + 0.5) * 255).astype(np.uint8)
    norm_g = ((ny * 0.5 + 0.5) * 255).astype(np.uint8)
    norm_b = ((nz * 0.5 + 0.5) * 255).astype(np.uint8)
    normal_map = cv2.merge([norm_b, norm_g, norm_r])
    
    normal_path = os.path.join(out_dir, "bone_normal.png")
    cv2.imwrite(normal_path, normal_map)
    print(f"Saved {normal_path}")
    
    # 4. Roughness Map:
    # Marrow is moist/glossy (roughness ~0.35), cortical bone is dry/rough (roughness ~0.72)
    roughness = 0.35 + 0.38 * t_marrow
    roughness = np.clip(roughness * 255.0, 0, 255).astype(np.uint8)
    roughness_path = os.path.join(out_dir, "bone_roughness.jpg")
    cv2.imwrite(roughness_path, roughness, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"Saved {roughness_path}")
    
    # 5. Emissive Map:
    # Subtle deep crimson emission only in deepest pores
    emissive = np.zeros((size, size, 3), dtype=np.uint8)
    emit_strength = np.clip((0.30 - height) / 0.30, 0.0, 1.0)
    emissive[:, :, 2] = (emit_strength * 180).astype(np.uint8)  # R channel
    emissive[:, :, 0] = (emit_strength * 25).astype(np.uint8)   # B channel
    emissive_path = os.path.join(out_dir, "bone_emissive.jpg")
    cv2.imwrite(emissive_path, emissive, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"Saved {emissive_path}")

if __name__ == '__main__':
    for p in [
        "c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/assets/images",
        "c:/Users/dell/Downloads/Bone_Cancer_Explainable_AI_OsteoXAI_Final/osteo_xai_system/frontend/investigational_5class/assets/images"
    ]:
        create_bone_pbr_textures(p)
