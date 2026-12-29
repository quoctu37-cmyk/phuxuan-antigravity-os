@echo off
chcp 65001 >nul
cd /d "C:\Users\QUOC TU\Documents\antigravity"
echo ====================================================================
echo   DONG BO KHO CODE & BO NAO AI PHU XUAN LEN GITHUB PRIVATE
echo ====================================================================
echo.
powershell -ExecutionPolicy Bypass -File ".\00_AGENT_SYSTEM\SYNC_VA_SAO_LUU_HE_THONG.ps1"
echo.
git add -A
git diff --cached --quiet
if %errorlevel% neq 0 (
    git commit -m "chore: Cap nhat dong bo he thong Phu Xuan Antigravity OS"
)
git branch -M main
echo Dang day len GitHub (neu hien cua so dang nhap, anh bam "Sign in with your browser")...
echo.
git push -u origin main
echo.
if %errorlevel% equ 0 (
    echo [THANH CONG] Da day toan bo len https://github.com/quoctu37-cmyk/phuxuan-antigravity-os
) else (
    echo [LOI] Khong day duoc. Anh chup man hinh loi nay gui cho em xu ly ngay!
)
echo.
pause
