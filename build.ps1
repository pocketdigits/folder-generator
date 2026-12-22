# Builds the app with PyInstaller and the installer with Inno Setup.
# Usage: powershell -ExecutionPolicy Bypass -File build.ps1 [-Python path\to\python.exe]
param([string]$Python = "python")

$root = $PSScriptRoot
# Build in a short path: Tcl/Tk files can exceed the Windows path length limit.
$tmp = Join-Path $env:TEMP "og_build"
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
New-Item -ItemType Directory $tmp | Out-Null

$iscc = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup 6 not found." }

$icon = "$root\app\ordnergenerator.ico"
& $Python -m PyInstaller --noconfirm --clean --windowed --onedir --log-level WARN `
    --name Ordnergenerator --icon $icon --add-data "$icon;." `
    --distpath "$tmp\dist" --workpath "$tmp\work" --specpath $tmp "$root\app\ordnergenerator.pyw"
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }

& $iscc /Q "/DDistDir=$tmp\dist\Ordnergenerator" "/DAppDir=$root\app" "/O$root\dist" "$root\installer\Ordnergenerator.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed." }

Remove-Item -Recurse -Force $tmp
Get-ChildItem "$root\dist" -Filter *.exe | Select-Object Name, Length
