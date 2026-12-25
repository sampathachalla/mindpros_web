# Renders the whole film, one Blender at a time. Safe to stop and start again: finished pictures are kept.
param([string]$Shots = '02A,02B,02C,02D,02E,02F,desk,03,04A,04B,04C,05A,05B,05C,05D,06,07A,07B,07C,07D,08,09A,09B,09C,10A,10B,10C,10D')
$F = Split-Path $PSScriptRoot
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
foreach ($s in $Shots.Split(',')) {
  $t0 = Get-Date
  if ($s -eq 'desk') { & $B -b F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend --factory-startup --python-exit-code 3 -P $PSScriptRoot\desk.py -- $F\Frames24 all 1280 720 40 *> $F\last_$s.log }
  else { & $B -b --factory-startup --python-exit-code 3 -P $PSScriptRoot\film.py -- $s $F\Frames24 all 1280 720 40 *> $F\last_$s.log }
  "$s exit $LASTEXITCODE, $([int]((Get-Date) - $t0).TotalSeconds) s, $((Get-ChildItem $F\Frames24).Count) pictures" | Tee-Object -Append $F\render.log
}
