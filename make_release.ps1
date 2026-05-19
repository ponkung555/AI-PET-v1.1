$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "Cleaning old build artifacts..."
$pathsToClean = @(
  ".\build",
  ".\dist",
  ".\AI PET.spec",
  ".\Little AI Desktop.spec",
  ".\dist\Little AI Desktop.exe",
  ".\assets\little_ai_desktop.ico"
)

foreach ($path in $pathsToClean) {
  if (Test-Path -LiteralPath $path) {
    Remove-Item -LiteralPath $path -Recurse -Force
  }
}

Write-Host "Checking Python source..."
python -m py_compile .\little_ai_desktop.py

Write-Host "Building release executable..."
& .\scripts\build_exe.ps1

Write-Host ""
Write-Host "Release ready: $ProjectRoot\dist\AI PET.exe"
