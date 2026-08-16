#!/usr/bin/env python3
"""
OsteoXAI 1-Click Cloud Deployment Assistant
Helps deploy the OsteoXAI Diagnostic Suite to Hugging Face Spaces or Render.
"""

import os
import sys
import subprocess
import shutil

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

def run_cmd(cmd, cwd=ROOT_DIR):
    print(f"\n[RUNNING] {cmd}")
    res = subprocess.run(cmd, shell=True, cwd=cwd)
    if res.returncode != 0:
        print(f"[WARNING] Command exited with code {res.returncode}")
    return res.returncode

def main():
    print("=" * 75)
    print("  OsteoXAI • Production Cloud Deployment Assistant")
    print("=" * 75)
    print("  This tool configures and pushes your OsteoXAI suite to:")
    print("  1. Hugging Face Spaces (FREE 16GB RAM + 2 vCPU, Native Docker/PyTorch)")
    print("  2. GitHub (for Render.com / Railway / Koyeb 1-Click Deployment)")
    print("=" * 75)
    
    # 1. Check Git
    git_check = subprocess.run("git --version", shell=True, capture_output=True, text=True)
    if git_check.returncode != 0:
        print("[ERROR] Git is not installed or not in PATH.")
        sys.exit(1)
    
    print(f"[OK] {git_check.stdout.strip()} detected.")
    
    # 2. Check if .git exists
    git_dir = os.path.join(ROOT_DIR, ".git")
    if not os.path.exists(git_dir):
        print("[INFO] Initializing Git repository...")
        run_cmd("git init")
        run_cmd("git branch -M main")

    # 3. Stage deployment files
    print("\n[INFO] Staging production deployment files...")
    run_cmd("git add Dockerfile .dockerignore .gitignore Procfile render.yaml requirements.txt README.md DEPLOYMENT.md")
    run_cmd("git add backend frontend")
    
    # Check status
    subprocess.run("git status --short", shell=True, cwd=ROOT_DIR)

    # Commit
    print("\n[INFO] Committing deployment bundle...")
    run_cmd('git commit -m "Deploy OsteoXAI — Hybrid Explainable AI for Bone Tumor X-ray Analysis"')

    print("\n" + "=" * 75)
    print("  READY TO DEPLOY!")
    print("=" * 75)
    print("\n  --> TO DEPLOY TO HUGGING FACE SPACES (Recommended - 100% Free 24/7):")
    print("     1. Create a new Space at: https://huggingface.co/new-space")
    print("        - Name: osteoxai")
    print("        - SDK: Docker (Blank)")
    print("     2. Run this command in terminal:")
    print("        git remote add hf https://huggingface.co/spaces/<YOUR_HF_USERNAME>/osteoxai")
    print("        git push -u hf main")
    print("     3. Your app will immediately be live at: https://<YOUR_HF_USERNAME>-osteoxai.hf.space")
    print("\n  --> TO DEPLOY TO RENDER:")
    print("     1. Push to GitHub: git remote add origin https://github.com/<YOUR_USER>/osteoxai.git")
    print("        git push -u origin main")
    print("     2. In Render.com -> New Web Service -> Connect GitHub -> Deploy with Docker.")
    print("=" * 75)

if __name__ == "__main__":
    main()
