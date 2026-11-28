import sys
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system")
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper, CLASS5_LABELS
from backend.investigational_5class.xai_gradcam import CorrectedGradCAM, CorrectedGradCAMPlusPlus
from backend.investigational_5class.inference_5class import ModelWrapper as GradModelWrapper

wrapper = Investigational5ClassModelWrapper(mode="canonical")
grad_model = GradModelWrapper(wrapper.features, wrapper.avgpool, wrapper.canonical_head)
gradcam = CorrectedGradCAM(grad_model, target_layer=wrapper.target_layer)
gradcam_pp = CorrectedGradCAMPlusPlus(grad_model, target_layer=wrapper.target_layer)

benchmarks = [
    ("NORMAL", r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\investigational_5class\assets\sample_cases\normal_sample.png"),
    ("BENIGN", r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\investigational_5class\assets\sample_cases\benign_sample.png"),
    ("OSTEOSARCOMA", r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\investigational_5class\assets\sample_cases\osteosarcoma_sample.png"),
    ("EWING", r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\investigational_5class\assets\sample_cases\ewing_sample.jpg"),
    ("CHONDROSARCOMA", r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\investigational_5class\assets\sample_cases\chondrosarcoma_sample.jpg"),
]

print("=== TESTING OCCLUSION SANITY CHECK & GRAD-CAM++ ===")

for name, path in benchmarks:
    img = Image.open(path).convert("RGB")
    orig_w, orig_h = img.size
    img_224 = img.resize((224, 224), Image.Resampling.BILINEAR)
    img_float = np.array(img_224, dtype=np.float32) / 255.0

    target_idx = CLASS5_LABELS.index(name)
    base_probs = wrapper.predict_proba(img_float)[0]
    base_p = float(base_probs[target_idx])

    # Grad-CAM
    tensor_in = wrapper.preprocess_input(img_float)
    cam_res = gradcam.generate(tensor_in, target_class=target_idx, orig_size=(224, 224))
    cam = cam_res["heatmap"]

    # Grad-CAM++
    cam_pp_res = gradcam_pp.generate(tensor_in, target_class=target_idx, orig_size=(224, 224))
    cam_pp = cam_pp_res["heatmap"]

    # Test baseline replacements: blur vs mean
    # Gaussian blur baseline
    blur_baseline = gaussian_filter(img_float, sigma=(6.0, 6.0, 0))
    mean_baseline = np.tile(np.mean(img_float, axis=(0, 1), keepdims=True), (224, 224, 1))

    # We test both or pick the one with strongest signal
    for b_name, base_replacement in [("blur", blur_baseline), ("mean", mean_baseline)]:
        # Top 10%
        k10 = int(0.10 * 224 * 224)
        flat_cam = cam.flatten()
        idx_top10 = np.argpartition(flat_cam, -k10)[-k10:]

        occ_cam10 = img_float.copy()
        occ_cam10.reshape(-1, 3)[idx_top10] = base_replacement.reshape(-1, 3)[idx_top10]
        p_cam10 = float(wrapper.predict_proba(occ_cam10)[0, target_idx])
        drop_cam10 = base_p - p_cam10

        # Random 10%
        rng = np.random.RandomState(42)
        idx_rand10 = rng.choice(224 * 224, size=k10, replace=False)
        occ_rand10 = img_float.copy()
        occ_rand10.reshape(-1, 3)[idx_rand10] = base_replacement.reshape(-1, 3)[idx_rand10]
        p_rand10 = float(wrapper.predict_proba(occ_rand10)[0, target_idx])
        drop_rand10 = base_p - p_rand10

        # Top 20%
        k20 = int(0.20 * 224 * 224)
        idx_top20 = np.argpartition(flat_cam, -k20)[-k20:]
        occ_cam20 = img_float.copy()
        occ_cam20.reshape(-1, 3)[idx_top20] = base_replacement.reshape(-1, 3)[idx_top20]
        p_cam20 = float(wrapper.predict_proba(occ_cam20)[0, target_idx])
        drop_cam20 = base_p - p_cam20

        # Random 20%
        idx_rand20 = rng.choice(224 * 224, size=k20, replace=False)
        occ_rand20 = img_float.copy()
        occ_rand20.reshape(-1, 3)[idx_rand20] = base_replacement.reshape(-1, 3)[idx_rand20]
        p_rand20 = float(wrapper.predict_proba(occ_rand20)[0, target_idx])
        drop_rand20 = base_p - p_rand20

        passed = (drop_cam10 >= drop_rand10) or (drop_cam20 >= drop_rand20)
        print(f"[{name:14s}] Baseline: {b_name:4s} | Base P: {base_p:.3f} | CAM10: -{drop_cam10:.3f} vs RAND10: -{drop_rand10:.3f} | CAM20: -{drop_cam20:.3f} vs RAND20: -{drop_rand20:.3f} | Passed: {passed}")
