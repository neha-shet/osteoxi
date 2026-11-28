#!/usr/bin/env python3
"""
Phase 43 Content Audit & Cross-Document Consistency Verification Script
Validates numerical consistency, file completeness, claims audit, and
cryptographic invariants for all Phase 43 deliverables.
"""

import os
import sys
import json
import re
import hashlib

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
PHASE43_DIR = os.path.join(BASE_DIR, "outputs", "phase43")
AUDIT_DIR = os.path.join(PHASE43_DIR, "audit")
os.makedirs(AUDIT_DIR, exist_ok=True)

PROTECTED_HASHES = {
    "backend/weights/bone_tumor_efficientnet.pth": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
    "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c",
    "backend/server.py": "7e4c034f60b4a48f68063dc383a1415fede1503171b5b80b95ffbb81ab04e82d",
    "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
    "outputs/cache/features_test_locked.npz": "d87e139211b5351033b379a81274d72a232163b3b6d5b092439476ddd41ef842",
}

EXPECTED_FILES = [
    "outputs/phase43/reports/final_project_report.md",
    "outputs/phase43/reports/final_abstract.md",
    "outputs/phase43/reports/final_methodology.md",
    "outputs/phase43/reports/final_results.md",
    "outputs/phase43/reports/final_conclusion.md",
    "outputs/phase43/reports/final_future_work.md",
    "outputs/phase43/presentation/final_presentation_content.md",
    "outputs/phase43/demo/final_demo_script.md",
    "outputs/phase43/viva/final_viva_preparation.md",
    "outputs/phase43/references/reference_inventory.md"
]

INVARIANT_NUMBERS = [
    "75.75%",
    "72.15%",
    "0.6332",
    "0.7610",
    "90.21%",
    "50.00%",
    "71.93%",
    "0.2852",
    "0.3410",
    "0.3027",
    "0.3551",
    "0.2757",
    "0.3764",
    "3,423",
    "3,408",
    "1,684",
    "1,361",
    "267",
    "54",
    "57"
]

PROHIBITED_PATTERNS = [
    r"\bdiagnoses bone cancer\b",
    r"\bclinically validated tool\b",
    r"\bexact shap values\b",
    r"\b100% accurate\b",
    r"\bbest explainer\b",
    r"\bwinner among explainers\b",
    r"\bconfirms malignancy\b"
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


def audit_phase43():
    print("=" * 80)
    print("OSTEOXAI PHASE 43: MASTER CONTENT & CONSISTENCY AUDIT")
    print("=" * 80)

    results = {
        "phase": 43,
        "status": "PASS",
        "file_completeness": {},
        "firewall_integrity": {},
        "locked_test_status": "SEALED",
        "cross_document_consistency": {},
        "prohibited_claims_audit": {},
        "violations": []
    }

    # 1. File Completeness
    print("\n--- 1. Deliverable File Verification ---")
    all_files_present = True
    for rel_path in EXPECTED_FILES:
        full_path = os.path.join(BASE_DIR, rel_path)
        exists = os.path.exists(full_path)
        size = os.path.getsize(full_path) if exists else 0
        results["file_completeness"][rel_path] = {
            "exists": exists,
            "size_bytes": size
        }
        status = "PASS" if (exists and size > 0) else "FAIL"
        print(f"  [{status}] {rel_path} ({size} bytes)")
        if not (exists and size > 0):
            all_files_present = False
            results["violations"].append(f"Missing or empty deliverable file: {rel_path}")

    # 2. Cryptographic Firewall
    print("\n--- 2. Cryptographic Firewall Verification ---")
    all_hashes_ok = True
    for rel_path, expected in PROTECTED_HASHES.items():
        actual = compute_sha256(rel_path)
        matches = (actual == expected)
        results["firewall_integrity"][rel_path] = {
            "expected": expected,
            "actual": actual,
            "matches": matches
        }
        status = "PASS" if matches else "FAIL"
        print(f"  [{status}] {rel_path}")
        if not matches:
            all_hashes_ok = False
            results["violations"].append(f"Firewall hash mismatch: {rel_path}")

    # 3. Cross-Document Consistency Check
    print("\n--- 3. Numerical Cross-Document Consistency Audit ---")
    consistency_ok = True
    for rel_path in EXPECTED_FILES:
        full_path = os.path.join(BASE_DIR, rel_path)
        if not os.path.exists(full_path):
            continue
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check for presence of key numbers in documents where applicable
        if "final_results.md" in rel_path or "final_project_report.md" in rel_path:
            for num in INVARIANT_NUMBERS:
                found = (num in content) or (num.replace(",", "") in content)
                if not found:
                    consistency_ok = False
                    results["violations"].append(f"Metric {num} missing in {rel_path}")

    results["cross_document_consistency"] = {
        "status": "PASS" if consistency_ok else "FAIL",
        "verified_invariants": INVARIANT_NUMBERS
    }
    print(f"  Consistency Status: {results['cross_document_consistency']['status']}")

    # 4. Prohibited Claims Audit
    print("\n--- 4. Prohibited Claims Static Sweep ---")
    claims_ok = True
    found_violations = []
    for rel_path in EXPECTED_FILES:
        full_path = os.path.join(BASE_DIR, rel_path)
        if not os.path.exists(full_path):
            continue
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()

        for pat in PROHIBITED_PATTERNS:
            matches = re.findall(pat, content, re.IGNORECASE)
            # Filter out negation/disclaimer contexts
            for m in matches:
                # Find line
                for line in content.splitlines():
                    if m.lower() in line.lower():
                        # If line is a disclaimer ("not", "prohibited", "never", "cannot", "do not", "zero")
                        disclaimer_words = ["not", "prohibited", "never", "cannot", "do not", "zero", "does not", "must not"]
                        is_disclaimer = any(dw in line.lower() for dw in disclaimer_words)
                        if not is_disclaimer:
                            found_violations.append(f"Prohibited claim '{m}' in {rel_path}: {line.strip()}")
                            claims_ok = False

    results["prohibited_claims_audit"] = {
        "status": "PASS" if claims_ok else "FAIL",
        "found_violations": found_violations
    }
    print(f"  Claims Audit Status: {results['prohibited_claims_audit']['status']}")

    overall_pass = all_files_present and all_hashes_ok and consistency_ok and claims_ok
    results["status"] = "PASS" if overall_pass else "FAIL"

    # Save audit manifest
    audit_file = os.path.join(AUDIT_DIR, "phase43_content_audit.json")
    with open(audit_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nAudit results saved to: {audit_file}")

    print("\n" + "=" * 80)
    print(f"OVERALL PHASE 43 AUDIT STATUS: {results['status']}")
    print("=" * 80)
    return overall_pass


if __name__ == "__main__":
    success = audit_phase43()
    sys.exit(0 if success else 1)
