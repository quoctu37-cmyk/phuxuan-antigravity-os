@echo off
chcp 65001 >nul
title XSMB Analytics Pro
cd /d "%~dp0"
echo ==============================================================
echo   XSMB ANALYTICS PRO - Dang khoi dong may chu...
echo   (Giu cua so nay mo khi su dung tren may tinh / dien thoai)
echo ==============================================================
start "" cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:8686"
python server.py
pause
