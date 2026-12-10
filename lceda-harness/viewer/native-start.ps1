# native-start.ps1 - bring up the CDP path for in-DSH PCB editing.
#   1) ensure LCEDA is running with --remote-debugging-port
#   2) ensure the CDP bridge (cdp.mjs) is listening
param(
    [int]$CdpPort = 9222,
    [int]$BridgePort = 7800,
    [string]$Exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
)
$ErrorActionPreference = 'Continue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

function Test-Port($port) {
    try { return (Test-NetConnection -ComputerName 127.0.0.1 -Port $port -InformationLevel Quiet -WarningAction SilentlyContinue) }
    catch { return $false }
}

if (-not (Test-Port $CdpPort)) {
    "starting LCEDA with --remote-debugging-port=$CdpPort ..."
    Start-Process -FilePath $Exe -ArgumentList "--remote-debugging-port=$CdpPort" -WindowStyle Minimized
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 800
        if (Test-Port $CdpPort) { break }
    }
}
if (-not (Test-Port $CdpPort)) { "ERROR: CDP port $CdpPort not listening"; exit 1 }
"CDP ok: http://127.0.0.1:$CdpPort/json/list"

if (-not (Test-Port $BridgePort)) {
    "starting CDP bridge on $BridgePort ..."
    Start-Process -FilePath 'node' -ArgumentList (Join-Path $here 'cdp.mjs'), '--port', $BridgePort, '--cdp', $CdpPort -WindowStyle Hidden
    for ($i = 0; $i -lt 20; $i++) {
        Start-Sleep -Milliseconds 500
        if (Test-Port $BridgePort) { break }
    }
}
if (-not (Test-Port $BridgePort)) { "ERROR: bridge port $BridgePort not listening"; exit 1 }
"bridge ok: http://127.0.0.1:$BridgePort/native"
