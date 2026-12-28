$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path $repoRoot 'skills/shotroute'
$license = Join-Path $repoRoot 'LICENSE'
$distRoot = Join-Path $repoRoot 'dist'
New-Item -ItemType Directory -Force -Path $distRoot | Out-Null
$archive = Join-Path $distRoot 'shotroute-codex-skills.zip'
Compress-Archive -LiteralPath @($source, $license) -DestinationPath $archive -Force
Write-Output $archive
