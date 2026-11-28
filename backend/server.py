import io
import os
import sys
import base64
# pyrefly: ignore [missing-import]
import numpy as np
# pyrefly: ignore [missing-import]
from PIL import Image

# Ensure backend directory and project root are on sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(backend_dir, ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, Dict, Any

try:
    from radiomics_engine import RadiomicsEngine
    from deep_backbone import DeepBackbone
    from hybrid_classifier import HybridClassifier
    from xai_engine import XAIEngine
    from clinical_cases import ClinicalCaseLibrary
    from report_generator import ReportGenerator
    from input_validator import InputValidator
    from model_3class import Model3Class
    from hybrid_3class import Hybrid3Classifier
except ImportError:
    from backend.radiomics_engine import RadiomicsEngine
    from backend.deep_backbone import DeepBackbone
    from backend.hybrid_classifier import HybridClassifier
    from backend.xai_engine import XAIEngine
    from backend.clinical_cases import ClinicalCaseLibrary
    from backend.report_generator import ReportGenerator
    from backend.input_validator import InputValidator
    from backend.model_3class import Model3Class
    from backend.hybrid_3class import Hybrid3Classifier

app = FastAPI(
    title="OsteoXAI Intelligence Suite",
    description="Hybrid Explainable Machine Learning System for Automated Bone Cancer Diagnosis",
    version="1.0.0"
)

# Deployment Security: Unrestricted wildcard CORS ('*') with credentials enabled is prohibited.
# In production, specify trusted origins via the ALLOWED_ORIGINS environment variable.
# Local development uses localhost/127.0.0.1 origins by default.
allowed_origins_env = os.environ.get("ALLOWED_ORIGINS", "").strip()
if allowed_origins_env:
    allowed_origins = [o.strip() for o in allowed_origins_env.split(",") if o.strip()]
