# LCG09 film with the detailed parts, into a new folder. Waits for the other film renders; never stops anything.
# Safe to run again: finished pictures are kept. The desk pictures show only the approved master, so they are copied from Desk.
param([string]$Out = "$PSScriptRoot\..\v002", [int]$W = 1280, [int]$H = 720, [int]$N = 40)
$film = Split-Path $PSScriptRoot
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
New-Item -ItemType Directory -Force "$Out\Frames", "$Out\Extra", "$Out\logs" | Out-Null
$Out = (Resolve-Path $Out).Path
if (-not (Test-Path "$Out\Desk")) { Copy-Item "$film\Desk" "$Out\Desk" -Recurse }
while (@(Get-CimInstance Win32_Process | Where-Object { ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'render_film(0[57]|_0304)\.ps1') -or ($_.Name -eq 'blender.exe' -and $_.CommandLine -match ' -b ') }).Count) { Start-Sleep 30 }
foreach ($x in 'under,all', 'pad,all', 'press,all', 'press,extra', 'kb,all', 'kb,extra', 'map,all') {
  $world, $what = $x.Split(',')
  $dir = if ($what -eq 'all') { "$Out\Frames" } else { "$Out\Extra" }
  foreach ($try in 1..3) {
    $t0 = Get-Date
    & $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film.py" -- $world $dir $what $W $H $N *> "$Out\logs\${world}_$what.log"
    $code = $LASTEXITCODE
    "$world $what exit $code, $([int]((Get-Date) - $t0).TotalSeconds) s, $((Get-ChildItem "$Out\Frames").Count) of 930 film and $((Get-ChildItem "$Out\Extra").Count) of 113 extra pictures" | Tee-Object -Append "$Out\logs\render.log"
    if (-not $code) { break }
  }
}
