@echo off
chcp 65001 >nul
title MEDIA AI Video Studio (http://localhost:8500)
cd /d "%~dp0AI_Video_Studio"
echo ============================================================
echo   MEDIA AI VIDEO STUDIO - DANG KHOI DONG SERVER...
echo   Giao dien se tu dong mo tai: http://localhost:8500
echo   (Giu cua so nay mo trong luc dung App)
echo ============================================================
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://localhost:8500"
python -m uvicorn app:app --host 127.0.0.1 --port 8500
pause
