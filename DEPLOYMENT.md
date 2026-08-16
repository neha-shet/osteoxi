# 🚀 OsteoXAI: Render Cloud Deployment Guide

This guide walks you through deploying the **OsteoXAI — Hybrid Explainable AI for Bone Tumor X-ray Analysis** suite as a Docker Web Service on **Render.com** directly from your **GitHub** repository.

---

## 🏗️ Architecture on Render

- **Source Code**: GitHub Repository (`main` branch).
- **Environment**: Docker (`Dockerfile`).
- **Backend**: FastAPI with PyTorch EfficientNet-B0 + Haralick Radiomics Engine + Grad-CAM++ Visual Explainability.
- **Frontend**: Custom Glassmorphic PACS Workstation (`frontend/`) served automatically at `/`.
- **Health Check Endpoint**: `/health` (returns JSON status).
- **Port**: Dynamically bound to Render's `$PORT` environment variable.

---

## 📋 Step 1: Push Your Local Code to GitHub

1. Go to **[github.com/new](https://github.com/new)** and create a new repository:
   - **Repository Name**: `osteoxai`
   - **Visibility**: Public (or Private)
   - Do **NOT** initialize with a README, .gitignore, or license (these already exist locally).

2. In your PowerShell terminal in the project directory (`c:\Users\motilal\.gemini\antigravity-ide\scratch\osteo_xai_system`), run:
   ```powershell
   git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/osteoxai.git
   git push -u origin main
   ```

---

## 🌐 Step 2: Connect and Deploy on Render

1. Open **[dashboard.render.com](https://dashboard.render.com)** and sign in with GitHub.
2. Click the **New +** button in the top right and select **Web Service**.
3. Select **Build and deploy from a Git repository** and click **Next**.
4. Find and connect your **`osteoxai`** repository.
5. Configure the service settings:
   - **Name**: `osteoxai` (or your preferred subdomain)
   - **Language / Runtime**: **Docker**
   - **Branch**: `main`
   - **Region**: Choose the region closest to you (e.g., Singapore, Frankfurt, Oregon, Ohio)
   - **Instance Type**: **Free**
   - **Health Check Path**: `/health`
6. Click **Create Web Service**.

---

## ⏱️ Step 3: Build & Live URL

Render will automatically:
1. Pull your GitHub repository.
2. Build the lightweight Docker image (`python:3.10-slim`).
3. Install PyTorch, Torchvision, Scikit-image, and FastAPI dependencies.
4. Verify the container with the `/health` endpoint probe.
5. Launch your app at your permanent HTTPS URL:
   **`https://osteoxai.onrender.com`**

---

## ⚙️ Maintenance & Updates

- **Automatic Deployments**: Any future `git push origin main` to GitHub will automatically trigger Render to rebuild and deploy your application seamlessly with zero downtime.
- **Zero Localhost/Tunnel Dependency**: Visitors access your app directly in any browser with full Grad-CAM++ and upload support. No local computer is required to stay on.
