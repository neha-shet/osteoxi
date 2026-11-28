import time
import sys
import os

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

out_log = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\experiments\eval_preprocessing_5class\test_load.log"
with open(out_log, "w", encoding="utf-8") as f:
    def p(msg):
        f.write(str(msg) + "\n")
        f.flush()
        print(msg, flush=True)

    p("Starting import test...")
    t0 = time.time()
    from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
    p(f"Imported Investigational5ClassEnsemble in {round(time.time() - t0, 2)}s")

    p("Instantiating Investigational5ClassEnsemble...")
    t1 = time.time()
    ens = Investigational5ClassEnsemble()
    p(f"Instantiated ensemble in {round(time.time() - t1, 2)}s with {len(ens.heads)} heads")
    p("SUCCESS")
