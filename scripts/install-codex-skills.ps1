param(
    [ValidateSet('User', 'Project')]
    [string]$Scope = 'User'
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path $repoRoot 'skills/shotroute'
$base = if ($Scope -eq 'Project') { $repoRoot } else { $HOME }
$targetRoot = Join-Path $base '.agents/skills'
New-Item -ItemType Directory -Force -Path $targetRoot | Out-Null
Copy-Item -LiteralPath $source -Destination $targetRoot -Recurse -Force
Write-Output "Installed ShotRoute Skill to $(Join-Path $targetRoot 'shotroute')"
