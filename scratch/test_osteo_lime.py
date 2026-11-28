from PIL import Image
import numpy as np
from backend.investigational_5class.xai_model_wrapper import Investigational5ClassModelWrapper
from backend.investigational_5class.xai_lime import Investigational5ClassLIME

wrapper = Investigational5ClassModelWrapper(mode="canonical")
lime = Investigational5ClassLIME(wrapper)

im = Image.open(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\frontend\assets\sample_cases\osteosarcoma_sample.png")
res = lime.explain_instance(im, target_class_idx=2, num_samples=120)
weights = np.array(res["superpixel_weights"])
print("Superpixel weights count:", len(weights))
print("Superpixel weights min:", np.min(weights))
print("Superpixel weights max:", np.max(weights))
print("Superpixel weights > 0:", np.sum(weights > 0))
norm_map = res["normalized_map"]
print("Normalized map min:", np.min(norm_map))
print("Normalized map max:", np.max(norm_map))
print("Normalized map mean:", np.mean(norm_map))
y_m, x_m = np.unravel_index(np.argmax(norm_map), norm_map.shape)
print("Peak location in map:", x_m, y_m)
