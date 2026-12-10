# flow.ps1 - one-shot startup for the lceda-eda workflow.
#   1) LCEDA running with CDP (visible window, mirrorable)
#   2) viewer dashboard (7799) + CDP bridge (7800)
#   3) open the project visibly and point the bridge at its window
# usage:
#   powershell -File flow.ps1 -Project "C:/path/proj.eprj2"
#   powershell -File flow.ps1                      # only ensure services
param(
    [string]$Project = '',
    [int]$CdpPort = 9222,
    [int]$BridgePort = 7800,
    [int]$ViewerPort = 7799,
    [string]$Exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
)
$ErrorActionPreference = 'Continue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here

function Test-Port($port) {
    try { return (Test-NetConnection -ComputerName 127.0.0.1 -Port $port -InformationLevel Quiet -WarningAction SilentlyContinue) }
    catch { return $false }
}
function Wait-Port($port, $tries, $ms) {
    for ($i = 0; $i -lt $tries; $i++) { if (Test-Port $port) { return $true }; Start-Sleep -Milliseconds $ms }
    return (Test-Port $port)
}

# 1) LCEDA with CDP
if (-not (Test-Port $CdpPort)) {
    "starting LCEDA with --remote-debugging-port=$CdpPort ..."
    Start-Process -FilePath $Exe -ArgumentList "--remote-debugging-port=$CdpPort" -WindowStyle Minimized
    if (-not (Wait-Port $CdpPort 40 800)) { "ERROR: CDP not listening"; exit 1 }
}
"CDP    : http://127.0.0.1:$CdpPort  (ok)"

# 2) dashboard + bridge
if (-not (Test-Port $ViewerPort)) {
    "starting viewer on $ViewerPort ..."
    Start-Process -FilePath 'node' -ArgumentList (Join-Path $here 'server.mjs'), '--port', $ViewerPort -WindowStyle Hidden
    [void](Wait-Port $ViewerPort 20 500)
}
"viewer : http://127.0.0.1:$ViewerPort  (ok=$([bool](Test-Port $ViewerPort)))"

if (-not (Test-Port $BridgePort)) {
    "starting CDP bridge on $BridgePort ..."
    Start-Process -FilePath 'node' -ArgumentList (Join-Path $here 'cdp.mjs'), '--port', $BridgePort, '--cdp', $CdpPort -WindowStyle Hidden
    [void](Wait-Port $BridgePort 20 500)
}
"bridge : http://127.0.0.1:$BridgePort  (ok=$([bool](Test-Port $BridgePort)))"

# 3) open the project visibly so the panel can mirror the real window
$match = ''
if ($Project) {
    $path = $Project.Replace('\', '/')
    $match = [IO.Path]::GetFileNameWithoutExtension($path)
    $before = @()
    try { $before = (Invoke-RestMethod -Uri "http://127.0.0.1:$CdpPort/json/list" -TimeoutSec 5 | Where-Object { $_.type -eq 'page' } | ForEach-Object { $_.id }) } catch {}
    $open = & $Exe open --path $path 2>&1 | Out-String
    "open   : $($open.Trim())"
    Start-Sleep -Seconds 3
    # the freshly opened window is the new page target
    try {
        $after = Invoke-RestMethod -Uri "http://127.0.0.1:$CdpPort/json/list" -TimeoutSec 5 | Where-Object { $_.type -eq 'page' }
        $new = $after | Where-Object { $before -notcontains $_.id }
        if ($new) {
            $targetId = ($new | Select-Object -Last 1).id
            "new target: $targetId"
        }
    } catch {}
}

# 4) point the bridge at the project window (title contains the project name)
if (Test-Port $BridgePort) {
    $ok = $false
    for ($i = 0; $i -lt 20 -and -not $ok; $i++) {
        try {
            if ($match) {
                $sel = Invoke-RestMethod -Uri "http://127.0.0.1:$BridgePort/select" -Method Post -ContentType 'application/json' -Body (@{ match = $match } | ConvertTo-Json -Compress) -TimeoutSec 8
            } elseif ($targetId) {
                $sel = Invoke-RestMethod -Uri "http://127.0.0.1:$BridgePort/select" -Method Post -ContentType 'application/json' -Body (@{ id = $targetId } | ConvertTo-Json -Compress) -TimeoutSec 8
            } else {
                $t = Invoke-RestMethod -Uri "http://127.0.0.1:$BridgePort/targets" -TimeoutSec 8
                "target : $($t.current.title)"
                $ok = $true
                break
            }
            "target : $($sel.current.title)"
            $ok = $true
        } catch {
            Start-Sleep -Seconds 1
        }
    }
    if (-not $ok) { "target: select failed (window title never contained '$match')" }

    # dismiss the "new version" modal that blocks the canvas after project load
    if ($ok) {
        $last = ''
        for ($k = 0; $k -lt 10; $k++) {
            Start-Sleep -Seconds 1
            try {
                $d = Invoke-RestMethod -Uri "http://127.0.0.1:$BridgePort/dismiss" -Method Post -TimeoutSec 8
                $last = $d.result
                if ($last -eq 'clicked') { "dismiss : clicked" }
            } catch { }
        }
        if (-not $last) { "dismiss : unavailable" }
    }
}

""
"watch tab : http://127.0.0.1:$ViewerPort/"
"live  tab : http://127.0.0.1:$BridgePort/native"
