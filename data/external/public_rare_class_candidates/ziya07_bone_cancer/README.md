# Isolated Candidate Staging: Ziya07 Bone Cancer Detection Dataset
**Source:** Kaggle (`ziya07/bone-cancer-detection-dataset`)  
**Status:** REJECTED / QUARANTINED (DO NOT MERGE)  
**Total Images:** 8,811 JPEGs ($640 \times 640$)  
**Rejection Rationale:**
1. Strictly binary taxonomy (`cancer` vs `normal`); 0 histological subtype labels for Ewing or Chondrosarcoma.
2. 2,446 images are duplicates scraped from BTXRD.
3. 1,059 internal duplicate groups (2,118 images) leak across train, validation, and test splits.
4. Severe clinical label contamination: benign osteochondromas misclassified as "normal".
5. 100% non-isotropic aspect-ratio stretching destroys cortical lesion architecture.
