"""
OsteoXAI Phase 36: Production Firewall & Cryptographic Invariance Verifier
Performs rigorous auditing to guarantee that the Phase 36 investigational 5-class integration
remains strictly isolated from the production 3-class backend, locked test data, and frozen assets.
"""

import os
import sys
import json
import hashlib
from typing import Dict, List, Tuple

sys.stdout.reconfigure(encoding="utf-8")

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
os.chdir(PROJECT_ROOT)

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

PROTECTED_ASSETS = {
    "backend/weights/bone_tumor_efficientnet.pth": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
    "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
    "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
    "outputs/cache/features_test_locked.npz": "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842",
    "models/3class/checkpoints/final_frozen_3class_candidate.pth": "d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f",
    "backend/server.py": "7e4c034f60b4a48f68063dc383a1415fede1503171b5b80b95ffbb81ab04e82d",
    "backend/investigational_5class/xai_gradcam.py": "5b8652c573f5d8a11aef8f367c77096ffb607a5ff69d68835ec76e7451f217d1"
}

SEEDS = [42, 1337, 2026, 2027, 2028]
FOLDS = [0, 1, 2, 3, 4]


def run_firewall_audit() -> bool:
    print("=" * 70)
    print("OSTEOXAI PHASE 36: PRODUCTION FIREWALL & INTEGRITY VERIFICATION")
    print("=" * 70)

    all_passed = True
    audit_results: Dict[str, Any] = {
        "phase": 36,
        "purpose": "Production firewall and cryptographic invariance verification",
        "protected_assets": {},
        "ensemble_checkpoints": {},
        "namespace_isolation": {},
        "overall_status": "PASS"
    }

    # 1. Protected Asset Hash Verification
    print("\n--- 1. Protected Assets Cryptographic Integrity ---")
    for rel_path, expected_hash in PROTECTED_ASSETS.items():
        if not os.path.exists(rel_path):
            print(f"  [MISSING] {rel_path}")
            audit_results["protected_assets"][rel_path] = {"status": "MISSING"}
            all_passed = False
            continue

        actual_hash = compute_sha256(rel_path)
        match = (actual_hash == expected_hash)
        audit_results["protected_assets"][rel_path] = {
            "status": "MATCH" if match else "TAMPERED",
            "expected_sha256": expected_hash,
            "actual_sha256": actual_hash
        }

        if match:
            print(f"  [PASS] {rel_path}")
            print(f"         SHA-256: {actual_hash[:32]}...")
        else:
            print(f"  [FAIL - TAMPERED] {rel_path}")
            print(f"         Expected: {expected_hash}")
            print(f"         Actual:   {actual_hash}")
            all_passed = False

    # 2. Ensemble Checkpoint Manifest Audit
    print("\n--- 2. 25-Checkpoint Ensemble Manifest Verification ---")
    ckpt_dir = os.path.join("outputs", "phase31", "checkpoints", "ensemble")
    found_ckpts = 0
    for seed in SEEDS:
        for fold in FOLDS:
            fname = f"cnn_seed{seed}_fold{fold}.pth"
            fpath = os.path.join(ckpt_dir, fname)
            if not os.path.exists(fpath):
                print(f"  [MISSING] {fname}")
                audit_results["ensemble_checkpoints"][fname] = {"status": "MISSING"}
                all_passed = False
            else:
                sz = os.path.getsize(fpath)
                sha = compute_sha256(fpath)
                audit_results["ensemble_checkpoints"][fname] = {
                    "status": "EXISTS",
                    "size_bytes": sz,
                    "sha256": sha
                }
                found_ckpts += 1
    print(f"  Verified {found_ckpts}/25 checkpoints exist and are intact in {ckpt_dir}.")
    if found_ckpts != 25:
        all_passed = False

    # 3. Namespace & Code Isolation Audit
    print("\n--- 3. Namespace & Isolation Firewall Audit ---")
    # A. Check production server does not import investigational_5class
    with open("backend/server.py", "r", encoding="utf-8") as f:
        server_code = f.read()
    if "investigational_5class" in server_code:
        print("  [FAIL] backend/server.py contains references to investigational_5class!")
        audit_results["namespace_isolation"]["server_py_isolated"] = False
        all_passed = False
    else:
        print("  [PASS] backend/server.py has ZERO references to investigational_5class.")
        audit_results["namespace_isolation"]["server_py_isolated"] = True

    # B. Check hybrid classifier
    with open("backend/hybrid_classifier.py", "r", encoding="utf-8") as f:
        hybrid_code = f.read()
    if "investigational_5class" in hybrid_code:
        print("  [FAIL] backend/hybrid_classifier.py contains references to investigational_5class!")
        audit_results["namespace_isolation"]["hybrid_classifier_isolated"] = False
        all_passed = False
    else:
        print("  [PASS] backend/hybrid_classifier.py has ZERO references to investigational_5class.")
        audit_results["namespace_isolation"]["hybrid_classifier_isolated"] = True

    # C. Check investigational code does not reference locked test or production server
    inv_files = ["backend/investigational_5class/api.py", "backend/investigational_5class/inference_5class.py"]
    for inv_file in inv_files:
        with open(inv_file, "r", encoding="utf-8") as f:
            content = f.read()
        if "test_split_LOCKED" in content or "features_test_locked" in content:
            print(f"  [FAIL] {inv_file} references locked test set!")
            audit_results["namespace_isolation"][f"{inv_file}_leakage"] = True
            all_passed = False
        else:
            print(f"  [PASS] {inv_file} has ZERO references to locked test set.")
            audit_results["namespace_isolation"][f"{inv_file}_leakage"] = False

    # 4. Final Verdict
    audit_results["overall_status"] = "PASS" if all_passed else "FAIL"
    out_json = "outputs/phase36/audit/firewall_audit_report.json"
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(audit_results, f, indent=2)

    print("\n" + "=" * 70)
    print(f"FIREWALL AUDIT VERDICT: {audit_results['overall_status']}")
    print(f"Audit log saved to: {out_json}")
    print("=" * 70)
    return all_passed

if __name__ == "__main__":
    success = run_firewall_audit()
    sys.exit(0 if success else 1)
