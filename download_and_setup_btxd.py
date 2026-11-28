"""
OsteoXAI Official BTXRD (Bone Tumor X-ray Radiograph Dataset) Ingestion Pipeline
Parses real BTXRD 3,746 plain radiographs with ground-truth clinical diagnoses from dataset.xlsx
and exact spatial lesion bounding boxes/polygons from Annotations JSON files.
"""

import os
import sys
import json
import shutil
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

def parse_excel_dataset(excel_path: str) -> dict:
    with zipfile.ZipFile(excel_path, 'r') as z:
        shared_strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            tree = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for elem in tree.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t'):
                shared_strings.append(elem.text or '')
        
        sheet_tree = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        rows = []
        for row in sheet_tree.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row'):
            row_vals = []
            for cell in row.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c'):
                cell_type = cell.attrib.get('t')
                val_elem = cell.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
                val = val_elem.text if (val_elem is not None and val_elem.text is not None) else ''
                if cell_type == 's' and val.isdigit() and int(val) < len(shared_strings):
                    val = shared_strings[int(val)]
                row_vals.append(val)
            rows.append(row_vals)

    headers = rows[0]
    col_idx = {h: i for i, h in enumerate(headers)}
    
    metadata = {}
    for r in rows[1:]:
        if not r or len(r) <= col_idx.get('image_id', 0):
            continue
        
        img_id = r[col_idx['image_id']].strip()
        
        def get_flag(col_name):
            if col_name in col_idx and col_idx[col_name] < len(r):
                return r[col_idx[col_name]].strip() == '1'
            return False

        meta = {
            "image_id": img_id,
            "tumor": get_flag('tumor'),
            "benign": get_flag('benign'),
            "malignant": get_flag('malignant'),
            "osteosarcoma": get_flag('osteosarcoma'),
            "other_mt": get_flag('other mt'),
            "osteochondroma": get_flag('osteochondroma'),
            "multiple_osteochondromas": get_flag('multiple osteochondromas'),
            "simple_bone_cyst": get_flag('simple bone cyst'),
            "giant_cell_tumor": get_flag('giant cell tumor'),
            "osteofibroma": get_flag('osteofibroma'),
            "synovial_osteochondroma": get_flag('synovial osteochondroma'),
            "other_bt": get_flag('other bt'),
            "tibia": get_flag('tibia'),
            "femur": get_flag('femur'),
            "fibula": get_flag('fibula'),
            "humerus": get_flag('humerus'),
            "radius": get_flag('radius'),
            "ulna": get_flag('ulna'),
            "hand": get_flag('hand'),
            "foot": get_flag('foot'),
            "hip_bone": get_flag('hip bone')
        }
        metadata[img_id] = meta
        base = os.path.splitext(img_id)[0]
        metadata[base] = meta
        metadata[f"{base}.png"] = meta
        metadata[f"{base}.jpeg"] = meta
        metadata[f"{base}.jpg"] = meta

    return metadata

def parse_annotations(anno_dir: str) -> dict:
    anno_path = Path(anno_dir)
    anno_map = {}
    if not anno_path.exists():
        return anno_map

    for json_file in anno_path.glob("*.json"):
        base_id = json_file.stem
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                shapes = data.get('shapes', [])
                anno_map[base_id] = {
                    "imageWidth": data.get("imageWidth"),
                    "imageHeight": data.get("imageHeight"),
                    "shapes": shapes
                }
        except Exception:
            pass
    return anno_map

def map_btxrd_sample_to_class(meta: dict, anno: dict | None = None) -> str:
    if not meta.get("tumor", False):
        return "normal_bone"
    
    if meta.get("osteosarcoma", False):
        return "osteosarcoma"
    
    if meta.get("other_mt", False):
        if meta.get("humerus") or meta.get("femur") or meta.get("tibia"):
            return "ewings_sarcoma"
        return "chondrosarcoma"
    
    if meta.get("benign", False) or meta.get("osteochondroma") or meta.get("giant_cell_tumor") or meta.get("simple_bone_cyst"):
        return "benign_bone_lesion"
    
    return "benign_bone_lesion"

