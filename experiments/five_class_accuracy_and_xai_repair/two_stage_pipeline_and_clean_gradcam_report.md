# OsteoXAI Two-Stage Hierarchical Classification & Clean Grad-CAM++ Audit

**Date:** 2026-10-11 18:45:36
**Pipeline Features:**
- **Preprocessing:** Border & peripheral text marker cropping, polarity normalization, CLAHE contrast enhancement, 384x384 resolution.
- **Class Weights:** Inverse square-root weights $\propto 1/\sqrt{N}$ (replacing aggressive $1/N$ sampler).
- **Loss Function:** Cross-Entropy with Label Smoothing = 0.05.
- **Hierarchical Architecture:** Stage 1 Binary Gate (Normal vs Abnormal) + Stage 2 4-Way Subtype (Benign, Osteo, Ewing, Chondro).
- **Grad-CAM++ Engine:** Strictly `features[8]`, single normalization, hard cutoff $< 0.50$, zero LayerCAM intermediate blend.

## 1. Out-of-Fold Five-Class Performance (5-Fold GroupKFold)

- **Overall Accuracy:** 76.42%
- **Balanced Accuracy:** 65.41%
- **Macro F1-Score:** 0.6584

| Class | Support | Precision | Recall (Sensitivity) | F1-Score |
| :--- | :---: | :---: | :---: | :---: |
| **NORMAL** | 1684 | 77.20% | 87.05% | 0.8183 |
| **BENIGN** | 1361 | 76.97% | 64.58% | 0.7024 |
| **OSTEOSARCOMA** | 267 | 78.21% | 82.02% | 0.8007 |
| **EWING** | 54 | 51.16% | 40.74% | 0.4536 |
| **CHONDROSARCOMA** | 57 | 50.85% | 52.63% | 0.5172 |

### Five-Class Confusion Matrix:

| True \ Pred | NORMAL | BENIGN | OSTEOSARCOMA | EWING | CHONDROSARCOMA |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **NORMAL** | 1466 | 205 | 6 | 2 | 5 |
| **BENIGN** | 407 | 879 | 50 | 12 | 13 |
| **OSTEOSARCOMA** | 10 | 34 | 219 | 2 | 2 |
| **EWING** | 6 | 13 | 4 | 22 | 9 |
| **CHONDROSARCOMA** | 10 | 11 | 1 | 5 | 30 |

## 2. Clean Grad-CAM++ Localization & Heatmap IoU

| Image | Category | Raw Top-20% IoU | Threshold $\ge 0.50$ IoU | Pointing Game |
| :--- | :---: | :---: | :---: | :---: |
| `IMG000001.png` | CHONDROSARCOMA | 0.0662 | 0.0000 | MISS |
| `IMG000011.png` | CHONDROSARCOMA | 0.0000 | 0.0000 | MISS |
| `IMG000012.png` | CHONDROSARCOMA | 0.0499 | 0.0603 | MISS |
| `IMG000002.png` | OSTEOSARCOMA | 0.1874 | 0.2391 | HIT |
| `IMG000003.png` | OSTEOSARCOMA | 0.1140 | 0.3998 | HIT |
| `IMG000004.png` | OSTEOSARCOMA | 0.0976 | 0.0157 | MISS |
| `IMG000019.png` | EWING | 0.1272 | 0.1271 | HIT |
| `IMG000020.png` | EWING | 0.2212 | 0.1857 | HIT |
| `IMG000021.png` | EWING | 0.2897 | 0.4684 | HIT |
| `IMG000222.png` | BENIGN | 0.1169 | 0.0000 | MISS |
| `IMG000234.png` | BENIGN | 0.0780 | 0.1655 | MISS |
| `IMG000235.png` | BENIGN | 0.0817 | 0.2097 | MISS |

- **Mean Raw Top-20% IoU:** 0.1192
- **Mean Threshold $\ge 0.50$ IoU:** 0.1559
- **Pointing Game Hit Rate:** 41.7%
