@echo off
if not exist "%~dp0scripts\launch.ps1" (
    powershell -NoProfile -Command "Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('Please extract the ZIP archive first!', 'Notice', 'OK', 'Warning')"
    exit /b
)
start "" powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "%~dp0scripts\launch.ps1"
