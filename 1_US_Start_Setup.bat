@echo off
if not exist "%~dp0scripts\setup.ps1" (
    powershell -NoProfile -Command "Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('Please extract the ZIP archive to a folder first!', 'Extract ZIP First', 'OK', 'Warning')"
    exit /b
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup.ps1" -Lang en
