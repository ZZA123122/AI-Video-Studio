# Launch Remotion Studio Live Preview (uses portable tools/ if present, otherwise system PATH)
$root = $PSScriptRoot
$portableNode = Join-Path $root "tools\node"
$portableFfmpeg = Join-Path $root "tools\ffmpeg\bin"

if (Test-Path $portableFfmpeg) { $env:PATH = "$portableFfmpeg;$env:PATH" }
if (Test-Path $portableNode) { $env:PATH = "$portableNode;$env:PATH" }

Set-Location (Join-Path $root "studio-web")
npm run studio
