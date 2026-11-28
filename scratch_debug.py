import os, sys, numpy as np
from PIL import Image
sys.path.insert(0, 'backend')
from deep_backbone import DeepBackbone
from radiomics_engine import RadiomicsEngine
from hybrid_classifier import HybridClassifier
from preprocessing import letterbox_image

bb = DeepBackbone()
re = RadiomicsEngine()
hc = HybridClassifier()

folder = os.path.join('dataset', 'normal_bone')
files = [f for f in os.listdir(folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))][:20]

print("--- FAILED NORMAL BONE IMAGES ---")
for f in files:
    path = os.path.join(folder, f)
    with Image.open(path) as im:
        padded_np, _ = letterbox_image(im, target_size=224)
    fwd = bb.forward(padded_np)
    rad = re.extract_features(padded_np)
    vec = re.vector_from_features(rad)
    pred = hc.predict(fwd['embedding'], vec, fwd_meta=fwd, rad_dict=rad)
    if pred['predicted_class'] != 'Normal Bone':
        cls = pred['predicted_class']
        conf = pred['confidence'] * 100
        d_bin = np.round(fwd['binary_probabilities'], 3)
        d_mul = np.round(fwd['multi_probabilities'], 3)
        c_dis = rad['cortical_disruption_index']
        p_rea = rad['periosteal_reaction_score']
        has_foc = rad.get('has_focal_lesion', False)
        print(f"{f}: Pred={cls} ({conf:.1f}%) | binary(N/T)={d_bin} | multi(OS/EW/CS/Ben/Norm)={d_mul} | focal={has_foc} | disrupt={c_dis:.3f}")
