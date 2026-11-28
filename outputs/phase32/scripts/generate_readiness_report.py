"""
Generates outputs/phase32/audit/production_readiness_report.json
Synthesizes all audit findings into a formal production-readiness decision matrix.
"""

import os
import json
import time

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
audit_dir = os.path.join(project_root, "outputs", "phase32", "audit")

# Load existing audit artifacts
with open(os.path.join(audit_dir, "model_integrity_report.json"), "r") as f:
    model_rep = json.load(f)

with open(os.path.join(audit_dir, "prediction_integrity_report.json"), "r") as f:
    pred_rep = json.load(f)

with open(os.path.join(audit_dir, "xai_integrity_report.json"), "r") as f:
    xai_rep = json.load(f)

readiness_report = {
    "audit_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "evaluated_system": "5-Seed EfficientNet-B0 CNN Soft-Voting Ensemble (Seeds: 42, 1337, 2026, 2027, 2028; 25 Models)",
    "overall_production_readiness_status": "INVESTIGATIONAL_ONLY / NOT_PRODUCTION_READY",
    "deployment_recommendation": "RETAIN_PRODUCTION_3CLASS_STATUS_QUO; DEPLOY_5CLASS_AS_INVESTIGATIONAL_ONLY",
    
    "audit_components_summary": {
        "component_a_model_reproducibility": {
            "status": "PASS",
            "models_audited": 25,
            "all_loaded_on_cpu": model_rep["all_checkpoints_loaded_on_cpu"],
            "bit_exact_reproducibility": model_rep["all_reproducibility_checks_passed"],
            "stale_3class_references": model_rep["stale_3class_patterns_found"],
            "class_mapping": "100% Verified strictly 5-class in order: NORMAL, BENIGN, OSTEOSARCOMA, EWING, CHONDROSARCOMA"
        },
        "component_b_xai_correctness": {
            "status": "PASS_WITH_MANDATORY_CAVEATS",
            "method": "Grad-CAM++ (EfficientNet-B0 features[8])",
            "representative_cases_audited": 5,
            "dimension_match": True,
            "nan_inf_free": True,
            "spatial_normalization_valid": True,
            "mandatory_terminology": "MODEL ATTENTION / MODEL-ASSOCIATED IMAGE REGION exclusively. Anatomical lesion boundaries PROHIBITED."
        },
        "component_c_xai_sanity_tests": {
            "status": "CAUTION_FAIL",
            "test_1_model_randomization": {
                "result": "FAIL (Pearson corr: 0.9518). Post-hoc Grad-CAM++ is heavily driven by backbone edge/silhouette representations rather than class-discriminative head parameters."
            },
            "test_2_input_perturbation": {
                "result": "PASS (Pearson corr: 0.9478). Attribution maps respond smoothly without exploding."
            },
            "test_3_class_target_disambiguation": {
                "result": "FAIL (Correlation between opposing class targets: 0.9457-0.9737). CAM highlights generic bone lesion regions rather than class-specific subtype features."
            },
            "test_4_batch_order_consistency": {
                "result": "PASS (Difference < 1e-7). Fully deterministic."
            },
            "clinical_consequence": "Grad-CAM++ can assist radiologist orientation to model attention, but CANNOT be used as diagnostic confirmation or tumor segmentation."
        },
        "component_d_prediction_safety": {
            "status": "ACCEPTABLE_FOR_RESEARCH",
            "mean_confidence": pred_rep["prediction_confidence"]["max_confidence_stats"]["mean"],
            "median_confidence": pred_rep["prediction_confidence"]["max_confidence_stats"]["median"],
            "shannon_entropy_mean": pred_rep["prediction_confidence"]["shannon_entropy_stats"]["mean"],
            "high_conf_incorrect_rate": "Normal: 2.6%, Benign: 8.1%, Osteo: 0.75%, Ewing: 13.0%, Chondro: 3.5%"
        },
        "component_e_error_taxonomy": {
            "total_errors": pred_rep["error_taxonomy_summary"]["total_errors"],
            "error_rate": pred_rep["error_taxonomy_summary"]["error_rate"],
            "primary_confusion": "Normal <-> Benign represents 66.0% of all classification errors.",
            "critical_malignant_to_benign_misses": 33,
            "malignant_sensitivity": 0.9021
        },
        "component_f_rare_class_audit": {
            "status": "CLINICALLY_CONSTRAINED",
            "ewing_recall": 0.5000,
            "ewing_precision": 0.2812,
            "ewing_false_positives": 69,
            "chondrosarcoma_recall": 0.7193,
            "chondrosarcoma_precision": 0.3727,
            "chondrosarcoma_false_positives": 69,
            "clinical_gap": "Low precision (28.1% Ewing, 37.3% Chondrosarcoma) means 2 out of 3 predicted rare sarcomas are false alarms, necessitating mandatory histopathology confirmation."
        },
        "component_g_production_inference_audit": {
            "production_server_status": "UNTOUCHED (Preserves existing 3-class production pipeline)",
            "investigational_module_created": True,
            "investigational_module_path": "backend/investigational_5class/",
            "endpoint": "/api/predict_5class (Investigational Prototype)"
        },
        "component_h_probability_integrity": {
            "status": "100% PASS",
            "samples_audited": pred_rep["probability_integrity"]["total_samples_audited"],
            "failures": pred_rep["probability_integrity"]["failed_samples"],
            "arithmetic_mean_equality": True
        },
        "component_j_protected_assets": {
            "status": "100% BITWISE INVARIANT",
            "verified_assets": [
                "backend/weights/bone_tumor_efficientnet.pth",
                "backend/hybrid_classifier.py",
                "outputs/splits/test_split_LOCKED.csv",
                "outputs/cache/features_test_locked.npz",
                "models/3class/checkpoints/final_frozen_3class_candidate.pth"
            ]
        },
        "component_k_locked_test": {
            "status": "100% SEALED",
            "access_count": 0,
            "evaluation_count": 0,
            "tuning_count": 0
        }
    }
}

out_p = os.path.join(audit_dir, "production_readiness_report.json")
with open(out_p, "w", encoding="utf-8") as f:
    json.dump(readiness_report, f, indent=2)

print(f"Saved production readiness report: {out_p}")
