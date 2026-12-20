# One-click Windows setup for AI Video Studio (installs everything locally inside the repo folder)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$root = $PSScriptRoot
$toolsDir = Join-Path $root "tools"
New-Item -ItemType Directory -Force -Path $toolsDir | Out-Null

# 1. Portable Node.js LTS (if node is not installed)
$nodeDir = Join-Path $toolsDir "node"
if (-not (Get-Command node -ErrorAction SilentlyContinue) -and -not (Test-Path "$nodeDir\node.exe")) {
    Write-Host "Downloading portable Node.js LTS..." -ForegroundColor Cyan
    $idx = Invoke-RestMethod "https://nodejs.org/dist/index.json"
    $lts = ($idx | Where-Object { $_.lts -ne $false } | Select-Object -First 1).version
    $zip = Join-Path $toolsDir "node.zip"
    Invoke-WebRequest -Uri "https://nodejs.org/dist/$lts/node-$lts-win-x64.zip" -OutFile $zip
    Expand-Archive -Path $zip -DestinationPath $toolsDir -Force
    Remove-Item $zip -Force
    $extracted = Get-ChildItem $toolsDir -Directory -Filter "node-*-win-x64" | Select-Object -First 1
    Rename-Item $extracted.FullName $nodeDir
}

# 2. Portable FFmpeg essentials (if ffmpeg is not installed)
$ffDir = Join-Path $toolsDir "ffmpeg"
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue) -and -not (Test-Path "$ffDir\bin\ffmpeg.exe")) {
    Write-Host "Downloading portable FFmpeg..." -ForegroundColor Cyan
    $zip = Join-Path $toolsDir "ffmpeg.zip"
    Invoke-WebRequest -Uri "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" -OutFile $zip
    Expand-Archive -Path $zip -DestinationPath $toolsDir -Force
    Remove-Item $zip -Force
    $extracted = Get-ChildItem $toolsDir -Directory -Filter "ffmpeg-*" | Select-Object -First 1
    Rename-Item $extracted.FullName $ffDir
}

if (Test-Path "$ffDir\bin") { $env:PATH = "$ffDir\bin;$env:PATH" }
if (Test-Path $nodeDir) { $env:PATH = "$nodeDir;$env:PATH" }

# 3. Python virtualenv & open-source media pipeline packages
$venvPy = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPy)) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    python -m venv (Join-Path $root ".venv")
}
& $venvPy -m pip install --upgrade pip
& (Join-Path $root ".venv\Scripts\pip.exe") install -r (Join-Path $root "requirements.txt")

# 4. Install Remotion Studio dependencies
Write-Host "Installing Remotion Studio packages..." -ForegroundColor Cyan
Push-Location (Join-Path $root "studio-web")
npm install --no-audit --no-fund
Pop-Location

Write-Host "`nSetup complete! Run .\start-preview.ps1 to open Remotion Studio at http://localhost:3000" -ForegroundColor Green
