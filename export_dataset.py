import os
import numpy as np
from PIL import Image
from backend.clinical_cases import ClinicalCaseLibrary
from test_internal_detector import create_tibia_fibula_with_soap_bubble_lesion
from test_focused_lesion import create_synthetic_tibial_lytic_lesion

def export_all_datasets():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(base_dir, "dataset")
    
    categories = [
        "osteosarcoma",
        "ewings_sarcoma",
        "chondrosarcoma",
        "benign_bone_lesion",
        "normal_bone"
    ]
    
    for cat in categories:
        os.makedirs(os.path.join(dataset_dir, cat), exist_ok=True)
        
    lib = ClinicalCaseLibrary()
    
    # 1. Export standard clinical preset cases
    for i, case in enumerate(lib.cases):
        img_np = lib.render_case_image(case)
        pil_img = Image.fromarray((img_np * 255).astype(np.uint8))
        
        cat_folder = case["category"].lower().replace(" ", "_").replace("'", "")
        if "benign" in cat_folder:
            cat_folder = "benign_bone_lesion"
        elif "normal" in cat_folder:
            cat_folder = "normal_bone"
            
        target_path = os.path.join(dataset_dir, cat_folder, f"{case['id']}.png")
        pil_img.save(target_path)
        print(f"Saved: {target_path}")
        
    # 2. Export tibial multiloculated soap-bubble lytic lesion (benign/GCT)
    img_sb, _ = create_tibia_fibula_with_soap_bubble_lesion()
    Image.fromarray((img_sb * 255).astype(np.uint8)).save(
        os.path.join(dataset_dir, "benign_bone_lesion", "CASE-TIBIA-SOAPBUBBLE-01.png")
    )
    
    # 3. Export proximal tibial lytic defect
    img_lyt, _ = create_synthetic_tibial_lytic_lesion()
    Image.fromarray((img_lyt * 255).astype(np.uint8)).save(
        os.path.join(dataset_dir, "benign_bone_lesion", "CASE-TIBIA-LYTIC-02.png")
    )
    
    print("\nDataset successfully organized at:", dataset_dir)

if __name__ == '__main__':
    export_all_datasets()
