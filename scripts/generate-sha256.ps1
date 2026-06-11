# Generate SHA256 checksums for PDF Craft release assets.
# Usage:
#   .\scripts\generate-sha256.ps1
#   .\scripts\generate-sha256.ps1 -Version 1.2.0 -DistDir dist -OutputFile SHA256.txt

param(
    [string]$Version = "1.2.0",
    [string]$DistDir = "dist",
    [string]$OutputFile = "SHA256.txt"
)

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$distPath = Join-Path $root $DistDir
$outPath = Join-Path $root $OutputFile

if (-not (Test-Path $distPath)) {
    Write-Error "Directory not found: $distPath. Build the release first (.\build.bat)."
}

$patterns = @("*.exe", "*.zip", "*.7z")
$files = @()
foreach ($pattern in $patterns) {
    $files += Get-ChildItem -Path $distPath -Filter $pattern -File -ErrorAction SilentlyContinue
}
$files = $files | Sort-Object Name -Unique

if ($files.Count -eq 0) {
    Write-Error "No release assets (*.exe, *.zip, *.7z) found in $distPath"
}

$lines = @(
    "# PDF Craft v$Version - SHA256 checksums",
    "# Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss K')",
    "# Verify: see docs/TRUST.md",
    ""
)

foreach ($file in $files) {
    $hash = (Get-FileHash -Path $file.FullName -Algorithm SHA256).Hash
    $relative = Join-Path $DistDir $file.Name
    $lines += "$hash  $relative"
    Write-Host ("{0}  {1}" -f $hash, $relative)
}

$lines += ""
Set-Content -Path $outPath -Value $lines -Encoding UTF8
Write-Host ""
Write-Host "Wrote $($files.Count) hash(es) to $OutputFile"
