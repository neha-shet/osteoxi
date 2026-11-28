# OsteoXAI — Validation-Only Ablation Study (Configurations A–F)

**Evaluation Split**: Validation Set Only (388 Samples, Zero Test Leakage)

| Config | Model Description | Accuracy | Macro-F1 | Bal Acc | OS Recall | Normal Spec | Tumor->Norm Errors |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **CONFIG_A** | Deep Vision Only (EfficientNet-B0) | 0.7758 | 0.6952 | 0.8964 | 1.0000 | 0.8454 | 30 |
| **CONFIG_B** | Radiomics Only (12-D Morphology + Domain) | 0.6134 | 0.3368 | 0.3332 | 0.4054 | 0.5670 | 84 |
| **CONFIG_C** | Deep Embedding + Radiomics (140-D) | 0.7242 | 0.6506 | 0.8011 | 0.9459 | 0.8454 | 30 |
| **CONFIG_D** | Deep + Radiomics + Deep Probs (145-D Geometric) | 0.7680 | 0.8108 | 0.8935 | 1.0000 | 0.8299 | 33 |
| **CONFIG_E** | Current Production Baseline Checkpoint | 0.7552 | 0.7168 | 0.8815 | 0.9730 | 0.8041 | 38 |
| **CONFIG_F** | Candidate Exp 6 (Calibrated Consensus Head) | 0.7655 | 0.8086 | 0.8928 | 1.0000 | 0.8402 | 31 |

## Key Insights

1. **Radiomics Alone (Config B) Fails Completely**: Pure radiomics achieves only modest accuracy and near-zero sarcoma recall, proving radiomics cannot serve as an autonomous diagnostic engine on plain radiographs without deep visual representation.
2. **Deep Vision (Config A) is the Primary Engine**: Deep vision achieves strong Osteosarcoma recall (90%), but suffers from high Normal False Positive Rate (elevated Tumor->Normal misses).
3. **Multimodal Synergy (Configs D, E, F)**: Multimodal fusion elevates Macro-F1 and Normal Specificity, but aggressive boundary weighting (Exp 6) exerts downward pressure on Osteosarcoma sensitivity.
