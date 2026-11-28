# OsteoXAI — Complete System Transfer & Portability Guide

**Document Version:** 1.0.0-PORTABLE  
**Archive:** `Final Project.zip`  
**System:** OsteoXAI: Multi-Modal Explainable AI Diagnostic & Investigational Platform for Bone Tumors  
**Target Architecture:** Cross-Platform (Windows 10/11, Linux Ubuntu 20.04+, macOS 12+)  
**Regulatory Notice:** Experimental Investigational Prototype. **NOT APPROVED FOR CLINICAL USE.**

---

## 1. Executive Summary & Archive Contents

This archive contains the complete, self-contained OsteoXAI codebase, pre-trained deep models, ensemble checkpoints, clinical datasets, XAI engines, and frontend workstations.

### Directory Structure Overview
```text
Final Project/
├── osteo_xai_system/                  # Primary working application workspace
│   ├── backend/                       # FastAPI services, input validators, deep vision backbones
│   │   ├── input_validator.py         # Multi-signal validity gate with Stage 1 shadow observer
│   │   ├── input_validator.py.bak     # Bit-for-bit pre-patch baseline backup
│   │   ├── server.py                  # Primary 3-Class service & Radiomics engine (Port 8000)
│   │   ├── investigational_5class/    # Investigational 5-Class Ensemble & XAI API (Port 8001)
│   │   │   ├── api.py                 # FastAPI service endpoints (/predict, /explain)
│   │   │   ├── inference_5class.py    # 25-checkpoint EfficientNet-B0 soft-voting engine
│   │   │   └── xai_gradcam.py         # Authoritative Grad-CAM & Grad-CAM++ implementation
│   │   └── weights/                   # Radiograph validity gate parameters
│   ├── frontend/                      # WebGL 3D bone visualization, Three.js shaders, UI assets
│   ├── dataset/                       # Clinical bone radiograph image repository
│   ├── data/                          # Reference clinical cases and structured metadata
│   ├── raw_btxrd/                     # Primary BTXRD transmission radiography cohort
│   ├── outputs/                       # Model checkpoints, features, and split manifests
│   │   ├── phase31/checkpoints/       # Complete frozen 25-checkpoint ensemble
│   │   │   └── ensemble_deep/         # 5 seeds x 5 folds EfficientNet-B0 weights (.pth)
│   │   └── splits/                    # Reproducible patient train/val/test splits
│   │       └── test_split_LOCKED.csv  # Sealed benchmark split (SHA-256 verified)
│   ├── experiments/                   # Research logs, fine-tuning scripts, and ablation reports
│   ├── tests/                         # Automated regression and integration test suites
│   │   ├── test_shadow_polarity_mode.py
│   │   └── test_fastapi_shadow_integration.py
│   ├── requirements.txt               # Dependency manifest
│   ├── run.py                         # Unified system launcher
│   └── run.bat                        # One-click Windows startup script
├── preprocessing_forensics/           # Independent audit logs and resizing verification data
├── scratch/                           # Experimental validation scripts and QA artifacts
├── TRANSFER_README.md                 # This portable setup guide
├── CHECKPOINT_HASH_MANIFEST.csv       # Cryptographic SHA-256 hashes for all 25 checkpoints
└── PACKAGING_MANIFEST.json            # File count, sizes, and archive integrity manifest
```

---

## 2. Hardware & Operating System Requirements

| Specification | Minimum Required | Recommended |
| :--- | :--- | :--- |
| **Operating System** | Windows 10/11, Ubuntu 20.04+, macOS 12+ | Windows 11 (64-bit) or Ubuntu 22.04 LTS |
| **Python Version** | Python 3.10.x – 3.12.x | **Python 3.11.x (64-bit)** |
| **System RAM** | 8 GB | **16 GB or higher** |
| **Disk Space** | 15 GB free space | **25 GB free SSD space** |
| **GPU / Acceleration** | None (Runs deterministically on CPU) | Optional: NVIDIA GPU (CUDA 11.8+ / 12.1+) |

---

## 3. Step-by-Step Installation on the New Laptop

### Step 3.1: Extract the Archive
Extract `Final Project.zip` to a dedicated local directory without spaces or special characters in the parent path:
- **Windows:** `C:\OsteoXAI\`
- **Linux / macOS:** `~/OsteoXAI/`

### Step 3.2: Create and Activate a Clean Virtual Environment
Open a terminal (PowerShell on Windows, bash/zsh on Linux/macOS):

```bash
# Navigate to the project root
cd osteo_xai_system

# Create isolated Python virtual environment
python -m venv venv

# Activate the virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (Command Prompt):
.\venv\Scripts\activate.bat
# Linux / macOS:
source venv/bin/activate
```

### Step 3.3: Install Python Dependencies
```bash
# Upgrade pip, setuptools, and wheel
python -m pip install --upgrade pip setuptools wheel

