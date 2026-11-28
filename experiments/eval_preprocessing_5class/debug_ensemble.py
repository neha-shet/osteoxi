import sys
import os
import traceback

project_root = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system"
sys.path.insert(0, project_root)

out_log = r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system\experiments\eval_preprocessing_5class\debug_err.log"
with open(out_log, "w", encoding="utf-8") as out:
    try:
        out.write("Step 1: Importing Investigational5ClassEnsemble\n")
        out.flush()
        from backend.investigational_5class.inference_5class import Investigational5ClassEnsemble
        out.write("Step 2: Instantiating Investigational5ClassEnsemble\n")
        out.flush()
        ens = Investigational5ClassEnsemble()
        out.write(f"Step 3: Instantiated successfully! Heads count = {len(ens.heads)}\n")
        out.flush()
    except Exception as e:
        out.write(f"EXCEPTION: {type(e).__name__}: {e}\n")
        traceback.print_exc(file=out)
        out.flush()
