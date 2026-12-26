# LCG03 + LCG04 film with the detailed parts, into a new folder. Waits for the LCG05 and LCG07 renders; never stops anything.
# Safe to run again: finished pictures are kept. The desk shots show only the approved master, so they are copied from Frames24.
param([string]$Out = "$PSScriptRoot\..\Frames24_v003", [int]$W = 1280, [int]$H = 720, [int]$N = 40,
  [string]$Shots = '02A,02B,02C,02D,02E,02F,03,04A,04B,04C,05A,05B,05C,05D,06,07A,07B,07C,07D,08,09A,09B,09C,10A,10B,10C,10D')
$F = Split-Path $PSScriptRoot
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
New-Item -ItemType Directory -Force $Out, "$Out\logs" | Out-Null
$Out = (Resolve-Path $Out).Path
while (@(Get-CimInstance Win32_Process | Where-Object { ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'render_film0[57]\.ps1') -or ($_.Name -eq 'blender.exe' -and $_.CommandLine -match ' -b ') }).Count) { Start-Sleep 30 }
foreach ($s in $Shots.Split(',')) {
  foreach ($try in 1..3) {
    $t0 = Get-Date
    & $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film.py" -- $s $Out all $W $H $N *> "$Out\logs\$s.log"
    $code = $LASTEXITCODE
    "$s exit $code, $([int]((Get-Date) - $t0).TotalSeconds) s, $((Get-ChildItem $Out -Filter f_*.png).Count) pictures of 7488" | Tee-Object -Append "$Out\logs\render.log"
    if (-not $code) { break }
  }
}
python "$PSScriptRoot\copy_desk.py" "$F\Frames24" $Out
