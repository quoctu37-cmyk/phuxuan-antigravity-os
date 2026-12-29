@echo off
chcp 65001 >nul
cd /d "C:\Users\QUOC TU\Documents\antigravity"
echo ====================================================================
echo   KEO DU LIEU & CODE MOI TU CLOUD (GITHUB) VE DUNG PROJECT DESKTOP
echo ====================================================================
echo.
git fetch origin main
git status -sb
echo.
powershell -ExecutionPolicy Bypass -File ".\00_AGENT_SYSTEM\AUTO_PULL_GITHUB.ps1"
echo.
echo --- Nhat ky dong bo gan nhat (00_AGENT_SYSTEM\auto_pull.log) ---
if exist ".\00_AGENT_SYSTEM\auto_pull.log" (
    powershell -Command "Get-Content '.\00_AGENT_SYSTEM\auto_pull.log' -Tail 8"
) else (
    echo [OK] Desktop da o phien ban moi nhat, khong co thay doi nao can keo them!
)
echo.
pause
