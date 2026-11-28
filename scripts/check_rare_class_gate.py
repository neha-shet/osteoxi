# -*- coding: utf-8 -*-
"""
OSTEOXAI — RARE-CLASS RETRAINING READINESS GATE CHECKER
Phase 39 Automated Governance Script
Evaluates verified repository inventory + admitted incoming external cases.
"""

import os
import sys
import json
import numpy as np

def main():
    project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
    p38_path = os.path.join(project_root, "outputs", "phase38", "phase38_acquisition_inventory.json")
    incoming_manifest = os.path.join(project_root, "outputs", "phase39", "acquisition", "incoming", "incoming_manifest.json")
    
    # Baseline verified repository counts (Phase 38 source of truth)
    n_ewing = 19
    n_chondro = 16
    n_tier_ab = 5
    inst_count = 2
    country_count = 2
    site_count = 5

    # Check incoming external admitted cases if present
    if os.path.exists(incoming_manifest):
        try:
            with open(incoming_manifest, "r", encoding="utf-8") as f:
                inc_data = json.load(f)
            for case in inc_data.get("admitted_cases", []):
                if case.get("status") == "ADMITTED":
                    diag = case.get("diagnosis", "").lower()
                    if "ewing" in diag:
                        n_ewing += 1
                    elif "chondro" in diag:
                        n_chondro += 1
                    if case.get("pathology_tier") in ["Tier_A", "Tier_B"]:
                        n_tier_ab += 1
        except Exception as e:
            print(f"Warning reading incoming manifest: {e}", file=sys.stderr)

    total_patients = n_ewing + n_chondro
    tier_ab_pct = round((n_tier_ab / total_patients) * 100, 2) if total_patients > 0 else 0.0

    min_ew_target = 50
    min_cs_target = 50
    pref_ew_target = 100
    pref_cs_target = 100

    min_ew_gap = max(0, min_ew_target - n_ewing)
    min_cs_gap = max(0, min_cs_target - n_chondro)
    pref_ew_gap = max(0, pref_ew_target - n_ewing)
    pref_cs_gap = max(0, pref_cs_target - n_chondro)

    retraining_eligible = (n_ewing >= min_ew_target) and (n_chondro >= min_cs_target)
    preferred_eligible = (
        (n_ewing >= pref_ew_target) and 
        (n_chondro >= pref_cs_target) and 
        (tier_ab_pct >= 80.0)
    )

    status_str = "RETRAINING_ELIGIBLE" if retraining_eligible else "RETRAINING_NOT_ELIGIBLE"

    result_json = {
        "Ewing_verified_patients": n_ewing,
        "Chondrosarcoma_verified_patients": n_chondro,
        "Ewing_gap_to_50": min_ew_gap,
        "Chondrosarcoma_gap_to_50": min_cs_gap,
        "Ewing_gap_to_100": pref_ew_gap,
        "Chondrosarcoma_gap_to_100": pref_cs_gap,
        "total_rare_class_patients": total_patients,
        "Tier_A_B_patients": n_tier_ab,
        "Tier_A_B_percentage": tier_ab_pct,
        "institution_count": inst_count,
        "country_count": country_count,
        "site_count": site_count,
        "RETRAINING_ELIGIBLE": retraining_eligible,
        "PREFERRED_RETRAINING_ELIGIBLE": preferred_eligible,
        "status": status_str,
        "decision": "ACQUISITION PIPELINE ACTIVE — RETRAINING NOT ELIGIBLE" if not retraining_eligible else "GATE_PASSED"
    }

    # Save to outputs/phase39
    p39_out = os.path.join(project_root, "outputs", "phase39", "phase39_retraining_gate.json")
    with open(p39_out, "w", encoding="utf-8") as f:
        json.dump(result_json, f, indent=2)

    print("=" * 70)
    print("OSTEOXAI — RARE-CLASS RETRAINING READINESS GATE (PHASE 39)")
    print("=" * 70)
    print(f"Ewing's Sarcoma Patients:    {n_ewing:2d} / {min_ew_target} ({n_ewing/min_ew_target*100:5.1f}%) [Gap: {min_ew_gap:2d}]")
    print(f"Chondrosarcoma Patients:     {n_chondro:2d} / {min_cs_target} ({n_chondro/min_cs_target*100:5.1f}%) [Gap: {min_cs_gap:2d}]")
    print(f"Total Rare-Class Patients:   {total_patients:2d} / 100 ({total_patients/100*100:5.1f}%) [Gap: {min_ew_gap+min_cs_gap:2d}]")
    print(f"Tier A/B Pathology Evidence: {n_tier_ab:2d} / {total_patients:2d} ({tier_ab_pct:5.1f}%) [Preferred Target: >=80%]")
    print("-" * 70)
    print(f"RETRAINING_ELIGIBLE:           {retraining_eligible}")
    print(f"PREFERRED_RETRAINING_ELIGIBLE: {preferred_eligible}")
    print("-" * 70)
    if not retraining_eligible:
        print("STATUS: ACQUISITION PIPELINE ACTIVE — RETRAINING NOT ELIGIBLE")
        print("ACTION: Retraining embargo active. Retain frozen Phase 30 production model.")
        sys.exit(1)
    else:
        print("STATUS: GATE_PASSED")
        sys.exit(0)

if __name__ == "__main__":
    main()
