import os
import time
import json
import struct
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

def generate_authentic_3d_bone_cavern():
    t0 = time.time()
    print("Generating Authentic Cancellous Bone 3D Model from Reference Anatomy...")

    ref_path = r'C:\Users\dell\.gemini\antigravity\brain\11d8158d-ed33-4e60-a3a8-82883081b494\master_reference_extracted\images\page_2_img_1_FormXob.3f785c7938d272122683dcb22b31a32b.jpg'
    img = Image.open(ref_path).convert('RGB')
    W, H = img.size  # 1536, 512
    arr = np.array(img, dtype=np.float32)

    # 1. High-precision Inpainting of Reticle & Cursor in Middle
    # Reticle circle is centered around x=798, y=242 with radius ~50
    # Cursor arrow is near center of reticle
    ret_x0, ret_x1 = 740, 860
    ret_y0, ret_y1 = 185, 295
    ret_patch = arr[ret_y0:ret_y1, ret_x0:ret_x1].copy()
    
    # Cursor and circle lines have high brightness or high white contrast
    gray_patch = np.mean(ret_patch, axis=-1)
    ret_mask = (gray_patch > 165) | ((ret_patch[:, :, 0] > 180) & (ret_patch[:, :, 1] > 180) & (ret_patch[:, :, 2] > 180))
    # Dilate mask
    ret_mask_dil = ndimage.binary_dilation(ret_mask, iterations=3)

    coords_y, coords_x = np.nonzero(ret_mask_dil)
    for y_idx, x_idx in zip(coords_y, coords_x):
        # Sample non-masked neighbors
        win_size = 5
        yA = max(0, y_idx - win_size)
        yB = min(ret_patch.shape[0], y_idx + win_size + 1)
        xA = max(0, x_idx - win_size)
        xB = min(ret_patch.shape[1], x_idx + win_size + 1)
        sub = ret_patch[yA:yB, xA:xB]
        sub_m = ret_mask_dil[yA:yB, xA:xB]
        valid = sub[~sub_m]
        if len(valid) > 0:
            ret_patch[y_idx, x_idx] = np.mean(valid, axis=0)
        else:
            # Ruby cavity tone fallback
            ret_patch[y_idx, x_idx] = np.array([120.0, 15.0, 20.0], dtype=np.float32)

    arr[ret_y0:ret_y1, ret_x0:ret_x1] = ret_patch

    # 2. Clean Top Nav & Side Typography regions
    # Top strip (y < 75)
    bg_void = np.array([3.0, 5.0, 8.0], dtype=np.float32)  # #030508
    for y in range(70):
        # Mask text pixels (brightness > 35)
        bright = np.max(arr[y, :], axis=-1)
        m = bright > 32
        arr[y, m] = bg_void

    # Left typography region (x < 480, y between 60 and 420)
    for y in range(60, 420):
        for x in range(480):
            # Check if this pixel is text (white/light gray or bright red 'THE BONE.')
            p = arr[y, x]
            is_white_text = np.mean(p) > 42
            is_red_text = (p[0] > 75) and (p[1] < 45) and (p[2] < 45)
            if is_white_text or is_red_text:
                # Bone background in left region is dark void fading to bone edge around x=420-460
                ref_x = min(x, 40)
                arr[y, x] = arr[y, ref_x]

    # Right column text (x > 1300, y between 230 and 340)
    for y in range(230, 340):
        for x in range(1300, W):
            if np.mean(arr[y, x]) > 38:
                arr[y, x] = arr[y, 1530]

    clean_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    
    # Save clean diffuse map
    diffuse_paths = [
        os.path.join('frontend', 'assets', 'images', 'bone_cavern_diffuse.jpg'),
        os.path.join('frontend', 'investigational_5class', 'assets', 'images', 'bone_cavern_diffuse.jpg')
    ]
    for dp in diffuse_paths:
        os.makedirs(os.path.dirname(os.path.abspath(dp)), exist_ok=True)
        clean_img.save(dp, quality=96)
    print(f"Clean diffuse map saved ({clean_img.size})")

    # 3. Compute High-Fidelity Anatomical Height/Depth Displacement Map
    # Bone lightness denotes ridge elevation
    # Cavity interiors (high red, low green/blue) denote deep cavern hollows
    arr_clean = np.array(clean_img, dtype=np.float32)
    R = arr_clean[:, :, 0]
    G = arr_clean[:, :, 1]
    B = arr_clean[:, :, 2]

    # Luminance of warm bone mineral:
    bone_lum = (0.299 * R + 0.587 * G + 0.114 * B) / 255.0

    # Cavity indicator: deep red luminescence with low green/blue
    cavity_mask = np.clip((R - np.maximum(G, B) * 1.3) / 120.0, 0.0, 1.0)
    
    # Raw height: ridges are high (+0.35), dark void is 0.0, cavity centers drop deep (-0.85)
    # Background void on left is 0.0
    height_map = bone_lum * 0.45 - cavity_mask * 0.95

    # Smooth base curvature
    ny_grid, nx_grid = 240, 320
    from scipy.ndimage import zoom
    h_resampled = zoom(height_map, (ny_grid / H, nx_grid / W), order=1)

    # 4. Generate 3D Landscape Mesh Vertices
    x_min, x_max = 0.35, 3.45
    y_min, y_max = -1.80, 1.80
    x_vals = np.linspace(x_min, x_max, nx_grid, dtype=np.float32)
    y_vals = np.linspace(y_min, y_max, ny_grid, dtype=np.float32)
    X, Y = np.meshgrid(x_vals, y_vals, indexing='xy')

    # Flip Y so row 0 is top (+Y in 3D world)
    Z = np.flipud(h_resampled).astype(np.float32)

    # Add gentle overall 3D shell curvature (curves away toward edges)
    shell_curv = 0.15 - 0.04 * (X - 1.6)**2 - 0.035 * Y**2
    Z += shell_curv

    # Organic Edge Falloff so mesh edges recede gracefully into darkness
    # Left edge organic falloff (x < 0.85)
    x_edge = 0.65 + 0.15 * Y - 0.06 * Y**2
    left_dist = np.clip((x_edge + 0.40 - X) / 0.40, 0.0, 1.0)
    Z -= 1.40 * np.power(left_dist, 1.5)

    # Top boundary falloff
    top_dist = np.clip((Y - 1.25) / 0.55, 0.0, 1.0)
    Z -= 1.30 * np.power(top_dist, 1.6)

    # Bottom boundary falloff
    bot_dist = np.clip((-1.25 - Y) / 0.55, 0.0, 1.0)
    Z -= 1.30 * np.power(bot_dist, 1.6)

    # Right boundary falloff
    right_dist = np.clip((X - 2.90) / 0.55, 0.0, 1.0)
    Z -= 1.30 * np.power(right_dist, 1.6)

    # 5. Compute Smooth Analytical Surface Normals
    dx_step = (x_max - x_min) / (nx_grid - 1)
    dy_step = (y_max - y_min) / (ny_grid - 1)

    dZ_dx = np.gradient(Z, dx_step, axis=1)
    dZ_dy = np.gradient(Z, dy_step, axis=0)

    Nx = -dZ_dx
    Ny = -dZ_dy
    Nz = np.ones_like(Z)

    N_len = np.sqrt(Nx*Nx + Ny*Ny + Nz*Nz)
    Nx /= N_len
    Ny /= N_len
    Nz /= N_len

    positions = np.stack([X.flatten(), Y.flatten(), Z.flatten()], axis=1).astype(np.float32)
    normals = np.stack([Nx.flatten(), Ny.flatten(), Nz.flatten()], axis=1).astype(np.float32)

    u = ((X - x_min) / (x_max - x_min)).flatten().astype(np.float32)
    v = ((Y - y_min) / (y_max - y_min)).flatten().astype(np.float32)
    uvs = np.stack([u, v], axis=1).astype(np.float32)

    # Triangle indices
    indices = []
    for j in range(ny_grid - 1):
        row0 = j * nx_grid
        row1 = (j + 1) * nx_grid
        for i in range(nx_grid - 1):
            p00 = row0 + i
            p10 = row0 + i + 1
            p01 = row1 + i
            p11 = row1 + i + 1

            indices.append(p00)
            indices.append(p10)
            indices.append(p11)

            indices.append(p00)
            indices.append(p11)
            indices.append(p01)

    indices = np.array(indices, dtype=np.uint32)

    print(f"Mesh constructed in {time.time()-t0:.2f}s: {len(positions)} vertices, {len(indices)//3} triangles.")

    # 6. Export Binary GLB
    pos_data = positions.tobytes()
    norm_data = normals.tobytes()
    uv_data = uvs.tobytes()
    idx_data = indices.tobytes()

    bin_data = pos_data + norm_data + uv_data + idx_data
    pad_bin = (4 - (len(bin_data) % 4)) % 4
    bin_data += b'\x00' * pad_bin

    pos_len = len(pos_data)
    norm_len = len(norm_data)
    uv_len = len(uv_data)
    idx_len = len(idx_data)

    buffer_views = [
        {'buffer': 0, 'byteOffset': 0, 'byteLength': pos_len, 'target': 34962},
        {'buffer': 0, 'byteOffset': pos_len, 'byteLength': norm_len, 'target': 34962},
        {'buffer': 0, 'byteOffset': pos_len + norm_len, 'byteLength': uv_len, 'target': 34962},
        {'buffer': 0, 'byteOffset': pos_len + norm_len + uv_len, 'byteLength': idx_len, 'target': 34963}
    ]

    p_min = positions.min(axis=0).tolist()
    p_max = positions.max(axis=0).tolist()
    idx_min = int(indices.min())
    idx_max = int(indices.max())

    accessors = [
        {'bufferView': 0, 'byteOffset': 0, 'componentType': 5126, 'count': len(positions), 'type': 'VEC3', 'min': p_min, 'max': p_max},
        {'bufferView': 1, 'byteOffset': 0, 'componentType': 5126, 'count': len(normals), 'type': 'VEC3'},
        {'bufferView': 2, 'byteOffset': 0, 'componentType': 5126, 'count': len(uvs), 'type': 'VEC2'},
        {'bufferView': 3, 'byteOffset': 0, 'componentType': 5125, 'count': len(indices), 'type': 'SCALAR', 'min': [idx_min], 'max': [idx_max]}
    ]

    gltf_dict = {
        'asset': {'version': '2.0', 'generator': 'OsteoXAI Master Living Bone Cavern'},
        'scenes': [{'nodes': [0]}],
        'scene': 0,
        'nodes': [{'mesh': 0, 'name': 'LivingTrabecularBoneLandscape'}],
        'meshes': [{
            'primitives': [{
                'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2},
                'indices': 3,
                'mode': 4
            }]
        }],
        'buffers': [{'byteLength': len(bin_data)}],
        'bufferViews': buffer_views,
        'accessors': accessors
    }

    json_str = json.dumps(gltf_dict, separators=(',', ':'))
    json_bytes = json_str.encode('utf-8')
    pad_json = (4 - (len(json_bytes) % 4)) % 4
    json_bytes += b' ' * pad_json

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
    header = struct.pack('<4sII', b'glTF', 2, total_len)
    json_chunk_hdr = struct.pack('<II', len(json_bytes), 0x4E4F534A)
    bin_chunk_hdr = struct.pack('<II', len(bin_data), 0x004E4942)

    glb_bytes = header + json_chunk_hdr + json_bytes + bin_chunk_hdr + bin_data

    glb_targets = [
        os.path.join('frontend', 'assets', 'models', 'hero_bone_cavern.glb'),
        os.path.join('frontend', 'investigational_5class', 'assets', 'models', 'hero_bone_cavern.glb')
    ]
    for t in glb_targets:
        os.makedirs(os.path.dirname(os.path.abspath(t)), exist_ok=True)
        with open(t, 'wb') as f:
            f.write(glb_bytes)
        print(f"Saved GLB to {t} ({len(glb_bytes):,} bytes)")

    # 7. Generate Sobel Normal Map from clean trabecular bone texture
    gray = (0.299 * R + 0.587 * G + 0.114 * B)
    sobel_x = ndimage.sobel(gray, axis=1) * 0.08
    sobel_y = ndimage.sobel(gray, axis=0) * 0.08
    sobel_z = np.ones_like(gray) * 2.0
    norm_len = np.sqrt(sobel_x**2 + sobel_y**2 + sobel_z**2)
    
    nx_tex = (-sobel_x / norm_len * 0.5 + 0.5) * 255.0
    ny_tex = (-sobel_y / norm_len * 0.5 + 0.5) * 255.0
    nz_tex = (sobel_z / norm_len * 0.5 + 0.5) * 255.0

    normal_arr = np.stack([nx_tex, ny_tex, nz_tex], axis=-1).astype(np.uint8)
    normal_img = Image.fromarray(normal_arr)

    normal_targets = [
        os.path.join('frontend', 'assets', 'images', 'bone_cavern_normal.png'),
        os.path.join('frontend', 'investigational_5class', 'assets', 'images', 'bone_cavern_normal.png')
    ]
    for nt in normal_targets:
        os.makedirs(os.path.dirname(os.path.abspath(nt)), exist_ok=True)
        normal_img.save(nt)
    print(f"Normal map saved to {normal_targets[0]}")
    print(f"Complete authentic bone cavern pipeline executed in {time.time()-t0:.2f}s!")

if __name__ == '__main__':
    generate_authentic_3d_bone_cavern()
