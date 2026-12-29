@echo off
chcp 65001 >nul
title Tro Ly Cong Viec, Lich Ke Hoach & Tam Linh - Anh Quoc Tu
cd /d "%~dp0"
start "" "http://localhost:8088"
python server.py
pause
