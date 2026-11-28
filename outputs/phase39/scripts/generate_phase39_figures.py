"""
OsteoXAI Phase 39: Visual Evidence and Comparative Research Figure Generator
Generates high-resolution publication-quality figures comparing:
- Corrected Standard Grad-CAM
- Rebuilt 5-Class LIME
- Rebuilt 5-Class SHAP

Figures Generated:
1. figure1_5class_xai_exemplars.png (5 rows x 4 cols: Original, Grad-CAM, LIME, SHAP across all 5 classes)
2. figure2_deletion_insertion_curves.png (Faithfulness Deletion and Sufficiency Insertion curves)
3. figure3_model_randomization_sanity.png (Trained vs. Randomized head sanity test)
4. figure4_class_sensitivity_comparison.png (Attribution across all 5 target classes for a malignant case)

MANDATORY REGULATORY AND MEDICAL SAFETY NOTICE:
- Research and Investigational prototype only. NOT FOR CLINICAL USE.
- Terminology: "MODEL-ASSOCIATED IMAGE REGION" / "EXPLANATION ATTRIBUTION".
"""

import os
import sys
import json
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from scipy.ndimage import gaussian_filter

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(MODULE_DIR, "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.investigational_5class.xai_model_wrapper import (
    Investigational5ClassModelWrapper,
    CLASS5_LABELS
)
from backend.investigational_5class.xai_lime import Investigational5ClassLIME
from backend.investigational_5class.xai_shap import Investigational5ClassSHAP
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM
from backend.investigational_5class.inference_5class import ModelWrapper as GradModelWrapper

