# RARE-CLASS UI DISCLOSURE RECOMMENDATION
## Clinical Decision-Support Transparency & Epistemic Uncertainty Guidance
**Project:** OsteoXAI Diagnostic Decision-Support System  
**Academic Context:** College Capstone / Senior Thesis Project  
**Status:** Proposed UI Specification — No UI Code Modified in Current Phase

---

## 1. Objective & Human-Centered Design Rationale

The audit proved that the production classifier can output high numerical confidence ($>65\%$) even when misclassifying rare primary bone cancers. In clinical decision-support software, **numerical softmax confidence must never appear equivalent to clinical certainty**.

This document specifies the recommended user-facing transparency disclosures to be implemented in a future UI release.

---

## 2. Recommended Transparency Components

```
PROPOSED CLINICAL UI WARNING COMPONENT:
┌────────────────────────────────────────────────────────────────────────┐
│ ⚠️ CLINICAL DECISION-SUPPORT TRANSPARENCY ADVISORY                      │
│                                                                        │
│ Underrepresented Diagnostic Subtype Notice:                            │
│ Primary bone sarcomas (Ewing's Sarcoma, Chondrosarcoma) have limited   │
│ statistical representation in plain radiograph development cohorts.    │
│ Numerical model confidence reflects internal softmax scoring and       │
│ CANNOT be interpreted as clinical diagnostic certainty.               │
│                                                                        │
│ Mandatory Human-in-the-Loop Protocol:                                  │
│ All suspicious osteolytic, permeative, or cartilaginous lesions        │
│ require correlation with staging cross-sectional imaging (MRI / CT)   │
│ and mandatory core needle biopsy confirmation by a specialized         │
│ Multidisciplinary Orthopedic Oncology Tumor Board.                     │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Recommended Implementation Guidelines

### 1. Epistemic Uncertainty Badge
- Whenever the predicted class is **Ewing's Sarcoma** or **Chondrosarcoma**, render an amber epistemic uncertainty pill:
  - Label: `Limited Training Cohort (N < 50)`
  - Tooltip: *"This diagnostic subtype represents <1% of the training dataset. Clinical specialist review required."*

### 2. Ambiguity Alert for Rare Classes
- If a rare class receives a model probability $>20\%$ but is not the top class (or if top confidence is $<60\%$), render a differential notice:
  - Text: *"Diagnostic ambiguity detected between Benign Bone Lesion and Rare Primary Sarcoma. Orthopedic oncology consultation advised."*

### 3. Absolute Prohibition on Internal Audit Exposure
- **DO NOT** expose internal audit metrics (e.g., *"Model has 25% external recall"*) as user-facing clinical statistics. Internal benchmark percentages derived from 9 web images are statistically invalid for clinical risk calculation and would mislead evaluators.
