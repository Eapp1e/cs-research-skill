param(
    [ValidateSet("antigravity", "claude", "codex", "cursor")]
    [string]$Target = "antigravity",
    [string]$Workspace = ""
)

$ErrorActionPreference = "Stop"
$SourceSkill = Join-Path $PSScriptRoot "skills\cs-research-skill"

if (-not (Test-Path $SourceSkill)) {
    Write-Error "Skill source directory not found: $SourceSkill"
}

switch ($Target) {
    "antigravity" {
        if ($Workspace) {
            $DestRoot = Join-Path $Workspace ".agents\skills"
        } else {
            $DestRoot = Join-Path $env:USERPROFILE ".gemini\config\skills"
        }
    }
    "claude" {
        $DestRoot = if ($Workspace) { Join-Path $Workspace ".claude\skills" } else { Join-Path $env:USERPROFILE ".claude\skills" }
    }
    "codex" {
        $CodexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE ".codex" }
        $DestRoot = Join-Path $CodexHome "skills"
    }
    "cursor" {
        $DestRoot = if ($Workspace) { Join-Path $Workspace ".cursor\skills" } else { Join-Path $env:USERPROFILE ".cursor\skills" }
    }
}

$DestSkill = Join-Path $DestRoot "cs-research-skill"
New-Item -ItemType Directory -Force -Path $DestRoot | Out-Null
if (Test-Path $DestSkill) {
    Remove-Item -Recurse -Force $DestSkill
}
Copy-Item -Recurse -Force $SourceSkill $DestSkill
Write-Host "Installed cs-research-skill to: $DestSkill" -ForegroundColor Green