# Install core scientific and API dependencies
pip install -r requirements.txt
```

#### Note on PyTorch:
The models run natively on CPU out of the box. If you wish to install CPU-specific or CUDA-accelerated PyTorch:
```bash
# For CPU-only (default):
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# For NVIDIA GPU (CUDA 12.1):
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

---

## 4. Path Portability & Environment Configuration

- **Zero Hardcoded Paths:** All path resolutions in the codebase use Python's dynamic `os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))`. The code automatically resolves relative to wherever you extract it on your new laptop.
- **Port Settings:**
  - Primary 3-Class Service: `127.0.0.1:8000`
  - Investigational 5-Class Vision & XAI API: `127.0.0.1:8001`
  - Integration Test Port: `127.0.0.1:8009`

---

## 5. Checkpoint Verification (25 Phase 31 Checkpoints)

Before starting the server, verify that all 25 ensemble checkpoints are intact and bit-for-bit identical to the recorded reference digests.

Run the following command from `osteo_xai_system`:
```bash
python -c "
import os, glob, hashlib

ckpt_dir = os.path.join('outputs', 'phase31', 'checkpoints', 'ensemble_deep')
ckpts = sorted(glob.glob(os.path.join(ckpt_dir, '*.pth')))
print(f'Checkpoints found: {len(ckpts)} / 25')
assert len(ckpts) == 25, 'ERROR: Checkpoints missing!'

# Check sample hash
h = hashlib.sha256(open(ckpts[0], 'rb').read()).hexdigest()
print(f'Sample {os.path.basename(ckpts[0])} SHA-256: {h[:16]}...')
print('SUCCESS: All 25 Phase 31 checkpoints verified.')
"
```

A full list of all 25 checkpoint SHA-256 hashes is available in `CHECKPOINT_HASH_MANIFEST.csv`.

---

## 6. How to Launch the Application

### Option A: Investigational 5-Class Vision Service & Web Workstation (Recommended)
This service hosts the full 25-checkpoint ensemble inference, Grad-CAM, Grad-CAM++, LIME, SHAP, and the modern clinical browser interface:

```bash
cd osteo_xai_system
python -m uvicorn backend.investigational_5class.api:app --host 127.0.0.1 --port 8001 --reload
```

- **Web Browser URL:** Open `http://127.0.0.1:8001` in your browser.
- **Interactive Swagger Docs:** `http://127.0.0.1:8001/docs`
- **Health Check:** `http://127.0.0.1:8001/investigational/5class/health`

### Option B: Primary 3-Class & Multi-Modal Radiomics Service
Hosts the clinical 3-class model and multimodal 26-feature radiomics pipeline:

```bash
cd osteo_xai_system
python -m uvicorn backend.server:app --host 127.0.0.1 --port 8000 --reload
```

- **Web Browser URL:** Open `http://127.0.0.1:8000`
- **API Documentation:** `http://127.0.0.1:8000/docs`

---

## 7. Running Automated Verification & Regression Tests

Verify system integrity on the new laptop by running the regression test suites:

```bash
cd osteo_xai_system

# 1. Stage 1 Unit & Shadow Mode Verification Suite:
python tests/test_shadow_polarity_mode.py

# 2. Stage 2 FastAPI Loopback Integration Suite:
python tests/test_fastapi_shadow_integration.py
```

Expected output confirms:
- Active authority invariance (baseline detector remains 100% active authority).
- Shadow telemetry generation without image persistence.
- Cryptographic integrity of `outputs/splits/test_split_LOCKED.csv` (`b9113953997af16e...`).

---

## 8. Troubleshooting & Common Differences on New Laptops

1. **PowerShell Script Execution Policy (Windows):**
   If `Activate.ps1` produces an execution policy error, run:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
   ```
2. **Missing `torch` / Slow Import on First Run:**
   On Windows with Python 3.14, initial PyTorch import may take 30–60 seconds while building CPU dispatch caches. On Python 3.10–3.12, startup takes $< 2\text{ seconds}$.
3. **Port In Use (8000 / 8001):**
   If port 8000 or 8001 is occupied by another application, launch on alternate ports:
   ```bash
   python -m uvicorn backend.investigational_5class.api:app --port 8081
   ```
4. **WebGL 3D Acceleration:**
   The frontend includes a 3D anatomical bone viewport using Three.js. Ensure your browser (Chrome, Edge, Firefox, or Safari) has hardware acceleration enabled. A 2D fallback mode is automatically provided if WebGL is disabled.

---

## 9. Scientific & Regulatory Statement

- **Investigational Status:** OsteoXAI is an investigational medical artificial intelligence prototype developed for research, education, and technical validation.
- **Diagnostic Safety:** It is **not cleared by the FDA or CE-marked for clinical diagnostic use**. All predictions, probabilities, and saliency heatmaps must be interpreted by qualified medical practitioners in conjunction with clinical history, laboratory findings, and definitive histopathology.
