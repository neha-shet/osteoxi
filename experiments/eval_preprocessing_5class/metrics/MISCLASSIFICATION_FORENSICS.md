# OsteoXAI Misclassification Forensics Report

Comprehensive catalog of incorrectly classified radiographs across diagnostic classes.

## Dataset: `locked_test`

### Condition: BASELINE (Total Errors: 0 / 390)

| Error Mode (True -> Predicted) | Count | Sample Filenames | Representative Probabilities |
| :--- | :---: | :--- | :--- |

### Condition: LETTERBOX (Total Errors: 79 / 390)

| Error Mode (True -> Predicted) | Count | Sample Filenames | Representative Probabilities |
| :--- | :---: | :--- | :--- |
| **NORMAL -> BENIGN** | 39 | `IMG003742.png, IMG002533.png, IMG002539.png (+36 more)` | P(NORMAL)=0.288, P(BENIGN)=0.678 |
| **BENIGN -> NORMAL** | 24 | `IMG001619.png, IMG000272.png, IMG000626.png (+21 more)` | P(BENIGN)=0.181, P(NORMAL)=0.508 |
| **OSTEOSARCOMA -> BENIGN** | 8 | `IMG000077.png, IMG001402.png, IMG000175.png (+5 more)` | P(OSTEOSARCOMA)=0.050, P(BENIGN)=0.802 |
| **NORMAL -> OSTEOSARCOMA** | 4 | `IMG003701.png, IMG003702.png, IMG003472.png (+1 more)` | P(NORMAL)=0.120, P(OSTEOSARCOMA)=0.753 |
| **BENIGN -> OSTEOSARCOMA** | 2 | `IMG000804.png, IMG000805.png` | P(BENIGN)=0.065, P(OSTEOSARCOMA)=0.922 |
| **BENIGN -> CHONDROSARCOMA** | 1 | `IMG001618.png` | P(BENIGN)=0.328, P(CHONDROSARCOMA)=0.548 |
| **NORMAL -> CHONDROSARCOMA** | 1 | `IMG002880.png` | P(NORMAL)=0.330, P(CHONDROSARCOMA)=0.541 |

## Dataset: `val_fold0`

### Condition: BASELINE (Total Errors: 1 / 685)

| Error Mode (True -> Predicted) | Count | Sample Filenames | Representative Probabilities |
| :--- | :---: | :--- | :--- |
| **BENIGN -> NORMAL** | 1 | `IMG000579.png` | P(BENIGN)=0.459, P(NORMAL)=0.532 |

### Condition: LETTERBOX (Total Errors: 114 / 685)

| Error Mode (True -> Predicted) | Count | Sample Filenames | Representative Probabilities |
| :--- | :---: | :--- | :--- |
| **NORMAL -> BENIGN** | 64 | `IMG001872.png, IMG001878.png, IMG001910.png (+61 more)` | P(NORMAL)=0.241, P(BENIGN)=0.736 |
| **BENIGN -> NORMAL** | 21 | `IMG000319.png, IMG000335.png, IMG000360.png (+18 more)` | P(BENIGN)=0.226, P(NORMAL)=0.746 |
| **OSTEOSARCOMA -> BENIGN** | 9 | `IMG000142.png, IMG000145.png, IMG000146.png (+6 more)` | P(OSTEOSARCOMA)=0.344, P(BENIGN)=0.609 |
| **NORMAL -> OSTEOSARCOMA** | 4 | `IMG002083.png, IMG002564.png, IMG002579.png (+1 more)` | P(NORMAL)=0.305, P(OSTEOSARCOMA)=0.348 |
| **BENIGN -> OSTEOSARCOMA** | 3 | `IMG000789.png, IMG001163.png, IMG001506.png` | P(BENIGN)=0.123, P(OSTEOSARCOMA)=0.867 |
| **CHONDROSARCOMA -> BENIGN** | 2 | `IMG001492.png, CS_PMC5354284_Fig3.jpg` | P(CHONDROSARCOMA)=0.261, P(BENIGN)=0.695 |
| **CHONDROSARCOMA -> NORMAL** | 2 | `CS_PMC11446496_Figure1.jpg, CS_PMC13348543_Figure3.jpg` | P(CHONDROSARCOMA)=0.013, P(NORMAL)=0.862 |
| **BENIGN -> EWING** | 1 | `IMG000257.png` | P(BENIGN)=0.211, P(EWING)=0.684 |
| **EWING -> BENIGN** | 1 | `IMG001379.png` | P(EWING)=0.075, P(BENIGN)=0.599 |
| **NORMAL -> EWING** | 1 | `IMG002237.png` | P(NORMAL)=0.006, P(EWING)=0.701 |
| **NORMAL -> CHONDROSARCOMA** | 1 | `IMG002930.png` | P(NORMAL)=0.034, P(CHONDROSARCOMA)=0.878 |
| **OSTEOSARCOMA -> NORMAL** | 1 | `IMG000061.png` | P(OSTEOSARCOMA)=0.296, P(NORMAL)=0.461 |
| **CHONDROSARCOMA -> EWING** | 1 | `CS_PMC4186566_Fig1_Sternum.jpg` | P(CHONDROSARCOMA)=0.149, P(EWING)=0.689 |
| **EWING -> NORMAL** | 1 | `EW_PMC12778406_Fig1.jpg` | P(EWING)=0.015, P(NORMAL)=0.857 |
| **EWING -> CHONDROSARCOMA** | 1 | `EW_PMC13552074_Fig1.jpg` | P(EWING)=0.014, P(CHONDROSARCOMA)=0.516 |
| **CHONDROSARCOMA -> OSTEOSARCOMA** | 1 | `VERIFIED_CS_PMC10046282_humerus_AP.png` | P(CHONDROSARCOMA)=0.246, P(OSTEOSARCOMA)=0.603 |

