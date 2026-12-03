# Human Touch installer for Windows (PowerShell 5.1 or 7+).
# Copies the skill into Claude Code, Antigravity and Codex skill folders, and builds
# dist\human-touch.zip for uploading to the Claude app and ChatGPT.
#
# Usage (from the repository folder):
#   powershell -ExecutionPolicy Bypass -File .\install.ps1              # everything
#   powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target claude
#   ... -Target antigravity | codex | zip | all
param(
    [ValidateSet("all", "claude", "antigravity", "codex", "zip")]
    [string]$Target = "all"
)
$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Src = Join-Path $Here "skills\human-touch"
$HomeDir = [Environment]::GetFolderPath("UserProfile")

function Copy-Skill([string]$Dest) {
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    $To = Join-Path $Dest "human-touch"
    if (Test-Path $To) { Remove-Item -Recurse -Force $To }
    Copy-Item -Recurse -Path $Src -Destination $To
    Get-ChildItem -Recurse -Path $To -Include "__pycache__" -Directory | Remove-Item -Recurse -Force
    Write-Host "  OK $To"
}

function Install-Claude {
    Write-Host "Claude Code (use /human-touch):"
    Copy-Skill (Join-Path $HomeDir ".claude\skills")
}

# Remove a copy left by an older installer in a legacy folder, so the skill isn't listed twice.
function Remove-Old([string]$Dir) {
    $Old = Join-Path $Dir "human-touch"
    if (Test-Path (Join-Path $Old "SKILL.md")) {
        Remove-Item -Recurse -Force $Old
        Write-Host "  removed old duplicate: $Old"
    }
}

function Install-Antigravity {
    Write-Host "Antigravity app, IDE and CLI (use /human-touch):"
    Copy-Skill (Join-Path $HomeDir ".gemini\config\skills")       # shared by the app, IDE and CLI
    Remove-Old (Join-Path $HomeDir ".gemini\antigravity\skills")  # legacy: the IDE would list it twice
}

function Install-Codex {
    Write-Host "OpenAI Codex (use `$human-touch):"
    Copy-Skill (Join-Path $HomeDir ".agents\skills")
    Remove-Old (Join-Path $HomeDir ".codex\skills")                # older folder: would show it twice
}

function Build-Zip {
    Write-Host "Zip for Claude app and ChatGPT upload:"
    $Py = $null
    foreach ($c in @("py", "python", "python3")) {
        if (Get-Command $c -ErrorAction SilentlyContinue) { $Py = $c; break }
    }
    if ($Py) {
        & $Py (Join-Path $Here "scripts\build.py")   # same build as Linux/macOS: zips + SHA256SUMS
    } else {
        Write-Host "  Python not found; the prebuilt zip is in docs\downloads\human-touch.zip"
    }
}

switch ($Target) {
    "claude" { Install-Claude }
    "antigravity" { Install-Antigravity }
    "codex" { Install-Codex }
    "zip" { Build-Zip }
    "all" { Install-Claude; Install-Antigravity; Install-Codex; Build-Zip }
}
Write-Host "Done. Restart the app or start a new chat so the skill is picked up."
Write-Host "Check the install with:  python $HomeDir\.claude\skills\human-touch\scripts\doctor.py"
