# sync-skill.ps1 -- mirror skills/hardware-selection (repo, source of truth)
#                 <-> %USERPROFILE%\.dsh\skills\hardware-selection (installed)
#
# Usage:
#   .\tools\sync-skill.ps1 -Action diff    # show differences
#   .\tools\sync-skill.ps1 -Action push    # repo -> installed
#   .\tools\sync-skill.ps1 -Action pull    # installed -> repo
#
# ASCII-only comments: PowerShell 5.1 misparses UTF-8 .ps1 without BOM.

param(
    [ValidateSet('diff', 'push', 'pull')]
    [string]$Action = 'diff',
    [string]$Name = 'hardware-selection'
)

$ErrorActionPreference = 'Stop'
$repo = Join-Path (Split-Path -Parent $PSScriptRoot) "skills\$Name"
$dest = Join-Path $env:USERPROFILE ".dsh\skills\$Name"

if (-not (Test-Path $repo)) { throw "repo source missing: $repo" }
if (-not (Test-Path $dest)) { throw "installed skill missing: $dest (create it first)" }

function Get-Snapshot([string]$root) {
    $map = @{}
    Get-ChildItem -Path $root -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($root.Length).TrimStart('\')
        $map[$rel] = (Get-FileHash $_.FullName -Algorithm SHA256).Hash
    }
    return $map
}

$src = Get-Snapshot $repo
$dst = if (Test-Path $dest) { Get-Snapshot $dest } else { @{} }

$all = @($src.Keys) + @($dst.Keys) | Sort-Object -Unique

switch ($Action) {
    'diff' {
        $n = 0
        foreach ($k in $all) {
            $a = if ($src.ContainsKey($k)) { $src[$k] } else { '<missing>' }
            $b = if ($dst.ContainsKey($k)) { $dst[$k] } else { '<missing>' }
            if ($a -ne $b) {
                $n++
                "{0,-55} repo={1} installed={2}" -f $k, $a.Substring(0, [Math]::Min(8, $a.Length)), $b.Substring(0, [Math]::Min(8, $b.Length))
            }
        }
        if ($n -eq 0) { "in sync ($($all.Count) files)" } else { "$n file(s) differ" }
    }
    'push' {
        # mirror: delete extra files in dest, copy all from repo
        foreach ($k in $dst.Keys) {
            if (-not $src.ContainsKey($k)) {
                Remove-Item (Join-Path $dest $k) -Force
                "removed $k"
            }
        }
        Copy-Item (Join-Path $repo '*') $dest -Recurse -Force
        "pushed $(($src.Keys).Count) file(s) -> $dest"
    }
    'pull' {
        foreach ($k in $src.Keys) {
            if (-not $dst.ContainsKey($k)) {
                Remove-Item (Join-Path $repo $k) -Force
                "removed $k"
            }
        }
        Copy-Item (Join-Path $dest '*') $repo -Recurse -Force
        "pulled $(($dst.Keys).Count) file(s) -> $repo"
    }
}
