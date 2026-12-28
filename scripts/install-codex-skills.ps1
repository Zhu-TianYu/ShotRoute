$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$sourceRoot = Join-Path $repoRoot 'skills'
$targetRoot = Join-Path $env:USERPROFILE '.agents\skills'
New-Item -ItemType Directory -Force -Path $targetRoot | Out-Null
foreach ($name in @('storyboard-video', 'shot-cost-router')) {
    Copy-Item -Path (Join-Path $sourceRoot $name) -Destination $targetRoot -Recurse -Force
}
Write-Output "Installed ShotRoute Skills to $targetRoot"
