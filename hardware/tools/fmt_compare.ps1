$exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
$root = 'C:\Users\Admin\Desktop\radio-orienteering-beacon'
$sch = "$root\hardware\eda\ARDF-Beacon-HW\sch\Schematic1"
$out = "$root\hardware\docs\_work\_fmtcompare"
New-Item -ItemType Directory -Force -Path "$out\old" | Out-Null
New-Item -ItemType Directory -Force -Path "$out\cur" | Out-Null
$pages = 'P1_BMS','P2_Power','P3_MCU','P4_Synth','P5_PA_3V5','P6_Antenna'
foreach ($p in $pages) {
  git -C $root show "HEAD~1:hardware/eda/ARDF-Beacon-HW/sch/Schematic1/$p.esch2" > "$out\old\$p.esch2"
  & $exe format validate --file "$out\old\$p.esch2" 2>&1 | Out-File -Encoding utf8 "$out\old\$p.json"
  & $exe format validate --file "$sch\$p.esch2" 2>&1 | Out-File -Encoding utf8 "$out\cur\$p.json"
  Write-Host "done $p"
}
