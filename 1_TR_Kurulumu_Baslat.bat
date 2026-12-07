@echo off
if not exist "%~dp0scripts\setup.ps1" (
    powershell -NoProfile -Command "Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('Lutfen once ZIP dosyasini klasore cikartin!', 'Uyari', 'OK', 'Warning')"
    exit /b
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup.ps1" -Lang tr
