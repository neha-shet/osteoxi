"""
OsteoXAI Phase 31: Authoritative 5-Class Taxonomy Definition
Strictly defines:
  0 = NORMAL
  1 = BENIGN
  2 = OSTEOSARCOMA
  3 = EWING
  4 = CHONDROSARCOMA

This mapping is authoritative throughout Phase 31.
Legacy BTXRD folder ordering (0=Osteo, 1=Ewing, 2=Chondro, 3=Benign, 4=Normal) is REJECTED.
"""

CLASS5_LABELS = [
    "NORMAL",
    "BENIGN",
    "OSTEOSARCOMA",
    "EWING",
    "CHONDROSARCOMA",
]

NUM_CLASSES = 5

CLASS5_TO_IDX = {
    "NORMAL": 0,
    "BENIGN": 1,
    "OSTEOSARCOMA": 2,
    "EWING": 3,
    "CHONDROSARCOMA": 4,
}

IDX_TO_CLASS5 = {
    0: "NORMAL",
    1: "BENIGN",
    2: "OSTEOSARCOMA",
    3: "EWING",
    4: "CHONDROSARCOMA",
}

# Strict assertions
assert len(CLASS5_LABELS) == 5, "CLASS5_LABELS must contain exactly 5 classes."
assert NUM_CLASSES == 5, "NUM_CLASSES must be 5."
assert list(IDX_TO_CLASS5.keys()) == [0, 1, 2, 3, 4], "Labels must strictly be [0, 1, 2, 3, 4]."

# Note: Legacy BTXRD mapping (0=Osteo, 1=Ewing, 2=Chondro, 3=Benign, 4=Normal) is strictly quarantined and rejected.

def validate_class_label(label: int) -> int:
    """Validates that integer label is in {0, 1, 2, 3, 4}."""
    if not isinstance(label, (int, float)) or int(label) not in IDX_TO_CLASS5:
        raise ValueError(f"Invalid Phase 31 class label: {label}. Must be in [0, 1, 2, 3, 4].")
    return int(label)

def get_class_name(label: int) -> str:
    """Returns canonical string name for a 5-class index."""
    validate_class_label(label)
    return IDX_TO_CLASS5[int(label)]

def get_class_idx(name: str) -> int:
    """Returns canonical index for a class name string. Rejects legacy mappings."""
    clean_name = str(name).strip().upper()
    if clean_name in CLASS5_TO_IDX:
        return CLASS5_TO_IDX[clean_name]
    raise ValueError(f"Invalid class name '{name}'. Must be one of {CLASS5_LABELS}. Legacy mappings rejected.")
