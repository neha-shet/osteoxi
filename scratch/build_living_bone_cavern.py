import os
import json
import struct
import time
import numpy as np

def build_living_bone_cavern_glb(output_paths):
    t0 = time.time()
    print("Generating Authentic Macro Cancellous Bone Cavern Landscape...")

    nx, ny = 340, 260
    x_min, x_max = 0.35, 3.45
    y_min, y_max = -1.80, 1.80

    x = np.linspace(x_min, x_max, nx, dtype=np.float32)
    y = np.linspace(y_min, y_max, ny, dtype=np.float32)
    X, Y = np.meshgrid(x, y, indexing='xy')

    # 1. Base organic landscape curvature (cylindrical dome recedes away from viewer at edges)
    # Mid-ridges reach forward toward camera (Z ~ +0.32)
    Z = 0.30 - 0.055 * (X - 1.55)**2 - 0.048 * Y**2
    Z += 0.080 * np.cos(0.85 * Y) + 0.065 * np.sin(0.72 * (X - 1.25))

    # 2. Smooth natural edge falloff - bone curls gracefully backward into darkness
    # Left edge organic contour (leaves left 35% open for typography)
    x_edge = 0.68 + 0.18 * Y - 0.08 * Y**2 + 0.05 * np.sin(2.2 * Y)
    left_dist = np.clip((x_edge + 0.42 - X) / 0.42, 0.0, 1.0)
    Z -= 1.45 * np.power(left_dist, 1.6)

    # Top boundary falloff
    top_dist = np.clip((Y - 1.25) / 0.55, 0.0, 1.0)
    Z -= 1.35 * np.power(top_dist, 1.7)

    # Bottom boundary falloff
    bot_dist = np.clip((-1.25 - Y) / 0.55, 0.0, 1.0)
    Z -= 1.35 * np.power(bot_dist, 1.7)

    # Right boundary falloff
    right_dist = np.clip((X - 2.85) / 0.60, 0.0, 1.0)
    Z -= 1.35 * np.power(right_dist, 1.7)

    # 3. Authentic Organic Cavern Hollows matching reference photo
    caverns = [
        # Dominant Central Geode Cavern (Phase 02 Upload Portal Aperture)
        {"cx": 1.25, "cy": 0.08, "rx": 0.68, "ry": 0.54, "depth": 1.25, "rim": 0.22, "rim_w": 0.48},
        # Upper Canyon Arch
        {"cx": 0.85, "cy": 0.88, "rx": 0.42, "ry": 0.35, "depth": 0.98, "rim": 0.17, "rim_w": 0.36},
        # Top-Right Cavern
        {"cx": 1.85, "cy": 0.95, "rx": 0.46, "ry": 0.38, "depth": 0.98, "rim": 0.17, "rim_w": 0.36},
        # Mid-Right Cavern
        {"cx": 2.35, "cy": 0.15, "rx": 0.50, "ry": 0.40, "depth": 0.98, "rim": 0.16, "rim_w": 0.38},
        # Lower-Mid Cavern
        {"cx": 1.28, "cy": -0.85, "rx": 0.45, "ry": 0.36, "depth": 0.98, "rim": 0.17, "rim_w": 0.36},
        # Lower-Left Hollow
        {"cx": 0.78, "cy": -0.50, "rx": 0.38, "ry": 0.30, "depth": 0.88, "rim": 0.15, "rim_w": 0.32},
        # Lower-Right Canyon
        {"cx": 2.20, "cy": -0.75, "rx": 0.46, "ry": 0.36, "depth": 0.92, "rim": 0.16, "rim_w": 0.36}
    ]

    for cav in caverns:
        dx = (X - cav["cx"]) / cav["rx"]
        dy = (Y - cav["cy"]) / cav["ry"]
        d = np.sqrt(dx*dx + dy*dy)

        # Smooth crater void (concave interior)
        in_mask = d < 1.0
        hollow = np.where(in_mask, np.power(np.maximum(0.0, 1.0 - d*d), 1.35) * cav["depth"], 0.0)
        Z -= hollow

        # Elevated organic ridge rim around cavity mouth catching grazing light
        rim_mask = (d >= 1.0) & (d < (1.0 + cav["rim_w"]))
        t_rim = (d - 1.0) / cav["rim_w"]
        rim_elev = np.where(rim_mask, np.sin(t_rim * np.pi) * cav["rim"], 0.0)
        Z += rim_elev

    # 4. Multi-octave Trabecular Cancellous Porosity & Spongy Bone Struts
    # Octave 1: Macro bone bridge curvature between caverns
    struts = 0.065 * np.sin(2.3 * X + 1.2 * Y) * np.cos(1.7 * Y - 0.8 * X)
    Z += struts

    # Octave 2: Organic mineral fissures and natural osteological ridges
    fissures = 0.038 * np.cos(4.4 * X - 3.2 * Y) + 0.028 * np.sin(5.8 * X + 4.1 * Y)
    Z += fissures

    # Octave 3: High-frequency trabecular micro-porosity (sponge-like cancellous bone)
    # Porosity is most vibrant on the bone ridges and transitions
    pore_weight = np.clip((Z + 0.5) / 0.8, 0.15, 1.0)
    micro_pores = 0.016 * (
        np.sin(14.0 * X) * np.cos(14.0 * Y) +
        np.sin(14.0 * Y) * np.cos(14.0 * X)
    ) * pore_weight
    Z += micro_pores

    # 5. Compute mathematically exact, smooth analytical surface normals
    dx_step = (x_max - x_min) / (nx - 1)
    dy_step = (y_max - y_min) / (ny - 1)

    dZ_dx = np.gradient(Z, dx_step, axis=1)
    dZ_dy = np.gradient(Z, dy_step, axis=0)

    # Tangent vectors: Tx = (1, 0, dZ/dx), Ty = (0, 1, dZ/dy)
    # Normal = Tx x Ty = (-dZ/dx, -dZ/dy, 1)
    Nx = -dZ_dx
    Ny = -dZ_dy
    Nz = np.ones_like(Z)

    N_len = np.sqrt(Nx*Nx + Ny*Ny + Nz*Nz)
    Nx /= N_len
    Ny /= N_len
    Nz /= N_len

    # Flatten arrays
    positions = np.stack([X.flatten(), Y.flatten(), Z.flatten()], axis=1).astype(np.float32)
    normals = np.stack([Nx.flatten(), Ny.flatten(), Nz.flatten()], axis=1).astype(np.float32)

    # UV coordinates: seamless normalized texture mapping
    u = ((X - x_min) / (x_max - x_min)).flatten().astype(np.float32)
    v = ((Y - y_min) / (y_max - y_min)).flatten().astype(np.float32)
    uvs = np.stack([u, v], axis=1).astype(np.float32)

    # 6. Triangle indices (Counter-Clockwise winding)
    # Grid of (ny - 1) x (nx - 1) quads, each split into 2 triangles
    indices = []
    for j in range(ny - 1):
        row0 = j * nx
        row1 = (j + 1) * nx
        for i in range(nx - 1):
            p00 = row0 + i
            p10 = row0 + i + 1
            p01 = row1 + i
            p11 = row1 + i + 1

            # Triangle 1: p00 -> p10 -> p11
            indices.append(p00)
            indices.append(p10)
            indices.append(p11)

            # Triangle 2: p00 -> p11 -> p01
            indices.append(p00)
            indices.append(p11)
            indices.append(p01)

    indices = np.array(indices, dtype=np.uint32)

    print(f"Mesh constructed in {time.time()-t0:.2f}s: {len(positions)} vertices, {len(indices)//3} triangles.")

    # 7. Write Binary GLB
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
        'asset': {'version': '2.0', 'generator': 'OsteoXAI Living Cancellous Bone Cavern'},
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

    for p in output_paths:
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(glb_bytes)
        print(f"Saved GLB to: {p} ({len(glb_bytes):,} bytes)")

if __name__ == '__main__':
    targets = [
        os.path.join('frontend', 'assets', 'models', 'hero_bone_cavern.glb'),
        os.path.join('frontend', 'investigational_5class', 'assets', 'models', 'hero_bone_cavern.glb')
    ]
    build_living_bone_cavern_glb(targets)
