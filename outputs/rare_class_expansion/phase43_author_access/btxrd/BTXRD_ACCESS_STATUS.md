# BTXRD KEY ACCESS STATUS & AUDIT LOG
## Tracking Author Clarification Pathway

**Target Publication:** *Nature Scientific Data* 2024; 12:88 (PMCID: PMC11739492)  
**Dataset Repository:** Figshare DOI `10.6084/m9.figshare.27865398`  
**Lead Authors:** Shuo Yao, Haoran Wang  

---

### CURRENT STATUS
```
KEY_STATE = REQUEST_PREPARED
USER_MUST_SEND = TRUE
EMAIL_SENT = FALSE
KEY_RECEIVED = FALSE
VERIFIED_EWING_ADMITTED = 0
VERIFIED_CHONDRO_ADMITTED = 0
CURRENT_GATE_CONTRIBUTION = 0
```

---

### FACTUAL VERIFICATION FINDINGS
1. **Download Verification:**  
   The underlying dataset archive `BTXRD.zip` (801 MB, 3,746 images) is openly downloadable via Figshare API.
2. **Ambiguity Audit:**  
   In `BTXRD/dataset.xlsx`, exactly **45 radiographs** are labeled with `other mt = 1`. The specific histologic subtypes (Ewing vs. Chondrosarcoma vs. others) are omitted from the public release.
3. **Multi-View Clustering:**  
   Analysis of center, age, gender, and bone location reveals that these 45 images represent approximately **28 unique patient encounters** across 3 hospital centers.
4. **Governing Rule:**  
   Zero cases from `"other mt"` may be counted toward the rare-class research gate until the authors provide the definitive classification key.
5. **Next Human Researcher Action:**  
   The human researcher must review the request in `outputs/rare_class_expansion/phase43_author_access/btxrd/BTXRD_AUTHOR_KEY_REQUEST.md` and send it to the authors via academic email.
