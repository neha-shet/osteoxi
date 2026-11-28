import hashlib
import os
import sys

PROTECTED_MANIFEST = {
    "backend/weights/bone_tumor_efficientnet.pth": "aef6822e7b8a965df564fda0cc7c0396c2adb7c2f2d2cba61b96fe8b2ac39c90",
    "models/3class/checkpoints/final_frozen_3class_candidate.pth": "d61109dbe3707899401d87f7421bb741b6632f689a3b352a3149afb49389dd0f",
    "models/3class/checkpoints/EXP_3C_B2.pth": "b87fa6586f79a1d131136eeba79abb41bbedf98e49a9cd5b9aa0282fc74c8ece",
    "outputs/phase36/checkpoints/P36_C3_seed_42.pth": "39eed0180325540cc63ae473f3633ac6b01dd5292391f1ae34139da2192e3df3",
    "outputs/splits/test_split_LOCKED.csv": "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b",
    "backend/hybrid_classifier.py": "46f3eb5342ff650c7d16a128007669001ed22b15989547b66483a880a3cf0f4c"
}

def verify_all_protected():
    print("===============================================================")
    print("      OSTEOXAI AUTOMATED SAFEGUARD INTEGRITY AUDIT             ")
    print("===============================================================")
    failures = []
    
    for rel_path, expected_sha in PROTECTED_MANIFEST.items():
        if not os.path.exists(rel_path):
            failures.append(f"MISSING ASSET: {rel_path} does not exist!")
            continue
            
        with open(rel_path, "rb") as f:
            actual_sha = hashlib.sha256(f.read()).hexdigest()
            
        if actual_sha != expected_sha:
            failures.append(
                f"CORRUPTION DETECTED in {rel_path}!\n"
                f"  Expected SHA-256: {expected_sha}\n"
                f"  Actual SHA-256:   {actual_sha}"
            )
        else:
            print(f"[PASS] {rel_path} is BITWISE INVARIANT ({actual_sha[:16]}...)")
            
    if failures:
        print("\n" + "!"*65)
        print("FATAL INTEGRITY VIOLATION: FROZEN PRODUCTION ASSETS ALTERED!")
        print("!"*65)
        for fail in failures:
            print(f" -> {fail}")
        print("!"*65 + "\n")
        raise RuntimeError("Integrity breach detected in OsteoXAI frozen assets!")
        
    print("\nALL FROZEN PRODUCTION AND TEST ASSETS VERIFIED 100% INTACT.\n")
    return True

if __name__ == "__main__":
    verify_all_protected()
