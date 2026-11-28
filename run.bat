@echo off
title OsteoXAI Bone Cancer AI Suite
echo ======================================================================
echo   OsteoXAI • Hybrid Explainable Machine Learning Bone Cancer Suite
echo ======================================================================
echo Installing/Verifying dependencies...
pip install -r requirements.txt
echo.
echo Starting OsteoXAI Web PACS Station...
python run.py
pause
