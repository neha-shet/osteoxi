import os
import sys
import io
import re
import json
import urllib.request
import zipfile
import hashlib
from PIL import Image
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
reg_path = os.path.join(project_root, "outputs", "rare_class_expansion", "CANDIDATE_DATASET_REGISTER.csv")
verified_ew_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "verified", "ewings_sarcoma")
verified_cs_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "verified", "chondrosarcoma")
quar_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "quarantined")
rej_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "rejected")
raw_dir = os.path.join(project_root, "outputs", "rare_class_expansion", "raw_candidates")

for d in [verified_ew_dir, verified_cs_dir, quar_dir, rej_dir]:
    os.makedirs(d, exist_ok=True)

df_reg = pd.read_csv(reg_path)

def compute_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

print("--- Step 1: Resolving Quarantined Items ---")

# 1. Admit verified from quarantine
admissions_quarantine = [
    {
        "cid": "CAND_0120",
        "pmcid": "PMC12593570",
        "class": "Ewing's Sarcoma",
        "src": os.path.join(quar_dir, "QUARANTINED_EW_PMC12593570_pelvis_arrow_annotated.png"),
        "dest_name": "VERIFIED_EW_PMC12593570_pelvis_AP.png",
        "dest_dir": verified_ew_dir,
        "patient_id": "PMC12593570-PAT01",
        "notes": "Pelvic Ewing sarcoma in 14-year-old female. AP radiograph. Admitted with clinical annotation intact per protocol."
    },
    {
        "cid": "CAND_0101",
        "pmcid": "PMC13381017",
        "class": "Ewing's Sarcoma",
        "src": os.path.join(raw_dir, "PMC_OPEN_ACCESS", "PMC13381017_fsurg-13-1864578-g001.jpg"),
        "dest_name": "VERIFIED_EW_PMC13381017_calcaneus_AP_LAT.png",
        "dest_dir": verified_ew_dir,
        "patient_id": "PMC13381017-PAT01",
        "notes": "Calcaneal Ewing sarcoma in 24-year-old male. AP/Lateral radiograph. Admitted intact per protocol."
    },
    {
        "cid": "CAND_0123",
        "pmcid": "PMC13369217",
        "class": "Ewing's Sarcoma",
        "src": os.path.join(quar_dir, "QUARANTINED_EW_PMC13369217_Fig_ 1.png"),
        "dest_name": "VERIFIED_EW_PMC13369217_femur_AP_LAT.png",
        "dest_dir": verified_ew_dir,
        "patient_id": "PMC13369217-PAT01",
        "notes": "Femur Ewing sarcoma in 17-year-old male. AP/Lateral radiograph. Admitted intact per protocol."
    },
    {
        "cid": "CAND_0145",
        "pmcid": "PMC12731371",
        "class": "Chondrosarcoma",
        "src": os.path.join(quar_dir, "QUARANTINED_CS_PMC12731371_Figure_1.png"),
        "dest_name": "VERIFIED_CS_PMC12731371_rib_AP.png",
        "dest_dir": verified_cs_dir,
        "patient_id": "PMC12731371-PAT01",
        "notes": "Secondary peripheral chondrosarcoma (grade 1) of rib in 29-year-old male. Plain radiograph. Admitted intact per protocol."
    }
]

for adm in admissions_quarantine:
    src_p = adm["src"]
    dst_p = os.path.join(adm["dest_dir"], adm["dest_name"])
    if os.path.exists(src_p):
        im = Image.open(src_p).convert("L")
        im.save(dst_p)
        sha = compute_sha(dst_p)
        idx = df_reg[df_reg["candidate_id"] == adm["cid"]].index
        if len(idx) > 0:
            df_reg.loc[idx, "inclusion_status"] = "VERIFIED_CANDIDATE_ADMITTED"
            df_reg.loc[idx, "image_id"] = adm["dest_name"]
            df_reg.loc[idx, "patient_id"] = adm["patient_id"]
            df_reg.loc[idx, "sha256"] = sha
            df_reg.loc[idx, "notes"] = adm["notes"]
            df_reg.loc[idx, "rejection_reason"] = "NONE"
        print(f"  Admitted: {adm['dest_name']} (Patient: {adm['patient_id']})")
    else:
        print(f"  Source not found: {src_p}")

