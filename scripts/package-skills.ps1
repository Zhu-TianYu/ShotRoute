$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$sourceRoot = Join-Path $repoRoot 'skills'
$distRoot = Join-Path $repoRoot 'dist'
New-Item -ItemType Directory -Force -Path $distRoot | Out-Null
$archive = Join-Path $distRoot 'shotroute-codex-skills.zip'
Push-Location $sourceRoot
try {
    Compress-Archive -Path @('storyboard-video', 'shot-cost-router') -DestinationPath $archive -Force
}
finally {
    Pop-Location
}
Write-Output $archive
