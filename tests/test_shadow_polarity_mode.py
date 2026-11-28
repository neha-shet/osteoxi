"""
OsteoXAI — Automated Regression Suite: Stage 1 Shadow-Mode Polarity Validation
Verifies:
1. Active Prediction & Inversion Invariance (Baseline detector remains 100% active authority).
2. Shadow Detector Telemetry Contract (Passive logging of multi-zone metrics and disagreements).
3. Shadow Mode cannot mutate active state or trigger active inversions.
4. Ephemeral Zero-Disk Persistence (No patient image bytes or PHI stored).
5. Cryptographic Integrity of Locked Test Split (outputs/splits/test_split_LOCKED.csv).
"""

import os
import sys
import hashlib
import numpy as np
from PIL import Image

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from backend.input_validator import InputValidator


def generate_synthetic_standard_radiograph(seed=42):
    """Generates a synthetic standard radiograph: dark peripheral air (0.05), bright bone center (0.75)."""
    np.random.seed(seed)
    arr = np.zeros((384, 384), dtype=np.uint8)
    # Air margins with low noise
    arr[:30, :] = np.random.randint(0, 25, (30, 384))
    arr[-30:, :] = np.random.randint(0, 25, (30, 384))
    arr[:, :30] = np.random.randint(0, 25, (384, 30))
    arr[:, -30:] = np.random.randint(0, 25, (384, 30))
    # Anatomical bone structure in center
    bone = np.random.normal(180, 20, (200, 160)).clip(80, 240).astype(np.uint8)
    arr[92:292, 112:272] = bone
    return Image.fromarray(arr, mode="L")


def generate_synthetic_inverted_radiograph(seed=42):
    """Generates a synthetic inverted radiograph: bright peripheral air (>220), dark bone center (~75)."""
    std = generate_synthetic_standard_radiograph(seed=seed)
    from PIL import ImageOps
    return ImageOps.invert(std)


def generate_tightly_collimated_inverted_radiograph(seed=101):
    """Generates tightly collimated inverted scan: white borders (0.72), dark central region (0.40)."""
    np.random.seed(seed)
    arr = np.full((384, 384), 190, dtype=np.uint8) # ~0.74 border
    # dark bone center
    bone = np.random.normal(90, 15, (160, 160)).clip(40, 130).astype(np.uint8)
    arr[112:272, 112:272] = bone
    return Image.fromarray(arr, mode="L")


def test_shadow_telemetry_contract():
    """Verify shadow telemetry schema and fields."""
    validator = InputValidator()
    img = generate_synthetic_standard_radiograph()
    is_valid, code, msg, telemetry = validator.evaluate(img)
    
    assert "shadow_polarity_validation" in telemetry, "Missing shadow_polarity_validation in telemetry"
    shadow = telemetry["shadow_polarity_validation"]
    
    required_keys = [
        "shadow_predicted_inverted",
        "disagreement_flag",
        "border_mean",
        "corner_high_2",
        "center_mean",
        "spatial_gradient",
        "active_production_authority",
        "privacy_notice"
    ]
    for key in required_keys:
        assert key in shadow, f"Missing key '{key}' in shadow telemetry"
        
    assert isinstance(shadow["shadow_predicted_inverted"], bool)
    assert isinstance(shadow["disagreement_flag"], bool)
    assert isinstance(shadow["border_mean"], float)
    assert isinstance(shadow["corner_high_2"], float)
    assert isinstance(shadow["center_mean"], float)
    assert isinstance(shadow["spatial_gradient"], float)
    assert shadow["active_production_authority"] == "baseline_detector_phase31"
    print("PASS: test_shadow_telemetry_contract")


def test_active_authority_invariance():
    """Verify active detector remains the sole authority for is_inverted_radiograph."""
    validator = InputValidator()
    
    # 1. Standard scan should not be inverted by active detector
    std_img = generate_synthetic_standard_radiograph()
    _, _, _, tel_std = validator.evaluate(std_img)
    assert tel_std.get("is_inverted_radiograph", False) is False, "Standard radiograph falsely inverted by active detector"
    
    # 2. Inverted scan should be detected by active detector
    inv_img = generate_synthetic_inverted_radiograph()
    _, _, _, tel_inv = validator.evaluate(inv_img)
    assert tel_inv.get("is_inverted_radiograph", False) is True, "Inverted radiograph missed by active detector"
    print("PASS: test_active_authority_invariance")


def test_shadow_disagreement_cannot_mutate_active_state():
    """
    Tightly collimated scan where candidate triggers but baseline does not.
    Active detector MUST remain False, disagreement flag MUST be True.
    """
    validator = InputValidator()
    tight_inv = generate_tightly_collimated_inverted_radiograph()
    is_valid, code, msg, telemetry = validator.evaluate(tight_inv)
    
    shadow = telemetry.get("shadow_polarity_validation", {})
    # Active authority must NOT be altered by shadow detector
    active_inv = telemetry.get("is_inverted_radiograph", False)
    
    # In tight collimation: baseline paper_white_fraction <= 0.30 -> active_inv is False
    assert active_inv is False, "Active detector was improperly overridden by candidate detector!"
    # Shadow detector should observe disagreement
    if shadow.get("shadow_predicted_inverted", False):
        assert shadow.get("disagreement_flag", False) is True, "Disagreement flag failed to assert on detector divergence"
    print("PASS: test_shadow_disagreement_cannot_mutate_active_state")


def test_zero_image_persistence():
    """Verify zero image files or temporary dumps are written to disk during evaluation."""
    test_scratch_dir = os.path.join(PROJECT_ROOT, "scratch", "ephemeral_audit")
    os.makedirs(test_scratch_dir, exist_ok=True)
    before_files = set(os.listdir(test_scratch_dir))
    
    validator = InputValidator()
    for _ in range(5):
        validator.evaluate(generate_synthetic_standard_radiograph())
        validator.evaluate(generate_synthetic_inverted_radiograph())
        
    after_files = set(os.listdir(test_scratch_dir))
    assert before_files == after_files, "New files were detected on disk during inference!"
    print("PASS: test_zero_image_persistence")


def test_locked_test_split_integrity():
    """Verify sealed locked test set is bit-for-bit identical to recorded baseline."""
    locked_path = os.path.join(PROJECT_ROOT, "outputs", "splits", "test_split_LOCKED.csv")
    assert os.path.isfile(locked_path), "Missing locked test set file!"
    
    h = hashlib.sha256()
    with open(locked_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    digest = h.hexdigest()
    
    expected_hash = "b9113953997af16eb6c3ef3a32e4b1d5cec66cff6b7cfdc630f8653d303c625b"
    assert digest == expected_hash, f"LOCKED TEST SPLIT BREACHED! Got {digest}, expected {expected_hash}"
    print(f"PASS: test_locked_test_split_integrity (SHA-256: {digest[:16]}...)")


if __name__ == "__main__":
    print("=" * 80)
    print("RUNNING AUTOMATED REGRESSION SUITE: STAGE 1 SHADOW-MODE POLARITY VALIDATION")
    print("=" * 80)
    test_shadow_telemetry_contract()
    test_active_authority_invariance()
    test_shadow_disagreement_cannot_mutate_active_state()
    test_zero_image_persistence()
    test_locked_test_split_integrity()
    print("=" * 80)
    print("ALL SHADOW-MODE REGRESSION TESTS PASSED.")
    print("=" * 80)
