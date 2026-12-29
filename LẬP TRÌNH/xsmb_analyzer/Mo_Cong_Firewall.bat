@echo off
chcp 65001 >nul
echo Mo cong TCP 8686 tren Windows Firewall de dien thoai ket noi qua Wi-Fi...
netsh advfirewall firewall show rule name="XSMB Analytics Pro (8686)" >nul 2>&1
if %errorlevel%==0 (
  echo Quy tac Firewall da ton tai.
) else (
  netsh advfirewall firewall add rule name="XSMB Analytics Pro (8686)" dir=in action=allow protocol=TCP localport=8686 profile=private,domain
  if %errorlevel%==0 (
    echo Da mo cong 8686 thanh cong!
  ) else (
    echo Can chay file nay bang quyen Administrator (nhay phai -^> Run as administrator).
  )
)
pause
