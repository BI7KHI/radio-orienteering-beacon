# sync.ps1 - copy skill files between the repo copy and the installed skill.
#   push : repo -> ~/.dsh/skills/lceda-eda
#   pull : ~/.dsh/skills/lceda-eda -> repo
#   diff : compare only
param(
    [ValidateSet('push', 'pull', 'diff')]
    [string]$Direction = 'diff',
    [string]$Repo = (Join-Path $PSScriptRoot '..'),
    [string]$Installed = (Join-Path $env:USERPROFILE '.dsh\skills\lceda-eda')
)
$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path $Repo).Path
$files = @('SKILL.md', 'PLAYBOOK.md', 'rules.json', 'observations.jsonl', 'tools\obs.py')

function Compare-One($name) {
    $a = Join-Path $Repo $name
    $b = Join-Path $Installed $name
    $ea = Test-Path $a; $eb = Test-Path $b
    if (-not $ea -and -not $eb) { return "  = $name (both absent)" }
    if ($ea -and -not $eb) { return "  + $name (repo only)" }
    if (-not $ea -and $eb) { return "  - $name (installed only)" }
    $ha = (Get-FileHash $a -Algorithm SHA256).Hash
    $hb = (Get-FileHash $b -Algorithm SHA256).Hash
    if ($ha -eq $hb) { return "  = $name" } else { return "  ! $name differs" }
}

if (-not (Test-Path $Installed)) { New-Item -ItemType Directory -Force -Path $Installed | Out-Null }

switch ($Direction) {
    'diff' {
        "repo      : $Repo"
        "installed : $Installed"
        foreach ($f in $files) { Compare-One $f }
    }
    'push' {
        foreach ($f in $files) {
            $src = Join-Path $Repo $f
            if (-not (Test-Path $src)) { continue }
            $dst = Join-Path $Installed $f
            New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
            Copy-Item $src $dst -Force
            "pushed $f"
        }
    }
    'pull' {
        foreach ($f in $files) {
            $src = Join-Path $Installed $f
            if (-not (Test-Path $src)) { continue }
            $dst = Join-Path $Repo $f
            New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
            Copy-Item $src $dst -Force
            "pulled $f"
        }
    }
}
