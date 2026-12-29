@echo off
chcp 65001 >nul
title Zalo Bot <-> Antigravity Bridge
cd /d "%~dp0"
python bridge.py
echo.
pause
