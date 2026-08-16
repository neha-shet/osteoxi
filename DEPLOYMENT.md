# 🚀 OsteoXAI Production Deployment Guide

This guide covers all methods to deploy the **OsteoXAI Bone Cancer Diagnostic Suite** to the cloud or share it publicly.

---

## ⚡ 1. Instant Public Access (Active Now)

A secure public tunnel is currently live:
- **Public URL**: `https://famous-llamas-hear.loca.lt`
- **Tunnel Password / IP** *(if prompted by localtunnel)*: `49.37.163.111`
- **Local Workstation**: `http://localhost:8000`
- **Local Network (LAN)**: `http://192.168.29.239:8000`

---

## 🤗 2. Deploy to Hugging Face Spaces (Free 24/7 AI Cloud Hosting)

Hugging Face Spaces is the recommended platform for hosting PyTorch and Medical AI applications with free CPU/T4 GPU tiers.

### Option A: Using Web UI
1. Go to [huggingface.co/new-space](https://huggingface.co/new-space).
2. Set Space Name: `osteo-xai-diagnostic-suite`.
3. Select License: `MIT` or `Apache 2.0`.
4. Select Space SDK: **Docker** (Blank).
5. Click **Create Space**.
6. Upload the following files/folders from this project:
   - `Dockerfile`
   - `requirements.txt`
   - `backend/`
   - `frontend/`
   - `README.md`
7. Hugging Face will automatically build the container and launch your app with a public URL:
   `https://huggingface.co/spaces/<your-username>/osteo-xai-diagnostic-suite`

### Option B: Using Git
```bash
git init
git remote add origin https://huggingface.co/spaces/<YOUR_USERNAME>/osteo-xai-diagnostic-suite
git add Dockerfile requirements.txt backend frontend README.md .dockerignore
git commit -m "Deploy OsteoXAI Diagnostic Suite"
git push origin main
```

---

## ☁️ 3. Deploy to Render (One-Click Free Web Service)

This repository includes a pre-configured `render.yaml` blueprint.

1. Push your repository to GitHub:
   ```bash
   git init
   git add .
   git commit -m "Initial commit for OsteoXAI"
   git branch -M main
   git remote add origin https://github.com/<YOUR_USERNAME>/osteo-xai-system.git
   git push -u origin main
   ```
2. Log in to [Render.com](https://render.com).
3. Click **New +** -> **Web Service** -> Connect your GitHub repo.
4. Select **Docker** environment.
5. Set Health Check Path: `/api/cases`.
6. Click **Create Web Service**. Render will automatically build the image and assign a public `https://<service-name>.onrender.com` domain.

---

## 🐳 4. Deploy Anywhere with Docker

### Build and Run Locally / on VPS
```bash
# Build the Docker image
docker build -t osteoxai:latest .

# Run container on port 8000
docker run -d -p 8000:8000 --name osteoxai_app osteoxai:latest

# Or using Docker Compose
docker compose up -d --build
```

### Deploy to AWS ECS / GCP Cloud Run / DigitalOcean
```bash
# Tag for Google Cloud Artifact Registry / AWS ECR
docker tag osteoxai:latest gcr.io/<PROJECT_ID>/osteoxai:latest
docker push gcr.io/<PROJECT_ID>/osteoxai:latest

# Deploy on Cloud Run
gcloud run deploy osteoxai-service \
  --image gcr.io/<PROJECT_ID>/osteoxai:latest \
  --platform managed \
  --allow-unauthenticated \
  --port 8000 \
  --memory 2Gi
```

---

## 🛠️ Configuration & Port Management

OsteoXAI automatically respects standard cloud environment variables:
- `PORT`: Configurable port number (defaults to `8000`, automatically set by Render/Heroku/Cloud Run).
- `PYTHONUNBUFFERED=1`: Real-time streaming logs.
