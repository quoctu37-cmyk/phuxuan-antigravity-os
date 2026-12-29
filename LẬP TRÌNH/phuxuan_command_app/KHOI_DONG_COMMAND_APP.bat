@echo off
chcp 65001 >nul
title PHU XUAN AI COMMAND CENTER (127.0.0.1:8787)
cd /d "%~dp0"

echo ========================================================
echo   PHU XUAN AI COMMAND CENTER - TRAM NAP & RA LENH AI
echo ========================================================
echo.
echo [1/2] Dang khoi dong may chu cuc bo tai http://127.0.0.1:8787 ...
start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:8787'"
echo [2/2] Giu cua so nay mo trong khi su dung App (Nhan Ctrl+C de tat).
echo.
python server.py
pause
