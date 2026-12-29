@echo off
chcp 65001 >nul
title Cai Dat Tu Dong Chay Cung Windows - Tro Ly Cong Viec & Zalo Bot
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "TARGET=%~dp0CHAY_AN_KHONG_HIEN_CUA_SO.vbs"

echo Dang cai dat Tro Ly Cong Viec tu dong chay an moi khi bat may tinh Windows...
powershell -NoProfile -Command "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('%STARTUP%\TroLyCongViec_QuocTu.lnk'); $s.TargetPath = 'wscript.exe'; $s.Arguments = '\"%TARGET%\"'; $s.WorkingDirectory = '%~dp0'; $s.Save()"

echo.
echo [THANH CONG] Tu nay moi lan bat may tinh Windows, http://localhost:8088 va Zalo Bot
echo              se tu dong chay an ngay lap tuc, khong bao gio bi tat nua!
echo.
pause
