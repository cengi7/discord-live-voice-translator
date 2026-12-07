param(
    [ValidateSet("tr", "en")]
    [string]$Lang = "tr"
)

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$ScriptsDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptsDir
$SrcDir = Join-Path $RootDir "src"
if (-not (Test-Path $SrcDir)) {
    # Standalone Release layout fallback (app/)
    $SrcDir = $ScriptsDir
}

$GuiPath = Join-Path $SrcDir "translator_app.pyw"
$IconPath = Join-Path $SrcDir "assets\app.ico"
if (-not (Test-Path $IconPath)) {
    $IconPath = Join-Path $SrcDir "app.ico"
}
$PyPathFile = Join-Path $ScriptsDir "python_path.txt"

if ($Lang -eq "tr") {
    $Host.UI.RawUI.WindowTitle = "Discord Canlı Sesli Çevirmen v3 Turbo - Otomatik Kurulum"
    $Banner = "  DISCORD CANLI SESLİ ÇEVİRMEN v3 TURBO - OTOMATİK KURULUM (TR) "
    $Step1 = "[1/3] Python altyapısı kontrol ediliyor..."
    $Step1Dl = "      Python bulunamadı, resmi Python 3.12 otomatik indiriliyor (~1-2 dk)..."
    $Step1Ok = "      Altyapı hazır!"
    $Step2 = "[2/3] Ses motorları ve Turbo çeviri paketleri kontrol ediliyor..."
    $Step2Ok = "      Tüm ses ve çeviri paketleri hazır!"
    $Step3 = "[3/3] Masaüstü kısayolu oluşturuluyor..."
    $ShortcutName = "Discord Sesli Çevirmen v3.lnk"
    $ShortcutDesc = "Discord Canlı Sesli Çevirmen v3 Turbo (TR <-> US)"
    $DoneMsg = "  KURULUM TAMAMLANDI! Uygulama Türkçe olarak başlatılıyor...    "
} else {
    $Host.UI.RawUI.WindowTitle = "Discord Live Voice Translator v3 Turbo - Auto Installer"
    $Banner = "  DISCORD LIVE VOICE TRANSLATOR v3 TURBO - AUTO INSTALLER (EN)  "
    $Step1 = "[1/3] Checking Python runtime environment..."
    $Step1Dl = "      Python not found. Downloading official Python 3.12 silently (~1-2 min)..."
    $Step1Ok = "      Runtime environment is ready!"
    $Step2 = "[2/3] Installing audio engines & neural voice translation modules..."
    $Step2Ok = "      All speech and neural voice modules are ready!"
    $Step3 = "[3/3] Creating Desktop shortcut..."
    $ShortcutName = "Discord Voice Translator v3.lnk"
    $ShortcutDesc = "Discord Live Voice Translator v3 Turbo (US <-> TR)"
    $DoneMsg = "  SETUP COMPLETE! Launching Discord Live Voice Translator v3... "
}

Clear-Host
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host $Banner -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

function Find-WorkingPython {
    $pyCmd = Get-Command py -ErrorAction SilentlyContinue
    if ($pyCmd) {
        $testOut = & py -3 -c "import sys, tkinter; print(sys.executable)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $testOut -and (Test-Path $testOut.Trim())) {
            return $testOut.Trim()
        }
    }

    $candidates = @()
    if ($env:LOCALAPPDATA) {
        $candidates += Get-ChildItem -Path "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending
    }
    $candidates += Get-ChildItem -Path "C:\Program Files\Python3*\python.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending

    foreach ($c in $candidates) {
        $testOut = & $c.FullName -c "import sys, tkinter; print(sys.executable)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $testOut) {
            return $c.FullName
        }
    }
    return $null
}

Write-Host $Step1 -ForegroundColor Yellow
$PythonExe = Find-WorkingPython

if (-not $PythonExe) {
    Write-Host $Step1Dl -ForegroundColor Gray
    $InstallerUrl = "https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe"
    $TempInstaller = Join-Path $env:TEMP "discord_translator_v3_python_setup.exe"

    try {
        $ProgressPreference = 'SilentlyContinue'
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $InstallerUrl -OutFile $TempInstaller -UseBasicParsing
        Start-Process -FilePath $TempInstaller -ArgumentList "/quiet InstallAllUsers=0 PrependPath=1 Include_test=0 Include_tcltk=1" -Wait | Out-Null
        Remove-Item $TempInstaller -Force -ErrorAction SilentlyContinue
    } catch {
        & winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements --silent
    }
    $PythonExe = Find-WorkingPython
}

if (-not $PythonExe) {
    Write-Host "[ERROR] Could not install Python runtime automatically. Please check your internet connection." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

$PythonDir = Split-Path -Parent $PythonExe
$PythonwExe = Join-Path $PythonDir "pythonw.exe"
if (-not (Test-Path $PythonwExe)) { $PythonwExe = $PythonExe }
[System.IO.File]::WriteAllText($PyPathFile, $PythonwExe, (New-Object System.Text.UTF8Encoding $false))
Write-Host $Step1Ok -ForegroundColor Green

Write-Host ""
Write-Host $Step2 -ForegroundColor Yellow
& $PythonExe -c "import sounddevice, soundfile, numpy, speech_recognition, edge_tts, requests" 2>$null
if ($LASTEXITCODE -ne 0) {
    & $PythonExe -m pip install --upgrade pip --quiet 2>$null
    & $PythonExe -m pip install --upgrade sounddevice soundfile numpy SpeechRecognition edge-tts requests --quiet
} else {
    & $PythonExe -m pip install --upgrade edge-tts --quiet 2>$null
}
Write-Host $Step2Ok -ForegroundColor Green

Write-Host ""
Write-Host $Step3 -ForegroundColor Yellow
try {
    $DesktopPath = [Environment]::GetFolderPath("Desktop")
    $ShortcutFile = Join-Path $DesktopPath $ShortcutName
    $WshShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut($ShortcutFile)
    $Shortcut.TargetPath = $PythonwExe
    $Shortcut.Arguments = "`"$GuiPath`" --lang $Lang"
    $Shortcut.WorkingDirectory = $SrcDir
    $Shortcut.Description = $ShortcutDesc
    if (Test-Path $IconPath) { $Shortcut.IconLocation = "$IconPath,0" }
    $Shortcut.Save()
} catch {}

Write-Host ""
Write-Host "================================================================" -ForegroundColor Green
Write-Host $DoneMsg -ForegroundColor Green
Write-Host "================================================================" -ForegroundColor Green

Start-Process -FilePath $PythonwExe -ArgumentList "`"$GuiPath`" --lang $Lang" -WorkingDirectory $SrcDir
Start-Sleep -Seconds 2
