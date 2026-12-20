@echo off
title Kurdish Textile Museum - server
netsh advfirewall firewall show rule name=KurdishTextileMuseum >nul 2>&1
if errorlevel 1 (
  echo.
  echo  First time only: allowing phones on the Wi-Fi to connect.
  echo  Windows will ask for permission. Press YES.
  powershell -NoProfile -Command "Start-Process netsh -ArgumentList 'advfirewall firewall add rule name=KurdishTextileMuseum dir=in action=allow protocol=TCP localport=8080 profile=any' -Verb RunAs -Wait"
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0server.ps1"
echo.
echo  The server stopped. If there is a red message above, send a photo of this window.
pause
