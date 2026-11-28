import os
import urllib.request

out_dir = "data/external/normal_expansion"
os.makedirs(out_dir, exist_ok=True)

# Curated list of CC-0 / CC-BY plain medical radiographs of normal skeletal anatomy from Mikael Häggström and medical repositories
downloads = [
    ("normal_wrist_dorsoplantar_ap.jpg", "https://upload.wikimedia.org/wikipedia/commons/b/b2/X-ray_of_normal_wrist_by_dorsoplantar_projection.jpg"),
    ("normal_wrist_lateral.jpg", "https://upload.wikimedia.org/wikipedia/commons/6/6d/X-ray_of_normal_wrist_by_lateral_projection.jpg"),
    ("normal_wrist_dorsoplantar_crop.jpg", "https://upload.wikimedia.org/wikipedia/commons/5/58/X-ray_of_normal_wrist_by_dorsoplantar_projection_%28crop%29.jpg"),
    ("normal_wrist_lateral_crop.jpg", "https://upload.wikimedia.org/wikipedia/commons/f/fe/X-ray_of_normal_wrist_by_lateral_projection_%28crop%29.jpg"),
    ("normal_wrist_tilted_joint.jpg", "https://upload.wikimedia.org/wikipedia/commons/9/95/X-ray_of_normal_wrist_and_wrist_with_dorsally_tilted_wrist_joint.jpg"),
    ("normal_wrist_pediatric_lateral.jpg", "https://upload.wikimedia.org/wikipedia/commons/5/5b/X-ray_of_the_wrist_of_a_2_year_old_male_-_lateral.jpg"),
    ("normal_wrist_pediatric_oblique.jpg", "https://upload.wikimedia.org/wikipedia/commons/b/bc/X-ray_of_the_wrist_of_a_2_year_old_male_-_oblique.jpg"),
    ("normal_wrist_pediatric_pa.jpg", "https://upload.wikimedia.org/wikipedia/commons/4/4f/X-ray_of_the_wrist_of_a_2_year_old_male_-_posteroanterior.jpg"),
    ("normal_hand_dorsoplantar.jpg", "https://upload.wikimedia.org/wikipedia/commons/e/e2/X-ray_of_normal_hand_by_dorsoplantar_projection.jpg"),
    ("normal_hand_dorsoplantar_alt.jpg", "https://upload.wikimedia.org/wikipedia/commons/4/4c/X-ray_of_normal_hand_by_dorsoplantar_projection_1.jpg"),
    ("normal_hand_lateral.jpg", "https://upload.wikimedia.org/wikipedia/commons/4/43/X-ray_of_normal_hand_by_lateral_projection.jpg"),
    ("normal_hand_oblique.jpg", "https://upload.wikimedia.org/wikipedia/commons/8/8e/X-ray_of_normal_hand_by_oblique_projection.jpg"),
    ("normal_elbow_ap.jpg", "https://upload.wikimedia.org/wikipedia/commons/3/36/X-ray_of_normal_elbow_by_anteroposterior_projection.jpg"),
    ("normal_elbow_lateral.jpg", "https://upload.wikimedia.org/wikipedia/commons/f/f5/X-ray_of_normal_elbow_by_lateral_projection.jpg"),
    ("normal_elbow_ext_oblique.jpg", "https://upload.wikimedia.org/wikipedia/commons/b/be/X-ray_of_normal_elbow_by_30_degrees_external_oblique_projection.jpg"),
    ("normal_elbow_int_oblique.jpg", "https://upload.wikimedia.org/wikipedia/commons/9/95/X-ray_of_normal_elbow_by_30_degrees_internal_oblique_projection.jpg"),
    ("normal_ankle_frontal.jpg", "https://upload.wikimedia.org/wikipedia/commons/c/c7/X-ray_of_normal_ankle_-_frontal.jpg"),
    ("normal_ankle_lateral.jpg", "https://upload.wikimedia.org/wikipedia/commons/0/02/X-ray_of_normal_ankle_-_lateral.jpg"),
    ("normal_foot_dorsoplantar.jpg", "https://upload.wikimedia.org/wikipedia/commons/6/6f/X-ray_of_normal_right_foot_by_dorsoplantar_projection.jpg"),
    ("normal_foot_lateral.jpg", "https://upload.wikimedia.org/wikipedia/commons/c/cf/X-ray_of_normal_right_foot_by_lateral_projection.jpg"),
    ("normal_hip_ap.jpg", "https://upload.wikimedia.org/wikipedia/commons/0/08/X-ray_of_normal_hip.jpg"),
    ("normal_patella_skyline.jpg", "https://upload.wikimedia.org/wikipedia/commons/4/4f/X-ray_of_a_normal_patella.jpg")
]

headers = {"User-Agent": "OsteoXAI-Research/1.0 (medical-ai@research.edu)"}
success = 0
for fname, url in downloads:
    dst = os.path.join(out_dir, fname)
    if not os.path.exists(dst):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as res:
                with open(dst, "wb") as f:
                    f.write(res.read())
            print(f"Downloaded: {fname}")
            success += 1
        except Exception as e:
            print(f"Failed {fname}: {e}")
    else:
        print(f"Already exists: {fname}")
        success += 1

print(f"Successfully collected {success}/{len(downloads)} reference normal radiographs in {out_dir}!")
