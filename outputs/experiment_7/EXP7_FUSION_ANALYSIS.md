# Experiment 7: Fusion Architecture & Malignancy Safety Analysis

## 1. Comparative Analysis of Fusion Paradigms

Evaluated on the validation set ($N = 388$):

- **M1 (Production Geometric Fusion)**: $0.50 \log P_{\text{deep}} + 0.50 \log P_{\text{fusion}}$
- **M2 (Reliability-Weighted Fusion)**: Attenuated degenerate Gabor features (`periosteal_reaction_score` weighted 0.10).
- **M3 (Deep-Preserving Adaptive Fusion)**: Dynamically adjusted $\alpha$ according to deep vision certainty.
- **M4 (Calibrated Reliability Fusion)**: Temperature scaling with Platt calibration.
- **M5 (Asymmetric Malignancy Safeguard)**: High-confidence deep sarcoma predictions shielded from down-voting.
