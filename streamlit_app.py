"""
OsteoXAI - Explainable AI Bone Tumor Diagnosis Suite (Streamlit Application)
Dataset: BTXRD | CNN Backbone: EfficientNet-B0 (features[8]) | XAI: Native Grad-CAM++
Task: Binary & Subtype Bone Tumor Classification with Faithful Spatial Explainability.
"""

import os
import sys
import numpy as np
import streamlit as st
from PIL import Image

# Ensure backend modules can be imported
backend_dir = os.path.join(os.path.dirname(__file__), "backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

try:
    from backend.preprocessing import letterbox_image
    from backend.clinical_cases import ClinicalCaseLibrary
    from backend.deep_backbone import DeepBackbone
    from backend.gradcam_pp import GradCAMPlusPlus
    from backend.hybrid_classifier import HybridClassifier
    from backend.radiomics_engine import RadiomicsEngine
    from backend.xai_engine import XAIEngine
except ImportError:
    from preprocessing import letterbox_image
    from clinical_cases import ClinicalCaseLibrary
    from deep_backbone import DeepBackbone
    from gradcam_pp import GradCAMPlusPlus
    from hybrid_classifier import HybridClassifier
    from radiomics_engine import RadiomicsEngine
    from xai_engine import XAIEngine

# Page Configuration
st.set_page_config(
    page_title="OsteoXAI - Bone Tumor Diagnosis & Grad-CAM++",
    page_icon="🦴",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern medical UI styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 1.8rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        margin: 0;
        color: #38bdf8;
    }
    .main-header p {
        font-size: 1.05rem;
        color: #94a3b8;
        margin-top: 0.4rem;
        margin-bottom: 0;
    }
    .tumor-badge-alert {
        background-color: #fee2e2;
        border: 1px solid #ef4444;
        color: #991b1b;
        padding: 1rem;
        border-radius: 8px;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    .normal-badge-alert {
        background-color: #dcfce7;
        border: 1px solid #22c55e;
        color: #166534;
        padding: 1rem;
        border-radius: 8px;
        font-weight: 600;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_system_engines():
    """Load core AI engines with calibrated multi-scale Grad-CAM++ configurations"""
    library = ClinicalCaseLibrary()
    deep_bb = DeepBackbone()
    rad_eng = RadiomicsEngine()
    clf = HybridClassifier()
    xai = XAIEngine(rad_eng, deep_bb, clf)
    return library, deep_bb, rad_eng, clf, xai

library, deep_bb, rad_eng, clf, xai_eng = get_system_engines()

# Header Banner
st.markdown("""
<div class="main-header">
    <h1>🦴 OsteoXAI Diagnostic Suite</h1>
    <p>Explainable Deep Neural Backbone for Bone Tumor Classification (BTXRD) • <b>Multi-Scale High-Resolution Grad-CAM++</b></p>
</div>
""", unsafe_allow_html=True)

# Sidebar Controls
st.sidebar.header("🔬 Diagnostic Inputs & Controls")

input_mode = st.sidebar.radio(
    "Select Input Source:",
    ["Clinical Benchmark Presets", "Upload Custom Radiograph"],
    index=0
)

if input_mode == "Clinical Benchmark Presets":
    case_titles = [f"{c['id']} - {c['title']}" for c in library.cases]
    selected_idx = st.sidebar.selectbox("Select Clinical Benchmark Case:", range(len(case_titles)), format_func=lambda i: case_titles[i])
    selected_idx = int(selected_idx) if selected_idx is not None else 0
    selected_case = library.cases[selected_idx]
    active_image_np = library.render_case_image(selected_case)
    active_case_meta = selected_case
    
    case_gt = selected_case.get('category', 'N/A') if isinstance(selected_case, dict) else 'N/A'
    sel_pat = selected_case.get('patient', {}) if isinstance(selected_case, dict) else {}
    case_site = sel_pat.get('site', 'Bone') if isinstance(sel_pat, dict) else str(sel_pat)
    st.sidebar.markdown(f"**Ground Truth:** `{case_gt}`")
    st.sidebar.markdown(f"**Anatomical Site:** {case_site}")
else:
    uploaded_file = st.sidebar.file_uploader("Upload Plain Radiograph (X-Ray)", type=["png", "jpg", "jpeg", "bmp", "tif", "tiff"])
    if uploaded_file is None:
        st.info("👈 Please select a preset clinical case or upload an X-ray image in the sidebar.")
        st.stop()

    pil_img = Image.open(uploaded_file)
    active_image_np, _ = letterbox_image(pil_img, target_size=224)
    active_case_meta = {
        "id": f"UPLOAD-{uploaded_file.name[:10]}",
        "title": f"Custom Upload ({uploaded_file.name})",
        "category": "Unknown / Under Evaluation",
        "patient": {
            "age": "Patient",
            "gender": "Unknown",
            "site": "Radiological Scan",
            "presentation": "Uploaded Plain Radiograph"
        },
        "radiology_summary": "User uploaded diagnostic musculoskeletal radiograph undergoing multi-tier XAI evaluation.",
        "pathognomonic_sign": "Diagnostic evaluation in progress"
    }

# Visualization Settings
st.sidebar.subheader("🎨 Explainability Settings")
selected_cmap = st.sidebar.selectbox("Heatmap Colormap:", ["jet", "inferno", "turbo", "magma", "viridis"], index=0) or "jet"
alpha_slider = st.sidebar.slider("Overlay Blend Opacity:", min_value=0.1, max_value=0.9, value=0.55, step=0.05)
target_class_mode = st.sidebar.selectbox(
    "Grad-CAM++ Target Diagnostic Logit:",
    [
        "Auto: Predicted Diagnosis (Recommended)",
        "Osteosarcoma (Class 0)",
        "Ewing's Sarcoma (Class 1)",
        "Chondrosarcoma (Class 2)",
        "Benign Bone Lesion (Class 3)",
        "Normal Bone (Class 4)"
    ],
    index=0
)

# Run Inference & Feature Extraction
with st.spinner("Executing EfficientNet-B0 forward pass and computing Multi-Scale Grad-CAM++ gradients..."):
    # 1. Radiomics & Hybrid Classification
    rad_feats = rad_eng.extract_features(active_image_np)
    rad_vec = rad_eng.vector_from_features(rad_feats)
    fwd_data = deep_bb.forward(active_image_np)
    pred_res = clf.predict(fwd_data["embedding"], rad_vec, fwd_meta=fwd_data, rad_dict=rad_feats)

    # 2. Target class index
    target_mode = str(target_class_mode or "")
    if "Osteosarcoma" in target_mode:
        target_idx = 0
    elif "Ewing's" in target_mode:
        target_idx = 1
    elif "Chondrosarcoma" in target_mode:
        target_idx = 2
    elif "Benign" in target_mode:
        target_idx = 3
    elif "Normal" in target_mode:
        target_idx = 4
    else:
        target_idx = pred_res["predicted_index"]

    # 3. Multi-Scale Grad-CAM++ and Saliency
    cam_data = deep_bb.compute_saliency_and_cam(active_image_np, class_idx=target_idx)
    cam_pp = cam_data["grad_cam_pp"]
    saliency = cam_data["saliency"]

    # 4. Create Overlays
    overlay_pp = GradCAMPlusPlus.create_overlay(active_image_np, cam_pp, colormap=selected_cmap, alpha=alpha_slider)
    overlay_sal = GradCAMPlusPlus.create_overlay(active_image_np, saliency, colormap='hot', alpha=alpha_slider)

# Diagnostic Summary Banner
is_tumor = pred_res["predicted_class"] != "Normal Bone"
pred_class = pred_res["predicted_class"]
conf = pred_res["confidence"]
tumor_prob = 1.0 - pred_res["probabilities"].get("Normal Bone", 0.0)

if is_tumor:
    st.markdown(f"""
    <div class="tumor-badge-alert">
        🚨 <b>BONE LESION / TUMOR DETECTED:</b> {pred_class} (Model Confidence: {conf*100:.1f}%) &nbsp;|&nbsp; 
        <b>Tumor Probability:</b> {tumor_prob*100:.1f}% &nbsp;|&nbsp; 
        <b>Clinical Urgency:</b> {pred_res['clinical_urgency']}
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
    <div class="normal-badge-alert">
        🟢 <b>NO NEOPLASTIC PROCESS IDENTIFIED:</b> {pred_class} (Confidence: {conf*100:.1f}%) &nbsp;|&nbsp; 
        <b>Tumor Probability:</b> {tumor_prob*100:.1f}% &nbsp;|&nbsp; 
        <b>Assessment:</b> Physiological bone architecture without focal osteolysis or cortical breakthrough.
    </div>
    """, unsafe_allow_html=True)

# Main Multi-Panel Visual Explainability
st.subheader("🔍 Primary Explainability & Grad-CAM++ Visualization")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("##### 1. Original X-Ray")
    pat_info = active_case_meta.get("patient", {}) if isinstance(active_case_meta, dict) else {}
    if isinstance(pat_info, dict):
        pat_age = pat_info.get('age', 'N/A')
        pat_gender = pat_info.get('gender', '')
        pat_site = pat_info.get('site', 'Musculoskeletal')
    else:
        pat_age = "N/A"
        pat_gender = str(pat_info) if pat_info else ""
        pat_site = "Musculoskeletal"
    st.image(active_image_np, caption=f"Patient: {pat_age} yo {pat_gender}".strip(), clamp=True)
    st.caption(f"**Site:** {pat_site}")

with col2:
    st.markdown("##### 2. Grad-CAM++ Heatmap")
    colored_cam = GradCAMPlusPlus.colorize_heatmap(cam_pp, colormap=selected_cmap)
    st.image(colored_cam, caption=f"Multi-Scale Fusion ({selected_cmap.upper()})")
    st.caption("Higher-order gradient weighted class activation map")

with col3:
    st.markdown("##### 3. Spatially Aligned Overlay")
    st.image(overlay_pp, caption=f"Alpha: {alpha_slider} | Colormap: {selected_cmap}")
    peak_val = float(np.max(cam_pp)) if cam_pp.size > 0 else 0.0
    if peak_val > 0.05:
        cy, cx = np.unravel_index(np.argmax(cam_pp), cam_pp.shape)
        st.caption(f"**Peak Lesion Focus:** (X: {cx}, Y: {cy})")
    else:
        st.caption("**Peak Lesion Focus:** Quiescent baseline (No tumor hotspot)")

with col4:
    st.markdown("##### 4. Gradient Saliency")
    st.image(overlay_sal, caption="High-Res Input Gradient dY/dX")
    st.caption("Fine-grained trabecular and cortical edge sensitivity")

st.markdown("---")

# Quantitative Diagnostics & Verification Tabs
tab_diag, tab_metrics, tab_concepts, tab_report = st.tabs([
    "📊 Quantitative Diagnostic Verification",
    "📈 Probability Distribution & Staging",
    "🩺 Musculoskeletal (MSK) Clinical Translation",
    "📋 Clinical Summary & Case Notes"
])

with tab_diag:
    st.markdown("### 🔬 Localization Fidelity & Artifact-Free Diagnostics")
    
    H, W = cam_pp.shape[:2]
    border_px = int(0.08 * min(H, W))
    border_mask = np.zeros((H, W), dtype=bool)
    border_mask[:border_px, :] = True
    border_mask[-border_px:, :] = True
    border_mask[:, :border_px] = True
    border_mask[:, -border_px:] = True
    
    border_leak = float(np.mean(cam_pp[border_mask])) if np.sum(border_mask) > 0 else 0.0
    center_energy = float(np.mean(cam_pp[~border_mask])) if np.sum(~border_mask) > 0 else 0.0
    contrast_ratio = center_energy / (border_leak + 1e-6)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Target Layer Channels", "1,280", "features[8] (Conv2dNorm)")
    m2.metric("Peak CAM Value", f"{np.max(cam_pp):.3f}", "Quiescent" if np.max(cam_pp) < 0.05 else "Active Hotspot")
    m3.metric("Border Leakage", f"{border_leak:.4f}", "-0.00" if border_leak < 0.1 else "+Artifact", delta_color="inverse")
    m4.metric("Lesion Contrast Ratio", f"{contrast_ratio:.2f}x", "High Focus" if contrast_ratio > 1.2 else "Uniform")

    st.markdown(r"""
    > **Technical Verification:**
    > - **Calibrated Attribution:** Grad-CAM++ computes exact analytical higher-order derivatives ($g^2 / [2g^2 + \sum A \cdot g^3]$) hooked into `BoneTumorEfficientNetB0.features[8]`.
    > - **Two-Tier Gating:** Normal radiographs are gated via validation threshold ($\tau^* = 0.470$), returning quiescent zero-hotspots rather than false positive tumor boundaries.
    > - **Aspect-Preserving Mapping:** Inverse letterbox coordinate unpadding maps heatmaps back to the native radiograph resolution without aspect distortion.
    """)

with tab_metrics:
    st.markdown("### 📈 Multi-Class Probabilities & MSTS Surgical Staging")
    probs = pred_res["probabilities"]
    
    p_cols = st.columns(len(probs))
    for i, (cls_name, prob_val) in enumerate(probs.items()):
        with p_cols[i]:
            st.metric(cls_name, f"{prob_val*100:.1f}%")

    st.markdown(f"""
    - **MSTS Stage:** `{pred_res['msts_stage']}`
    - **Clinical Urgency:** `{pred_res['clinical_urgency']}`
    - **Uncertainty Score:** `{pred_res['uncertainty']:.3f}` (Normalized Shannon Entropy)
    - **Pathological Description:** {pred_res['description']}
    """)

with tab_concepts:
    st.markdown("### 🩺 Semantic MSK Radiologist Concepts")
    concepts = xai_eng._translate_clinical_concepts(rad_feats, pred_res) if hasattr(xai_eng, "_translate_clinical_concepts") else {}
    if not isinstance(concepts, dict):
        concepts = {}

    def _get_concept_info(c_key, def_status, def_find):
        item = concepts.get(c_key, {})
        if isinstance(item, dict):
            return item.get('status', def_status), item.get('finding', def_find)
        elif isinstance(item, str):
            return item, def_find
        return def_status, def_find

    c1, c2 = st.columns(2)
    with c1:
        c_status, c_find = _get_concept_info('cortical_integrity', 'Intact', 'Continuous cortical boundary.')
        st.markdown(f"**Cortical Integrity:** `{c_status}`")
        st.caption(c_find)
        
        p_status, p_find = _get_concept_info('periosteal_reaction', 'Non-Aggressive', 'Smooth periosteal contour.')
        st.markdown(f"**Periosteal Reaction:** `{p_status}`")
        st.caption(p_find)

    with c2:
        m_status, m_find = _get_concept_info('matrix_mineralization', 'Physiological', 'Uniform bone matrix density.')
        st.markdown(f"**Tumor Matrix Mineralization:** `{m_status}`")
        st.caption(m_find)
        
        z_status, z_find = _get_concept_info('zone_of_transition', 'Narrow / Geographic', 'Normal anatomic demarcation.')
        st.markdown(f"**Zone of Transition (Lodwick):** `{z_status}`")
        st.caption(z_find)

with tab_report:
    st.markdown("### 📋 Clinical Case Overview & Findings")
    case_meta = active_case_meta if isinstance(active_case_meta, dict) else {}
    st.markdown(f"**Case Title:** {case_meta.get('title', 'Custom Radiograph Analysis')}")
    pat = case_meta.get('patient', {})
    if isinstance(pat, dict):
        pat_history = (
            pat.get('history')
            or pat.get('clinical_history')
            or f"Age: {pat.get('age', 'N/A')}, Gender: {pat.get('gender', 'N/A')}, Presentation: {pat.get('presentation', 'Clinical radiograph submitted for diagnostic evaluation')}"
        )
        histology_text = pat.get('histology')
    elif isinstance(pat, str) and pat.strip():
        pat_history = pat
        histology_text = None
    else:
        pat_history = "Clinical radiograph submitted for diagnostic evaluation"
        histology_text = None

    st.markdown(f"**Patient History:** {pat_history}")
    st.markdown(f"**Radiological Summary:** {case_meta.get('radiology_summary', 'Quantitative radiomics and deep convolutional feature analysis extracted from uploaded image.')}")
    st.markdown(f"**Pathognomonic Finding:** `{case_meta.get('pathognomonic_sign', pred_res.get('description', 'N/A'))}`")
    if histology_text:
        st.markdown(f"**Histopathology Confirmation:** {histology_text}")
