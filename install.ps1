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

function Install-Antigravity {
    Write-Host "Antigravity (use /human-touch):"
    Copy-Skill (Join-Path $HomeDir ".gemini\config\skills")
    Copy-Skill (Join-Path $HomeDir ".gemini\antigravity\skills")   # older builds
}

function Install-Codex {
    Write-Host "OpenAI Codex (use `$human-touch):"
    Copy-Skill (Join-Path $HomeDir ".agents\skills")
    Copy-Skill (Join-Path $HomeDir ".codex\skills")
}

function Build-Zip {
    Write-Host "Zip for Claude app and ChatGPT upload:"
    $Py = $null
    foreach ($c in @("py", "python", "python3")) {
        if (Get-Command $c -ErrorAction SilentlyContinue) { $Py = $c; break }
    }
    $Dist = Join-Path $Here "dist"
    New-Item -ItemType Directory -Force -Path $Dist | Out-Null
    $Zip = Join-Path $Dist "human-touch.zip"
    if ($Py) {
        # Same layout as scripts/build.sh: one top-level human-touch/ folder, forward slashes.
        $Code = @"
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for r, d, f in os.walk(src):
        d[:] = sorted(x for x in d if x != '__pycache__')
        for n in sorted(f):
            if n.endswith('.pyc'):
                continue
            full = os.path.join(r, n)
            arc = 'human-touch/' + os.path.relpath(full, src).replace(os.sep, '/')
            info = zipfile.ZipInfo(arc, (2026, 1, 1, 0, 0, 0))
            info.external_attr = (0o100000 | (0o755 if n.endswith(('.py', '.sh')) else 0o644)) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, open(full, 'rb').read())
print('  OK', out)
"@
        & $Py -c $Code $Src $Zip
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
