# Documentary Skill - one-time setup (Windows). Installs only what is missing.
#   powershell -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot

function Have($cmd) { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

Write-Host "== 1/4 programs (winget)"
if (-not (Have "ffmpeg")) { winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements }
if (-not (Have "node"))   { winget install --id OpenJS.NodeJS.LTS -e --accept-source-agreements --accept-package-agreements }
if (-not (Have "python")) { winget install --id Python.Python.3.13 -e --accept-source-agreements --accept-package-agreements }
# refresh PATH for this window
$env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")

Write-Host "== 2/4 python packages"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Write-Host "== 3/4 video engine (Remotion) in template/"
Push-Location template
npm install --no-audit --no-fund
Pop-Location

Write-Host "== 4/4 check"
python -I scripts/project.py doctor
Write-Host "Optional: thumbnail cut-outs need  python -m pip install ""rembg[cpu]""  (downloads a 170 MB model on first use)."