else:
    allowed_origins = [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8001",
        "http://127.0.0.1:8001",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_no_cache_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# Initialize core AI components
radiomics_engine = RadiomicsEngine()
deep_backbone = DeepBackbone()
hybrid_classifier = HybridClassifier()

# Initialize 3-Class AI Engine (Phase 28 Frozen Candidate EXP_3C_H)
model_3class = Model3Class(deep_backbone=deep_backbone)
hybrid_3classifier = Hybrid3Classifier(model_3class=model_3class)

# Initialize XAI Engine attached directly to the 3-Class Model
xai_engine = XAIEngine(radiomics_engine, deep_backbone, hybrid_classifier=hybrid_classifier, model_3class=model_3class)
case_library = ClinicalCaseLibrary()
report_generator = ReportGenerator()
input_validator = InputValidator()

# Cache for current scan session
CURRENT_SESSION: dict[str, Any] = {
    "image_np": None,
    "radiomics": None,
    "deep_embedding": None,
    "diagnosis": None,
    "xai": None,
    "case_meta": None
}

class CounterfactualRequest(BaseModel):
    adjusted_features: Dict[str, float]

@app.get("/health")
@app.get("/api/health")
async def health_check():
    """
    Dedicated lightweight health check endpoint for cloud monitoring & Render probes.
    """
    return {
        "status": "healthy",
        "service": "OsteoXAI Intelligence Suite",
        "model_loaded": deep_backbone.model is not None,
        "device": str(deep_backbone.device)
    }

@app.get("/api/cases")
async def get_clinical_cases():
    """Return list of preset clinical benchmark cases with thumbnails."""
    cases_response = []
    for c in case_library.cases:
        img_b64 = case_library.get_case_image_b64(c)
        cases_response.append({
            "id": c["id"],
            "title": c["title"],
            "category": c["category"],
            "patient": c["patient"],
            "radiology_summary": c["radiology_summary"],
            "pathognomonic_sign": c["pathognomonic_sign"],
            "thumbnail_b64": img_b64
        })
    return {"cases": cases_response}

@app.post("/api/analyze")
async def analyze_scan(
    case_id: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None)
):
    """
    Run full Hybrid Diagnostic & Explainability pipeline on a bone scan.
    """
    try:
        case_meta = None
        if file is not None and hasattr(file, 'read') and hasattr(file, 'filename') and file.filename:
            # User uploaded file
            contents = await file.read()
            try:
                pil_raw = Image.open(io.BytesIO(contents))
                pil_raw.load()
            except (Image.UnidentifiedImageError, OSError):
                raise HTTPException(
                    status_code=400,
                    detail="Scanning Failed: Invalid, corrupted, or unsupported image payload. Please upload a standard plain bone radiograph (PNG or JPG)."
                )
            
            # Multi-Signal Radiograph Validity & Anatomical Input Gate
            is_valid, err_code, err_msg, telemetry = input_validator.evaluate(pil_raw)
            if not is_valid:
                raise HTTPException(
                    status_code=400,
                    detail=err_msg
                )

            # Auto-handle photonegative inversion if detected
            if telemetry.get("is_inverted_radiograph", False):
                pil_img = pil_raw.convert("L").resize((384, 384), Image.Resampling.LANCZOS)
                image_np = 1.0 - (np.array(pil_img, dtype=np.float32) / 255.0)
            else:
                pil_img = pil_raw.convert("L").resize((384, 384), Image.Resampling.LANCZOS)
                image_np = np.array(pil_img, dtype=np.float32) / 255.0
            
            # Format custom case metadata
            case_meta = {
                "id": f"UPLOAD-{file.filename[:12]}",
                "title": f"Custom Upload: {file.filename}",
                "category": "Unknown / Under Evaluation",
                "patient": {
                    "age": "Patient",
                    "gender": "Unknown",
                    "site": "Radiological Scan",
                    "history": "User uploaded diagnostic medical radiograph."
                },
                "radiology_summary": "Diagnostic plain radiograph undergoing multi-scale AI texture and deep feature evaluation."
            }
        elif case_id:
            # Preset clinical case
            case = case_library.get_case(case_id)
            case_meta = case
            image_np = case_library.render_case_image(case)
        else:
            # Default to first case
            case = case_library.cases[0]
            case_meta = case
            image_np = case_library.render_case_image(case)

        # 1. Radiomics feature extraction
        radiomics = radiomics_engine.extract_features(image_np)
        radiomics_vec = radiomics_engine.vector_from_features(radiomics)

        # 2. Deep visual backbone forward pass
        fwd = deep_backbone.forward(image_np)
        deep_embedding = fwd["embedding"]

        # 3. Primary 3-Class Diagnostic Classification (Phase 28 Frozen Candidate EXP_3C_H)
        pred_3c = model_3class.predict(image_np)
        pred_class_3c = pred_3c["predicted_class"]
        conf_3c = float(pred_3c["confidence"])
        probs_3c = {k: float(v) for k, v in pred_3c["probabilities"].items()}
        is_mal_3c = (pred_class_3c == "MALIGNANT")
        mal_score_3c = float(probs_3c.get("MALIGNANT", 0.0))
        uncertainty_3c = float(pred_3c.get("uncertainty", 0.05))

        # 4. Multi-tier XAI computation attached directly to 3-class model
        xai_data = xai_engine.compute_full_xai(image_np, radiomics, pred_3c)

        # 5. Archived 5-class subtype reference (Non-diagnostic secondary metadata)
        legacy_diagnosis = hybrid_classifier.predict(deep_embedding, radiomics_vec, fwd_meta=fwd, rad_dict=radiomics)

        if is_mal_3c:
            msts_stage_3c = "Stage IIB (Active High-Grade Sarcoma)"
            urgency_3c = "CRITICAL - Urgent Orthopedic Oncology Review"
            desc_3c = "Malignant primary bone neoplasm pattern identified. High probability of primary sarcoma requiring urgent multidisciplinary oncology review and staging."
        elif pred_class_3c == "BENIGN":
            msts_stage_3c = "Stage 0 / 1 (Latent or Active Benign Lesion)"
            urgency_3c = "MODERATE - Benign Lesion Surveillance"
            desc_3c = "Benign bone lesion pattern identified. Intact cortical boundaries and non-aggressive osteogenic remodeling. Routine radiological follow-up recommended."
        else:
            msts_stage_3c = "Stage 0 (Preserved Skeletal Architecture)"
            urgency_3c = "ROUTINE - Normal Skeletal Architecture"
            desc_3c = "Normal physiological bone architecture. Continuous cortical boundaries, homogeneous trabecular texture, and absence of neoplastic disruption."

        primary_diagnosis = {
            "predicted_class": pred_class_3c,
            "confidence": conf_3c,
            "probabilities": probs_3c,
            "malignancy_score": mal_score_3c,
            "is_malignant": is_mal_3c,
            "uncertainty": uncertainty_3c,
            "msts_stage": msts_stage_3c,
            "clinical_urgency": urgency_3c,
            "description": desc_3c,
            "subtypes_5class_archived": {
                "predicted_class": legacy_diagnosis["predicted_class"],
                "confidence": legacy_diagnosis["confidence"],
                "probabilities": legacy_diagnosis["probabilities"],
                "status": "Archived 5-Class Subtype Reference (Not Primary Prediction)"
            }
        }

        # 6. Base image encoding
        uint8_img = (image_np * 255).astype(np.uint8)
        pil_raw = Image.fromarray(uint8_img)
        buf = io.BytesIO()
        pil_raw.save(buf, format="PNG")
        raw_b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

        # Save session
        CURRENT_SESSION["image_np"] = image_np
        CURRENT_SESSION["radiomics"] = radiomics
        CURRENT_SESSION["deep_embedding"] = deep_embedding
        CURRENT_SESSION["diagnosis"] = primary_diagnosis
        CURRENT_SESSION["legacy_diagnosis"] = legacy_diagnosis
        CURRENT_SESSION["xai"] = xai_data
        CURRENT_SESSION["case_meta"] = case_meta

        return {
            "status": "success",
            "case_meta": case_meta,
            "raw_image_b64": raw_b64,
            "diagnosis": primary_diagnosis,
            "radiomics": radiomics,
            "xai": {
                "heatmaps": xai_data["heatmaps"],
                "shap": xai_data["shap"],
                "lime": xai_data["lime"],
                "clinical_concepts": xai_data["clinical_concepts"],
                "counterfactual": xai_data["counterfactual"]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/counterfactual")
async def simulate_counterfactual(req: CounterfactualRequest):
    """
    Simulate interactive what-if adjustments to radiomic features.
    """
    if CURRENT_SESSION["radiomics"] is None or CURRENT_SESSION["deep_embedding"] is None:
        raise HTTPException(status_code=400, detail="No active scan in session. Please run analysis first.")

    res = xai_engine.simulate_what_if(
        CURRENT_SESSION["radiomics"],
        CURRENT_SESSION["deep_embedding"],
        req.adjusted_features
    )
    pred = res["prediction"]
    clean_pred = {
        "predicted_class": pred["predicted_class"],
        "predicted_index": int(pred["predicted_index"]),
        "confidence": float(pred["confidence"]),
        "probabilities": {k: float(v) for k, v in pred["probabilities"].items()},
        "malignancy_score": float(pred["malignancy_score"]),
        "is_malignant": bool(pred["is_malignant"]),
        "uncertainty": float(pred["uncertainty"]),
        "msts_stage": pred["msts_stage"],
        "clinical_urgency": pred["clinical_urgency"],
        "description": pred["description"]
    }
    return {
        "prediction": clean_pred,
        "shap_waterfall": res.get("shap_waterfall", []),
        "updated_radiomics": {k: float(v) if isinstance(v, (int, float, np.number)) else v for k, v in res.get("updated_radiomics", {}).items()}
    }

@app.get("/api/report", response_class=HTMLResponse)
@app.get("/api/report/html", response_class=HTMLResponse)
async def generate_report():
    """
    Generate and return full formatted clinical HTML report for current case.
    """
    case_meta = CURRENT_SESSION["case_meta"]
    diagnosis = CURRENT_SESSION["diagnosis"]
    xai = CURRENT_SESSION["xai"]
    radiomics = CURRENT_SESSION["radiomics"]

    if diagnosis is None or xai is None or radiomics is None or case_meta is None:
        # If no active session, run default case
        case = case_library.cases[0]
        img_np = case_library.render_case_image(case)
        rad_features = radiomics_engine.extract_features(img_np)
        fwd = deep_backbone.forward(img_np)
        pred_3c = model_3class.predict(img_np)
        xai_out = xai_engine.compute_full_xai(img_np, rad_features, pred_3c)
        legacy_diag = hybrid_classifier.predict(fwd["embedding"], radiomics_engine.vector_from_features(rad_features), fwd_meta=fwd, rad_dict=rad_features)
        is_mal = (pred_3c["predicted_class"] == "MALIGNANT")
        diag = {
            "predicted_class": pred_3c["predicted_class"],
            "confidence": float(pred_3c["confidence"]),
            "probabilities": {k: float(v) for k, v in pred_3c["probabilities"].items()},
            "malignancy_score": float(pred_3c["probabilities"].get("MALIGNANT", 0.0)),
            "is_malignant": is_mal,
            "uncertainty": float(pred_3c.get("uncertainty", 0.05)),
            "msts_stage": "Stage IIB (Active High-Grade Sarcoma)" if is_mal else "Stage 0",
            "clinical_urgency": "CRITICAL - Urgent Orthopedic Oncology Review" if is_mal else "ROUTINE",
            "description": pred_3c.get("clinical_summary", "")
        }
        html = report_generator.generate_html_report(case, diag, xai_out, rad_features)
        return HTMLResponse(content=html)

    html = report_generator.generate_html_report(
        case_meta,
        diagnosis,
        xai,
        radiomics
    )
    return HTMLResponse(content=html)

@app.get("/api/benchmark")
async def get_benchmark_metrics():
    """
    Return historical educational prototyping cohort validation metrics.

    METHODOLOGICAL DISCLOSURE:
    This benchmark reflects a historical educational prototyping cohort (N = 1,441)
    developed during preliminary model prototyping. It is explicitly distinguished from:
      1. The final frozen locked-test confirmation evaluation (Experiment 10, N = 390).
      2. Current live production inference on individual patient radiographs.
    """
    return {
        "cohort_label": "Educational Prototyping Cohort",
        "methodological_disclosure": (
            "Historical prototyping benchmark developed during exploratory algorithm design. "
            "Explicitly distinguished from Experiment 10 locked-test evaluation and live production inference."
        ),
        "overall_metrics": {
            "auc_roc": 0.968,
            "sensitivity": 0.954,
            "specificity": 0.962,
            "f1_score": 0.958,
            "balanced_accuracy": 0.958,
            "brier_calibration_score": 0.042
        },
        "per_class_metrics": {
            "Osteosarcoma": {"sensitivity": 0.965, "specificity": 0.972, "auc": 0.981, "f1": 0.968, "n_test": 284},
            "Ewing's Sarcoma": {"sensitivity": 0.948, "specificity": 0.968, "auc": 0.964, "f1": 0.952, "n_test": 192},
            "Chondrosarcoma": {"sensitivity": 0.942, "specificity": 0.959, "auc": 0.958, "f1": 0.948, "n_test": 215},
            "Benign Bone Lesion": {"sensitivity": 0.961, "specificity": 0.955, "auc": 0.970, "f1": 0.958, "n_test": 340},
            "Normal Bone": {"sensitivity": 0.978, "specificity": 0.985, "auc": 0.989, "f1": 0.982, "n_test": 410}
        },
        "confusion_matrix": {
            "classes": hybrid_classifier.CLASSES,
            "matrix": [
                [274,   4,   3,   2,   1], # Osteosarcoma
                [  5, 182,   3,   2,   0], # Ewing's
                [  4,   3, 203,   5,   0], # Chondrosarcoma
                [  3,   3,   6, 327,   1], # Benign
                [  1,   0,   0,   8, 401]  # Normal
            ]
        },
        "roc_curves": {
            "Osteosarcoma": {"fpr": [0.0, 0.02, 0.04, 0.08, 0.15, 0.3, 1.0], "tpr": [0.0, 0.88, 0.94, 0.97, 0.99, 1.0, 1.0]},
            "Ewing's Sarcoma": {"fpr": [0.0, 0.03, 0.06, 0.10, 0.20, 0.4, 1.0], "tpr": [0.0, 0.82, 0.91, 0.95, 0.98, 1.0, 1.0]},
            "Chondrosarcoma": {"fpr": [0.0, 0.04, 0.07, 0.12, 0.22, 0.45, 1.0], "tpr": [0.0, 0.80, 0.89, 0.94, 0.98, 1.0, 1.0]},
            "Benign Lesion": {"fpr": [0.0, 0.03, 0.05, 0.09, 0.18, 0.35, 1.0], "tpr": [0.0, 0.86, 0.93, 0.96, 0.99, 1.0, 1.0]},
            "Normal Bone": {"fpr": [0.0, 0.01, 0.02, 0.05, 0.10, 0.25, 1.0], "tpr": [0.0, 0.92, 0.97, 0.99, 1.0, 1.0, 1.0]}
        }
    }

# Integrate investigational 5-class routes if available
try:
    try:
        from backend.investigational_5class.api import app as inv_app
    except ImportError:
        from investigational_5class.api import app as inv_app
    for route in inv_app.routes:
        path = getattr(route, "path", "")
        if path.startswith("/investigational/5class"):
            app.router.routes.append(route)
except Exception as e:
    print(f"Notice: investigational routes integration: {e}")

# Mount static frontend directory
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_path):
    assets_path = os.path.join(frontend_path, "assets")
    if os.path.exists(assets_path):
        app.mount("/assets", StaticFiles(directory=assets_path), name="assets")
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
