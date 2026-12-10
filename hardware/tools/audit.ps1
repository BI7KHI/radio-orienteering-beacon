# audit.ps1 -- schematic audit: ERC + component / footprint / LCSC standardisation
#   .\hardware\tools\audit.ps1
# Outputs: hardware\docs\AUDIT.md  and prints the ERC summary.
# ASCII-only comments (PowerShell 5.1 misparses UTF-8 .ps1 without BOM).

param(
    [string]$Session = '499645f0-570a-4394-b886-5a56842c733a'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
$py = 'C:\Users\Admin\.dsh\dsh-runtimes\dsh-next-primary-runtime\dependencies\python\python.exe'

# 1) ERC (schematic wide) + netlist sanity
$erc = & $exe invoke --session $Session --code-file (Join-Path $root 'hardware\tools\audit.js') --timeout 240000 | Out-String
$line = ($erc -split "`n" | Where-Object { $_.Trim().StartsWith('{') } | Select-Object -First 1)
$o = $line | ConvertFrom-Json
if ($o.ok) {
    "ERC total=$($o.value.erc.total) errors=$($o.value.erc.errors)"
    $o.value.erc.byRule.PSObject.Properties | ForEach-Object { "   $($_.Name) = $($_.Value)" }
} else { "ERC FAILED: $($o.error.message)" }

# 2) per-component properties (authoritative for footprint / LCSC)
$props = & $exe invoke --session $Session --code-file (Join-Path $root 'lceda-harness\probes\dump_props.js') --timeout 240000 | Out-String
$pobj = (($props -split "`n" | Where-Object { $_.Trim().StartsWith('{') } | Select-Object -First 1) | ConvertFrom-Json)
$pobj.value | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 (Join-Path $root 'hardware\docs\_props.json')

# 3) markdown report
& $py (Join-Path $root 'hardware\tools\build_audit.py')
