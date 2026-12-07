param(
    [string]$Lang = ""
)

$ScriptsDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptsDir
$SrcDir = Join-Path $RootDir "src"
if (-not (Test-Path $SrcDir)) {
    $SrcDir = $ScriptsDir
}

$PyPathFile = Join-Path $ScriptsDir "python_path.txt"
$GuiPath = Join-Path $SrcDir "translator_app.pyw"

if (-not (Test-Path $PyPathFile)) {
    $TrBat = Join-Path $RootDir "1_TR_Kurulumu_Baslat.bat"
    $EnBat = Join-Path $RootDir "1_US_Start_Setup.bat"
    $SingleTr = Join-Path $RootDir "1_Kurulumu_Baslat.bat"
    $SingleEn = Join-Path $RootDir "1_Start_Setup.bat"

    if ($Lang -eq "en" -and (Test-Path $EnBat)) { Start-Process -FilePath $EnBat; exit }
    if (Test-Path $TrBat) { Start-Process -FilePath $TrBat; exit }
    if (Test-Path $SingleTr) { Start-Process -FilePath $SingleTr; exit }
    if (Test-Path $SingleEn) { Start-Process -FilePath $SingleEn; exit }
    exit
}

$PythonwExe = (Get-Content -Path $PyPathFile -Encoding UTF8 | Select-Object -First 1).Trim()
if (Test-Path $PythonwExe) {
    $ArgStr = "`"$GuiPath`""
    if ($Lang -in @("tr", "en")) {
        $ArgStr = "`"$GuiPath`" --lang $Lang"
    }
    Start-Process -FilePath $PythonwExe -ArgumentList $ArgStr -WorkingDirectory $SrcDir
}