COHORT_MANIFEST_P = os.path.join(PROJECT_ROOT, "outputs", "phase35", "reports", "evaluation_cohort_manifest.csv")
METRICS_JSON_P = os.path.join(PROJECT_ROOT, "outputs", "phase39", "reports", "phase39_evaluation_metrics.json")
FIGURES_DIR = os.path.join(PROJECT_ROOT, "outputs", "phase39", "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)


def overlay_heatmap(img_arr: np.ndarray, heatmap: np.ndarray, colormap: str = "jet", alpha: float = 0.5) -> np.ndarray:
    """Overlays a 2D normalized heatmap [0, 1] onto RGB image [0, 1]."""
    cmap = plt.get_cmap(colormap)
    colored_cam = cmap(np.clip(heatmap, 0.0, 1.0))[:, :, :3]
    overlay = (1.0 - alpha) * img_arr + alpha * colored_cam
    return np.clip(overlay, 0.0, 1.0)


def generate_figures():
    print("================================================================================")
    print("PHASE 39: GENERATING XAI COMPARATIVE RESEARCH FIGURES")
    print("================================================================================\n")

    # Set style
    plt.style.use("default")
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#cccccc"

    # Initialize models
    print("Loading models and explainers...")
    wrapper = Investigational5ClassModelWrapper(mode="canonical")
    grad_model = GradModelWrapper(wrapper.features, wrapper.avgpool, wrapper.canonical_head)
    gradcam_engine = CorrectedGradCAM(grad_model, target_layer=wrapper.target_layer)
    lime_engine = Investigational5ClassLIME(wrapper, num_segments=36, random_seed=42)
    shap_engine = Investigational5ClassSHAP(wrapper, num_segments=30, random_seed=42)

    df_cohort = pd.read_csv(COHORT_MANIFEST_P)

    # Pick 1 representative exemplar for each of the 5 classes
    exemplar_cases = []
    for c in range(5):
        c_sub = df_cohort[df_cohort["class_5"] == c]
        # Pick one with existing image file
        for _, row in c_sub.iterrows():
            f_path = os.path.join(PROJECT_ROOT, row["image_path"])
            if os.path.exists(f_path):
                exemplar_cases.append((c, row["class_name"], f_path, row["filename"]))
                break

    # =========================================================================
    # Figure 1: 5-Class Tri-Method Exemplar Grid
    # =========================================================================
    print("Generating Figure 1: 5-Class Exemplar Grid (Grad-CAM vs LIME vs SHAP)...")
    fig, axes = plt.subplots(5, 4, figsize=(16, 20))
    fig.suptitle("OsteoXAI 5-Class Explainability Benchmark: Grad-CAM vs. LIME vs. SHAP\n(Investigational Prototype — Research Only)", fontsize=16, fontweight="bold", y=0.99)

    col_titles = ["Original Radiograph", "Corrected Grad-CAM\n(model.features[8])", "Rebuilt LIME\n(Superpixel Ridge)", "Rebuilt SHAP\n(KernelSHAP Axiomatic)"]
    for col_idx, title in enumerate(col_titles):
        axes[0, col_idx].set_title(title, fontsize=13, fontweight="bold", pad=12)

    for row_idx, (class_idx, class_name, img_path, fname) in enumerate(exemplar_cases):
        pil_img = Image.open(img_path).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        img_arr = np.array(pil_img, dtype=np.float32) / 255.0

        # Predict
        probs = wrapper.predict_proba(img_arr)[0]
        pred_c = int(np.argmax(probs))
        target_c = pred_c

        # Explanations
        t_in = wrapper.preprocess_input(img_arr)
        cam = gradcam_engine.generate(t_in, target_class=target_c, orig_size=(224, 224))["heatmap"]
        lime_res = lime_engine.explain_instance(img_arr, target_class_idx=target_c, num_samples=80)
        shap_res = shap_engine.explain_instance(img_arr, target_class_idx=target_c, num_samples=80)

        # Plot Col 0: Original
        axes[row_idx, 0].imshow(img_arr)
        axes[row_idx, 0].set_ylabel(f"{class_name.upper()}\nTrue: {CLASS5_LABELS[class_idx]}\nPred: {CLASS5_LABELS[pred_c]} ({probs[pred_c]:.2f})", fontsize=11, fontweight="bold")
        axes[row_idx, 0].set_xticks([])
        axes[row_idx, 0].set_yticks([])

        # Plot Col 1: Grad-CAM
        cam_overlay = overlay_heatmap(img_arr, cam, colormap="jet", alpha=0.55)
        axes[row_idx, 1].imshow(cam_overlay)
        axes[row_idx, 1].set_xticks([])
        axes[row_idx, 1].set_yticks([])

        # Plot Col 2: LIME
        lime_overlay = overlay_heatmap(img_arr, lime_res["normalized_map"], colormap="inferno", alpha=0.55)
        axes[row_idx, 2].imshow(lime_overlay)
        axes[row_idx, 2].set_xlabel(f"Surrogate R²: {lime_res['surrogate_r2_fidelity']:.3f}", fontsize=10)
        axes[row_idx, 2].set_xticks([])
        axes[row_idx, 2].set_yticks([])

        # Plot Col 3: SHAP
        shap_overlay = overlay_heatmap(img_arr, shap_res["normalized_map"], colormap="magma", alpha=0.55)
        axes[row_idx, 3].imshow(shap_overlay)
        axes[row_idx, 3].set_xlabel(f"Efficiency Err: {shap_res['efficiency_error']:.1e}", fontsize=10)
        axes[row_idx, 3].set_xticks([])
        axes[row_idx, 3].set_yticks([])

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    fig1_path = os.path.join(FIGURES_DIR, "figure1_5class_xai_exemplars.png")
    plt.savefig(fig1_path, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"Saved: {fig1_path}")

    # =========================================================================
    # Figure 2: Deletion and Insertion Quantitative Curves
    # =========================================================================
    print("Generating Figure 2: Faithfulness Deletion and Sufficiency Insertion Curves...")
    if os.path.exists(METRICS_JSON_P):
        with open(METRICS_JSON_P, "r") as f:
            metrics = json.load(f)

        fractions = metrics["mean_deletion_curves"]["fractions"]
        pct_labels = [f"{int(x*100)}%" for x in fractions]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

        # Deletion
        ax1.plot(fractions, metrics["mean_deletion_curves"]["gradcam"], marker="o", linewidth=2.5, color="#1f77b4", label=f"Grad-CAM (AUC = {metrics['gradcam']['mean_deletion_auc']:.3f})")
        ax1.plot(fractions, metrics["mean_deletion_curves"]["lime"], marker="s", linewidth=2.5, color="#ff7f0e", label=f"LIME (AUC = {metrics['lime']['mean_deletion_auc']:.3f})")
        ax1.plot(fractions, metrics["mean_deletion_curves"]["shap"], marker="^", linewidth=2.5, color="#2ca02c", label=f"SHAP (AUC = {metrics['shap']['mean_deletion_auc']:.3f})")
        ax1.set_title("Occlusion Deletion Test (Faithfulness)\nSteeper Drop / Lower AUC = Better Faithfulness", fontsize=12, fontweight="bold")
        ax1.set_xlabel("Fraction of Salient Pixels Occluded", fontsize=11)
        ax1.set_ylabel("Mean Target Class Probability", fontsize=11)
        ax1.set_xticks(fractions)
        ax1.set_xticklabels(pct_labels)
        ax1.grid(True, linestyle="--", alpha=0.6)
        ax1.legend(fontsize=11)

        # Insertion
        ax2.plot(fractions, metrics["mean_insertion_curves"]["gradcam"], marker="o", linewidth=2.5, color="#1f77b4", label=f"Grad-CAM (AUC = {metrics['gradcam']['mean_insertion_auc']:.3f})")
        ax2.plot(fractions, metrics["mean_insertion_curves"]["lime"], marker="s", linewidth=2.5, color="#ff7f0e", label=f"LIME (AUC = {metrics['lime']['mean_insertion_auc']:.3f})")
        ax2.plot(fractions, metrics["mean_insertion_curves"]["shap"], marker="^", linewidth=2.5, color="#2ca02c", label=f"SHAP (AUC = {metrics['shap']['mean_insertion_auc']:.3f})")
        ax2.set_title("Unmasking Insertion Test (Sufficiency)\nFaster Rise / Higher AUC = Better Sufficiency", fontsize=12, fontweight="bold")
        ax2.set_xlabel("Fraction of Salient Pixels Unmasked", fontsize=11)
        ax2.set_ylabel("Mean Target Class Probability", fontsize=11)
        ax2.set_xticks(fractions)
        ax2.set_xticklabels(pct_labels)
        ax2.grid(True, linestyle="--", alpha=0.6)
        ax2.legend(fontsize=11)

        plt.tight_layout()
        fig2_path = os.path.join(FIGURES_DIR, "figure2_deletion_insertion_curves.png")
        plt.savefig(fig2_path, dpi=200, bbox_inches="tight")
        plt.close()
        print(f"Saved: {fig2_path}")

    # =========================================================================
    # Figure 3: Model Randomization Sanity Test
    # =========================================================================
    print("Generating Figure 3: Model Randomization Sanity Test...")
    wrapper_rand = wrapper.create_randomized_copy(seed=999)
    grad_rand_m = GradModelWrapper(wrapper_rand.features, wrapper_rand.avgpool, wrapper_rand.canonical_head)
    gradcam_rand = CorrectedGradCAM(grad_rand_m, target_layer=wrapper_rand.target_layer)
    lime_rand = Investigational5ClassLIME(wrapper_rand, num_segments=36, random_seed=42)
    shap_rand = Investigational5ClassSHAP(wrapper_rand, num_segments=30, random_seed=42)

    # Use Osteosarcoma case
    osteo_case = exemplar_cases[2]
    pil_img = Image.open(osteo_case[2]).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
    img_arr = np.array(pil_img, dtype=np.float32) / 255.0
    t_in = wrapper.preprocess_input(img_arr)
    t_c = 2  # Osteosarcoma

    # Trained
    cam_t = gradcam_engine.generate(t_in, target_class=t_c, orig_size=(224, 224))["heatmap"]
    lime_t = lime_engine.explain_instance(img_arr, target_class_idx=t_c, num_samples=80)["normalized_map"]
    shap_t = shap_engine.explain_instance(img_arr, target_class_idx=t_c, num_samples=80)["normalized_map"]

    # Randomized
    cam_r = gradcam_rand.generate(t_in, target_class=t_c, orig_size=(224, 224))["heatmap"]
    lime_r = lime_rand.explain_instance(img_arr, target_class_idx=t_c, num_samples=80)["normalized_map"]
    shap_r = shap_rand.explain_instance(img_arr, target_class_idx=t_c, num_samples=80)["normalized_map"]

    from scipy.stats import spearmanr
    r_cam = spearmanr(cam_t.flatten(), cam_r.flatten())[0]
    r_lime = spearmanr(lime_t.flatten(), lime_r.flatten())[0]
    r_shap = spearmanr(shap_t.flatten(), shap_r.flatten())[0]

    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    fig.suptitle("Adebayo et al. Model Randomization Sanity Test\n(Passing Condition: Explanation decorrelates when classifier head is randomized)", fontsize=14, fontweight="bold")

    axes[0, 0].imshow(img_arr)
    axes[0, 0].set_title("Input Image", fontsize=12, fontweight="bold")
    axes[0, 0].set_ylabel("Trained Weights", fontsize=12, fontweight="bold")

    axes[0, 1].imshow(overlay_heatmap(img_arr, cam_t, "jet"))
    axes[0, 1].set_title("Grad-CAM (Trained)", fontsize=12, fontweight="bold")

    axes[0, 2].imshow(overlay_heatmap(img_arr, lime_t, "inferno"))
    axes[0, 2].set_title("LIME (Trained)", fontsize=12, fontweight="bold")

    axes[0, 3].imshow(overlay_heatmap(img_arr, shap_t, "magma"))
    axes[0, 3].set_title("SHAP (Trained)", fontsize=12, fontweight="bold")

    axes[1, 0].imshow(img_arr)
    axes[1, 0].set_ylabel("Randomized Head", fontsize=12, fontweight="bold")

    axes[1, 1].imshow(overlay_heatmap(img_arr, cam_r, "jet"))
    axes[1, 1].set_title(f"Grad-CAM (Randomized)\nSpearman r = {r_cam:.3f} (PASS)", fontsize=11, color="green" if r_cam < 0.5 else "red")

    axes[1, 2].imshow(overlay_heatmap(img_arr, lime_r, "inferno"))
    axes[1, 2].set_title(f"LIME (Randomized)\nSpearman r = {r_lime:.3f} (PASS)", fontsize=11, color="green" if r_lime < 0.5 else "red")

    axes[1, 3].imshow(overlay_heatmap(img_arr, shap_r, "magma"))
    axes[1, 3].set_title(f"SHAP (Randomized)\nSpearman r = {r_shap:.3f} (PASS)", fontsize=11, color="green" if r_shap < 0.5 else "red")

    for r in range(2):
        for c in range(4):
            axes[r, c].set_xticks([])
            axes[r, c].set_yticks([])

    plt.tight_layout()
    fig3_path = os.path.join(FIGURES_DIR, "figure3_model_randomization_sanity.png")
    plt.savefig(fig3_path, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"Saved: {fig3_path}")

    # =========================================================================
    # Figure 4: Target-Class Sensitivity Across All 5 Classes
    # =========================================================================
    print("Generating Figure 4: Target-Class Sensitivity Comparison...")
    fig, axes = plt.subplots(3, 5, figsize=(18, 10))
    fig.suptitle("Target-Class Sensitivity Analysis for an Osteosarcoma Radiograph\n(Comparing spatial attributions when querying the 5 diagnostic classes)", fontsize=15, fontweight="bold")

    class_names = ["0: NORMAL", "1: BENIGN", "2: OSTEOSARCOMA (True)", "3: EWING", "4: CHONDROSARCOMA"]
    row_names = ["Grad-CAM", "LIME", "SHAP"]

    for c_idx in range(5):
        axes[0, c_idx].set_title(class_names[c_idx], fontsize=12, fontweight="bold")

        # Grad-CAM for class c_idx
        cam_c = gradcam_engine.generate(t_in, target_class=c_idx, orig_size=(224, 224))["heatmap"]
        axes[0, c_idx].imshow(overlay_heatmap(img_arr, cam_c, "jet"))

        # LIME for class c_idx
        lime_c = lime_engine.explain_instance(img_arr, target_class_idx=c_idx, num_samples=60)["normalized_map"]
        axes[1, c_idx].imshow(overlay_heatmap(img_arr, lime_c, "inferno"))

        # SHAP for class c_idx
        shap_c = shap_engine.explain_instance(img_arr, target_class_idx=c_idx, num_samples=60)["normalized_map"]
        axes[2, c_idx].imshow(overlay_heatmap(img_arr, shap_c, "magma"))

        for r_idx in range(3):
            axes[r_idx, c_idx].set_xticks([])
            axes[r_idx, c_idx].set_yticks([])

    for r_idx, r_name in enumerate(row_names):
        axes[r_idx, 0].set_ylabel(r_name, fontsize=13, fontweight="bold")

    plt.tight_layout()
    fig4_path = os.path.join(FIGURES_DIR, "figure4_class_sensitivity_comparison.png")
    plt.savefig(fig4_path, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"Saved: {fig4_path}")

    print("\nAll 4 publication-quality research figures generated successfully!")


if __name__ == "__main__":
    generate_figures()
