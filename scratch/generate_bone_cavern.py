import os
import time
import struct
import json
import numpy as np
from skimage.measure import marching_cubes

def compute_smooth_normals(verts, faces):
    v0 = verts[faces[:, 0]]
    v1 = verts[faces[:, 1]]
    v2 = verts[faces[:, 2]]
    face_normals = np.cross(v1 - v0, v2 - v0)
    normals = np.zeros_like(verts, dtype=np.float32)
    for i in range(3):
        np.add.at(normals, faces[:, i], face_normals)
    lens = np.linalg.norm(normals, axis=1, keepdims=True)
    lens[lens == 0] = 1.0
    return (normals / lens).astype(np.float32)

def generate_cinematic_bone_cavern(output_path):
    print("Generating cinematic trabecular bone cavern landscape...")
    t0 = time.time()

    # Expansive 3D grid ensuring bone landscape extends past screen edges naturally
    nx, ny, nz = 220, 200, 130
    x_min, x_max = -0.5, 4.2
    y_min, y_max = -2.4, 2.4
    z_min, z_max = -1.4, 1.1

    x = np.linspace(x_min, x_max, nx, dtype=np.float32)
    y = np.linspace(y_min, y_max, ny, dtype=np.float32)
    z = np.linspace(z_min, z_max, nz, dtype=np.float32)

    X, Y, Z = np.meshgrid(x, y, z, indexing='ij')

    # 1. Macro Sweeping Cancellous Bone Landscape
    # Organic undulating valley framing the scene from top-left curving down through center-right
    crest_z = 0.22 + 0.16 * np.cos(0.85 * Y) + 0.14 * np.sin(0.70 * (X - 1.2)) - 0.04 * (X - 1.5)**2 - 0.03 * Y**2
    crest_z += 0.07 * np.sin(1.3 * X + 0.7 * Y) + 0.04 * np.cos(1.7 * X - 1.1 * Y)

    thickness = 1.15 + 0.22 * np.cos(0.80 * Y)
    z_center = crest_z - thickness * 0.48
    dist_z = np.abs(Z - z_center) / (thickness * 0.5)

    density = 1.0 - dist_z

    # Left negative space boundary:
    # Sweeping organic S-curve keeping the left ~40% completely open for typography
    x_edge = 0.65 + 0.22 * Y - 0.10 * Y**2 + 0.08 * np.sin(2.2 * Y)
    left_drop = np.clip((x_edge - X) / 0.50, 0.0, 2.5)
    density -= np.power(left_drop, 1.6) * 3.2

    # Smooth organic taper off rear and front to keep mesh closed cleanly
    back_drop = np.clip((-0.95 - Z) / 0.35, 0.0, 2.5)
    density -= np.power(back_drop, 1.8) * 3.5

    front_drop = np.clip((Z - 0.75) / 0.30, 0.0, 2.5)
    density -= np.power(front_drop, 1.8) * 3.5

    # 2. Major Natural Geode Chasms & Organic Caverns (No artificial drilled spheres!)
    caverns = [
        # Dominant Central Geode Cavern (Focal point of Reticle & Phase 02 Upload Portal)
        {"cx": 1.25, "cy": 0.08, "cz": 0.00, "rx": 0.72, "ry": 0.60, "rz": 0.85, "rim": 0.24, "depth": 1.75},
        # Upper Canyon Arch
        {"cx": 0.85, "cy": 0.88, "cz": 0.02, "rx": 0.48, "ry": 0.40, "rz": 0.70, "rim": 0.18, "depth": 1.55},
        # Top-Right Cavern Ravine
        {"cx": 1.85, "cy": 0.95, "cz": -0.04, "rx": 0.55, "ry": 0.44, "rz": 0.70, "rim": 0.18, "depth": 1.55},
        # Mid-Right Cavern Ravine
        {"cx": 2.35, "cy": 0.15, "cz": -0.08, "rx": 0.58, "ry": 0.46, "rz": 0.70, "rim": 0.16, "depth": 1.55},
        # Lower-Mid Cavern
        {"cx": 1.28, "cy": -0.85, "cz": -0.02, "rx": 0.50, "ry": 0.42, "rz": 0.70, "rim": 0.18, "depth": 1.55},
        # Lower-Left Hollow
        {"cx": 0.78, "cy": -0.50, "cz": 0.02, "rx": 0.44, "ry": 0.36, "rz": 0.65, "rim": 0.16, "depth": 1.45},
        # Lower-Right Canyon
        {"cx": 2.20, "cy": -0.75, "cz": -0.08, "rx": 0.55, "ry": 0.44, "rz": 0.70, "rim": 0.16, "depth": 1.50}
    ]

    for cav in caverns:
        dx = (X - cav["cx"]) / cav["rx"]
        dy = (Y - cav["cy"]) / cav["ry"]
        dz = (Z - cav["cz"]) / cav["rz"]
        dsq = dx*dx + dy*dy + dz*dz

        # Smooth, deep organic cavern void
        inside_mask = dsq < 1.0
        hollow = np.where(inside_mask, np.power(np.maximum(0.0, 1.0 - dsq), 1.5) * cav["depth"], 0.0)
        density -= hollow

        # Elevated organic rim around cavern mouth catching rim light
        rim_mask = (dsq >= 1.0) & (dsq < 2.25)
        rim_elev = np.where(rim_mask, np.sin((dsq - 1.0) / 1.25 * np.pi) * cav["rim"], 0.0)
        density += rim_elev

    # 3. Organic Mineral Fissures & Natural Eroded Bone Crevices (Smooth continuous geology)
    fissures = (
        0.085 * np.sin(1.8 * X + 1.2 * Y) * np.cos(1.5 * Y - 1.1 * Z) +
        0.055 * np.cos(2.8 * X - 2.0 * Y + 1.4 * Z) +
        0.035 * np.sin(3.8 * X + 2.6 * Z)
    )
    density += fissures

    # 4. Authentic Medical Cancellous Trabecular Porosity (TPMS Gyroid Lattice)
    # Generates thousands of fine 3D spongy pores and struts across the entire bone surface
    freq = 14.0
    gyroid = 0.035 * (
        np.sin(freq * X) * np.cos(freq * Y) +
        np.sin(freq * Y) * np.cos(freq * Z) +
        np.sin(freq * Z) * np.cos(freq * X)
    )
    density += gyroid * np.clip(1.2 - dist_z, 0.2, 1.0)

    print(f"Density grid calculated in {time.time()-t0:.2f}s. Running marching cubes...")
    t_mc = time.time()
    verts, faces, normals_mc, values = marching_cubes(density, level=0.0)
    print(f"Marching cubes done in {time.time()-t_mc:.2f}s! Vertices: {len(verts)}, Faces: {len(faces)}")

    # Convert voxel indices to world coordinates
    verts[:, 0] = x_min + verts[:, 0] * (x_max - x_min) / (nx - 1)
    verts[:, 1] = y_min + verts[:, 1] * (y_max - y_min) / (ny - 1)
    verts[:, 2] = z_min + verts[:, 2] * (z_max - z_min) / (nz - 1)

    # Invert CW faces to CCW so triangles face outward
    faces = faces[:, [0, 2, 1]]

    # Compute area-weighted smooth outward vertex normals
    print("Computing smooth outward normals...")
    normals = compute_smooth_normals(verts, faces)

    # Planar cylindrical UV mapping for seamless texturing
    uvs = np.zeros((len(verts), 2), dtype=np.float32)
    uvs[:, 0] = (verts[:, 0] - x_min) / (x_max - x_min)
    uvs[:, 1] = (verts[:, 1] - y_min) / (y_max - y_min)

    indices = faces.flatten().astype(np.uint32)

    # Write binary GLB
    write_glb_file(output_path, verts.astype(np.float32), normals, uvs, indices)
    print(f"Total time: {time.time()-t0:.2f}s. Successfully saved to {output_path}")

def write_glb_file(filename, positions, normals, uvs, indices):
    pos_data = positions.astype(np.float32).tobytes()
    norm_data = normals.astype(np.float32).tobytes()
    uv_data = uvs.astype(np.float32).tobytes()
    idx_data = indices.astype(np.uint32).tobytes()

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
        'asset': {'version': '2.0', 'generator': 'OsteoXAI Trabecular Gyroid Bone Cavern'},
        'scenes': [{'nodes': [0]}],
        'scene': 0,
        'nodes': [{'mesh': 0, 'name': 'LivingTrabecularBoneCavern'}],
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

    os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
    with open(filename, 'wb') as f:
        f.write(header)
        f.write(json_chunk_hdr)
        f.write(json_bytes)
        f.write(bin_chunk_hdr)
        f.write(bin_data)

if __name__ == '__main__':
    out = os.path.join('frontend', 'investigational_5class', 'assets', 'models', 'hero_bone_cavern.glb')
    generate_cinematic_bone_cavern(out)
