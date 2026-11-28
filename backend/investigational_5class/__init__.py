"""
OsteoXAI Investigational 5-Class Vision Module
Standalone package containing the 25-checkpoint EfficientNet-B0 ensemble
and the authoritative Standard Grad-CAM explainability engine.

INVESTIGATIONAL / RESEARCH USE ONLY - NOT FOR CLINICAL DIAGNOSIS
"""

from backend.investigational_5class.inference_5class import (
    Investigational5ClassEnsemble,
    CLASS5_LABELS,
    NUM_CLASSES,
    CLASS5_TO_IDX,
    IDX_TO_CLASS5,
    SEEDS,
    FOLDS,
)
from backend.investigational_5class.api import app

__all__ = [
    "Investigational5ClassEnsemble",
    "app",
    "CLASS5_LABELS",
    "NUM_CLASSES",
    "CLASS5_TO_IDX",
    "IDX_TO_CLASS5",
    "SEEDS",
    "FOLDS",
]
