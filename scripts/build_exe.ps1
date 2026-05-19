$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

python .\scripts\create_icon.py

$pyinstallerArgs = @(
  "--noconfirm",
  "--clean",
  "--onefile",
  "--windowed",
  "--name", "AI PET",
  "--icon", ".\assets\ai_pet.ico"
)

python -c "import pystray, PIL" 2>$null
$trayAvailable = $LASTEXITCODE -eq 0
if ($trayAvailable) {
  $pyinstallerArgs += @(
    "--collect-submodules", "pystray",
    "--hidden-import", "PIL"
  )
}

$pyinstallerArgs += ".\little_ai_desktop.py"

python -m PyInstaller @pyinstallerArgs

Write-Host "Built: $ProjectRoot\dist\AI PET.exe"