# 2. Reject non-qualifying cases from quarantine
rejections_quarantine = [
    ("CAND_0125", "PMC13558099", "REJECTED_DIAGNOSIS_MISMATCH (Neuroblastoma, not Ewing Sarcoma)"),
    ("CAND_0130", "PMC13348539", "REJECTED_DIAGNOSIS_MISMATCH (Benign Ollier Disease / Enchondroma, not Chondrosarcoma)"),
    ("CAND_0131", "PMC13032380", "REJECTED_DIAGRAM_FLOWCHART (Multimodal AI Pipeline flowchart, not a radiograph)"),
    ("CAND_0132", "PMC13366604", "REJECTED_VETERINARY_CASE (Canine rib osteochondroma in a dog)"),
    ("CAND_0134", "PMC13348417", "REJECTED_DIAGNOSIS_MISMATCH (Benign enchondroma, not Chondrosarcoma)"),
    ("CAND_0135", "PMC13033436", "REJECTED_DIAGNOSIS_MISMATCH (Synovial Chondromatosis, not Chondrosarcoma)"),
    ("CAND_0136", "PMC13051157", "REJECTED_NEGATIVE_SCREENING_RADIOGRAPH (Normal chest X-ray screening, primary tumor is soft-tissue renal)"),
    ("CAND_0139", "PMC11723737", "REJECTED_DIAGNOSIS_MISMATCH (Metastatic neuroblastoma mimic, not Ewing's Sarcoma)"),
    ("CAND_0141", "PMC13499016", "REJECTED_DIAGNOSIS_MISMATCH (Multiple Myeloma, not Chondrosarcoma)"),
    ("CAND_0142", "PMC13548305", "REJECTED_DIAGNOSIS_MISMATCH (Osteoblastoma, not Chondrosarcoma)"),
    ("CAND_0144", "PMC12377175", "REJECTED_POSTOPERATIVE_FOLLOWUP (Postoperative radiograph with surgical cage)"),
    ("CAND_0146", "PMC13544720", "REJECTED_DIAGNOSIS_MISMATCH (Osteochondroma, benign, not Chondrosarcoma)"),
    ("CAND_0124", "PMC13157956", "REJECTED_LOW_RESOLUTION (131x131 back clinical photo)"),
    ("CAND_0140", "PMC12607454", "REJECTED_MODALITY_MISMATCH (Composite nuclear bone scintigraphy)"),
    ("CAND_0108", "PMC13374990", "REJECTED_DUPLICATE_PATIENT (Patient PMC13374990-PAT01 already admitted)")
]

for cid, pmcid, reason in rejections_quarantine:
    idx = df_reg[df_reg["candidate_id"] == cid].index
    if len(idx) > 0:
        df_reg.loc[idx, "inclusion_status"] = "REJECTED"
        df_reg.loc[idx, "rejection_reason"] = reason
        print(f"  Rejected {cid} ({pmcid}): {reason}")

# 3. Quarantined dental & composite items
quarantine_confirmed = [
    ("CAND_0102", "PMC13526366", "QUARANTINED_PENDING_MAXILLOFACIAL_PROTOCOL (Mandibular panoramic dental radiograph)"),
    ("CAND_0126", "PMC12832077", "QUARANTINED_PENDING_MAXILLOFACIAL_PROTOCOL (Maxillary panoramic dental radiograph)"),
    ("CAND_0128", "PMC12554943", "QUARANTINED_PENDING_MAXILLOFACIAL_PROTOCOL (Mandibular panoramic dental radiograph)"),
    ("CAND_0143", "PMC12508602", "QUARANTINED_COMPOSITE_MULTIMODAL (Figure contains embedded axial MRI panels)")
]

for cid, pmcid, note in quarantine_confirmed:
    idx = df_reg[df_reg["candidate_id"] == cid].index
    if len(idx) > 0:
        df_reg.loc[idx, "inclusion_status"] = "QUARANTINED"
        df_reg.loc[idx, "notes"] = note
        print(f"  Kept Quarantined {cid} ({pmcid}): {note}")

df_reg.to_csv(reg_path, index=False)
print("Updated register after quarantine resolution.")
