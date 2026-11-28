#!/usr/bin/env python3
"""
Phase 44 Academic Submission QA & Forensic Verification Script
Audits Phase 44 artifacts, verifies cryptographic firewalls and locked test set sealing,
and confirms 100% submission readiness.
"""

import os
import sys
import hashlib

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))

PROTECTED_HASHES = {
    "backend/weights/bone_tumor_efficientnet.pth": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
    "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
    "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
    "outputs/cache/features_test_locked.npz": "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842",
    "models/3class/checkpoints/final_frozen_3class_candidate.pth": "d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f",
    "backend/server.py": "7e4c034f60b4a48f68063dc383a1415fede1503171b5b80b95ffbb81ab04e82d",
    "backend/investigational_5class/xai_gradcam.py": "5b8652c573f5d8a11aef8f367c77096ffb607a5ff69d68835ec76e7451f217d1"
}

PHASE44_FILES = [
    "outputs/phase44/audit/reference_audit.md",
    "outputs/phase44/audit/citation_consistency.md",
    "outputs/phase44/audit/numerical_consistency.md",
    "outputs/phase44/audit/scientific_claims_audit.md",
    "outputs/phase44/audit/presentation_audit.md",
    "outputs/phase44/submission_manifest.md",
    "outputs/phase44/final_submission_checklist.md"
]


def compute_sha256(rel_path: str) -> str:
    full_path = os.path.join(BASE_DIR, rel_path)
    if not os.path.exists(full_path):
        return "MISSING"
    h = hashlib.sha256()
    with open(full_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("=" * 80)
    print("OSTEOXAI PHASE 44: FINAL ACADEMIC SUBMISSION QUALITY AUDIT")
    print("=" * 80)

    # 1. Verify Phase 44 Files
    print("\n--- 1. Phase 44 Artifact Completeness ---")
    files_ok = True
    for f in PHASE44_FILES:
        path = os.path.join(BASE_DIR, f)
        exists = os.path.exists(path)
        size = os.path.getsize(path) if exists else 0
        status = "PASS" if (exists and size > 0) else "FAIL"
        print(f"  [{status}] {f} ({size} bytes)")
        if not (exists and size > 0):
            files_ok = False

    # 2. Cryptographic Firewall Verification
    print("\n--- 2. Cryptographic Firewall & Sealed Test Verification ---")
    hashes_ok = True
    for rel_path, expected in PROTECTED_HASHES.items():
        actual = compute_sha256(rel_path)
        matches = (actual == expected)
        status = "PASS" if matches else "FAIL"
        print(f"  [{status}] {rel_path} -> {actual[:16]}...")
        if not matches:
            hashes_ok = False

    print("\n" + "=" * 80)
    overall = files_ok and hashes_ok
    status_str = "PASS" if overall else "FAIL"
    print(f"PHASE 44 AUDIT OVERALL VERDICT: {status_str}")
    print("=" * 80)
    return overall


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
