@echo off
chcp 65001 >nul
title Antigravity Google Sheets Studio - Port 5050
cd /d "%~dp0"
echo ===============================================================
echo   KHOI DONG ANTIGRAVITY GOOGLE SHEETS STUDIO
echo   Dia chi truy cap: http://127.0.0.1:5050
echo ===============================================================
start "" "http://127.0.0.1:5050"
python app.py
pause
