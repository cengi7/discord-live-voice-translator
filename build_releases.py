# -*- coding: utf-8 -*-
"""
Builds two standalone end-user Release ZIP packages inside dist/:
  1) dist/Discord_Sesli_Cevirmen_v3_TR_Release.zip (Pre-configured for Turkish users: TR <-> US)
  2) dist/Discord_Voice_Translator_v3_US_Release.zip (Pre-configured for English users: US <-> TR)
"""
import os
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
os.makedirs(DIST, exist_ok=True)


def build_tr_zip():
    out_path = os.path.join(DIST, "Discord_Sesli_Cevirmen_v3_TR_Release.zip")
    bat_install = (
        "@echo off\r\n"
        "if not exist \"%~dp0app\\setup.ps1\" (\r\n"
        "    powershell -NoProfile -Command \"Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('Lutfen once ZIP dosyasina sag tiklayip Klasore Cikart secenegine tiklayin!', 'Once Klasore Cikartin', 'OK', 'Warning')\"\r\n"
        "    exit /b\r\n"
        ")\r\n"
        "powershell.exe -NoProfile -ExecutionPolicy Bypass -File \"%~dp0app\\setup.ps1\" -Lang tr\r\n"
    )
    bat_launch = (
        "@echo off\r\n"
        "start \"\" powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File \"%~dp0app\\launch.ps1\" -Lang tr\r\n"
    )
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("1_Kurulumu_Baslat.bat", bat_install.encode("ascii"))
        zf.writestr("2_Programi_Ac.bat", bat_launch.encode("ascii"))
        zf.write(os.path.join(ROOT, "docs", "Gorsel_Kurulum_Rehberi_TR.html"), "Gorsel_Kurulum_Rehberi.html")
        zf.write(os.path.join(ROOT, "scripts", "setup.ps1"), "app/setup.ps1")
        zf.write(os.path.join(ROOT, "scripts", "launch.ps1"), "app/launch.ps1")
        zf.write(os.path.join(ROOT, "src", "translator_app.pyw"), "app/translator_app.pyw")
        zf.write(os.path.join(ROOT, "src", "assets", "app.ico"), "app/app.ico")
    print("Built TR Release:", out_path)


def build_us_zip():
    out_path = os.path.join(DIST, "Discord_Voice_Translator_v3_US_Release.zip")
    bat_install = (
        "@echo off\r\n"
        "if not exist \"%~dp0app\\setup.ps1\" (\r\n"
        "    powershell -NoProfile -Command \"Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('Please right-click the ZIP file and select Extract All... first!', 'Extract ZIP First', 'OK', 'Warning')\"\r\n"
        "    exit /b\r\n"
        ")\r\n"
        "powershell.exe -NoProfile -ExecutionPolicy Bypass -File \"%~dp0app\\setup.ps1\" -Lang en\r\n"
    )
    bat_launch = (
        "@echo off\r\n"
        "start \"\" powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File \"%~dp0app\\launch.ps1\" -Lang en\r\n"
    )
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("1_Start_Setup.bat", bat_install.encode("ascii"))
        zf.writestr("2_Launch_App.bat", bat_launch.encode("ascii"))
        zf.write(os.path.join(ROOT, "docs", "Visual_Setup_Guide_EN.html"), "Visual_Setup_Guide.html")
        zf.write(os.path.join(ROOT, "scripts", "setup.ps1"), "app/setup.ps1")
        zf.write(os.path.join(ROOT, "scripts", "launch.ps1"), "app/launch.ps1")
        zf.write(os.path.join(ROOT, "src", "translator_app.pyw"), "app/translator_app.pyw")
        zf.write(os.path.join(ROOT, "src", "assets", "app.ico"), "app/app.ico")
    print("Built US Release:", out_path)


if __name__ == "__main__":
    build_tr_zip()
    build_us_zip()
