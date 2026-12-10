# render.ps1 -- visual bridge for the ARDF schematic
# Renders one page of the open LCEDA project to a PNG so an agent can LOOK at it.
#
#   .\hardware\tools\render.ps1 -Page P1
#   .\hardware\tools\render.ps1 -Page P3 -Out C:\tmp\P3.png
#
# ASCII-only comments (PowerShell 5.1 misparses UTF-8 .ps1 without BOM).

param(
    [Parameter(Mandatory = $true)][string]$Page,
    [string]$Out,
    [string]$Session = '499645f0-570a-4394-b886-5a56842c733a'
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $Out) { $Out = Join-Path $root "hardware\docs\$Page-render.png" }
$outFull = [System.IO.Path]::GetFullPath($Out)

$tmp = Join-Path $env:TEMP ("render-" + $Page + "-" + [guid]::NewGuid().ToString('N').Substring(0, 8) + ".js")
$js = @'
const A = { page: "__PAGE__", out: "__OUT__" };
const args = A;
const pageName = A.page, out = A.out;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === pageName);
if (!page) throw new Error('page not found: ' + pageName);
await eda.dmt_EditorControl.openDocument(page.uuid);
const ready = await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000);
try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch (e) {}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('settle-' + Date.now(), 2600, r));
const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
if (!img) throw new Error('no image returned');
const saved = await eda.sys_FileSystem.saveFileToFileSystem(out, img);
return { ok: true, page: pageName, ready, size: img.size || null, saved, out };
'@
$js = $js.Replace('__PAGE__', $Page).Replace('__OUT__', ($outFull -replace '\\', '\\\\'))
Set-Content -Path $tmp -Value $js -Encoding UTF8

$exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
try {
    & $exe invoke --session $Session --code-file $tmp --timeout 120000 --ext-uuid eda | Out-String
}
finally {
    Remove-Item $tmp -Force -ErrorAction SilentlyContinue
}

if (Test-Path $outFull) {
    "rendered: $outFull ($((Get-Item $outFull).Length) bytes)"
} else {
    throw "render failed: $outFull not created"
}