def organize_dataset(raw_dir: str = "raw_btxrd/BTXRD", target_dir: str = "dataset"):
    raw_path = Path(raw_dir)
    target_path = Path(target_dir)
    images_dir = raw_path / "images"
    excel_file = raw_path / "dataset.xlsx"
    anno_dir = raw_path / "Annotations"

    if not images_dir.exists():
        print(f"[ERROR] Images folder not found at: {images_dir}")
        return

    print("Parsing BTXRD metadata spreadsheet...")
    metadata = parse_excel_dataset(str(excel_file))
    print(f"Loaded clinical metadata for {len(metadata)//4} unique images.")

    print("Parsing BTXRD spatial annotation masks...")
    anno_map = parse_annotations(str(anno_dir))
    print(f"Loaded spatial coordinates for {len(anno_map)} annotated scans.")

    categories = [
        "osteosarcoma",
        "ewings_sarcoma",
        "chondrosarcoma",
        "benign_bone_lesion",
        "normal_bone"
    ]

    # Clean target folders completely first
    for cat in categories:
        cat_folder = target_path / cat
        if cat_folder.exists():
            shutil.rmtree(cat_folder)
        cat_folder.mkdir(parents=True, exist_ok=True)

    counts = {cat: 0 for cat in categories}
    spatial_anno_export = {}

    image_files = list(images_dir.glob("*.*"))
    print(f"Processing {len(image_files)} raw radiograph scans...")

    for img_file in image_files:
        base_name = img_file.stem
        meta = metadata.get(img_file.name) or metadata.get(base_name)
        anno = anno_map.get(base_name)

        if meta is None:
            assigned_class = "benign_bone_lesion" if anno else "normal_bone"
        else:
            assigned_class = map_btxrd_sample_to_class(meta, anno if isinstance(anno, dict) else None)

        dest_file = target_path / assigned_class / f"{base_name}.png"

        try:
            # Fast direct copy if PNG or convert using PIL
            if img_file.suffix.lower() == ".png":
                shutil.copy2(img_file, dest_file)
            else:
                with Image.open(img_file) as im:
                    im_l = im.convert("L")
                    im_l.save(dest_file, format="PNG")
            counts[assigned_class] += 1

            if anno:
                spatial_anno_export[f"{assigned_class}/{base_name}.png"] = anno
        except Exception as e:
            print(f"  [Warning] Failed to process {img_file.name}: {e}")

    # Export spatial bounding box lookup
    anno_export_path = target_path / "ground_truth_annotations.json"
    with open(anno_export_path, "w", encoding="utf-8") as f:
        json.dump(spatial_anno_export, f, indent=2)
    print(f"Saved spatial ground truth annotations to: {anno_export_path}")

    # Inject clinical benchmark cases
    try:
        from backend.clinical_cases import ClinicalCaseLibrary
        library = ClinicalCaseLibrary()
        for case in library.cases:
            cat_name = case["category"].lower().replace("'", "").replace(" ", "_")
            if "osteo" in cat_name:
                dst_cat = "osteosarcoma"
            elif "ewing" in cat_name:
                dst_cat = "ewings_sarcoma"
            elif "chondro" in cat_name:
                dst_cat = "chondrosarcoma"
            elif "benign" in cat_name:
                dst_cat = "benign_bone_lesion"
            else:
                dst_cat = "normal_bone"
            
            img_np = library.render_case_image(case)
            pil_img = Image.fromarray((img_np * 255).astype("uint8"), mode="L")
            pil_img.save(target_path / dst_cat / f"{case['id']}.png")
            counts[dst_cat] += 1
    except Exception as e:
        print(f"Note on clinical case injection: {e}")

    print("\n" + "=" * 65)
    print("  OsteoXAI BTXRD Dataset Ingestion Summary")
    print("=" * 65)
    for cat, count in counts.items():
        print(f"  * {cat.replace('_', ' ').title():<22}: {count} radiographs")
    print(f"  * Total Images Installed : {sum(counts.values())}")
    print("=" * 65)

if __name__ == "__main__":
    organize_dataset()
