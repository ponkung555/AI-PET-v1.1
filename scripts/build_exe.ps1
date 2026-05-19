$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

python .\scripts\create_icon.py

python -m PyInstaller `
  --noconfirm `
  --clean `
  --onefile `
  --windowed `
  --name "AI PET" `
  --icon ".\assets\ai_pet.ico" `
  ".\little_ai_desktop.py"

Write-Host "Built: $ProjectRoot\dist\AI PET.exe"
