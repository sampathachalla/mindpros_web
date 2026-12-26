# LCG07 film: the wall pictures, the world, the desk. Waits until no other Blender runs; never stops anything.
# Safe to run again: finished pictures are kept.
param([string]$Out = "$PSScriptRoot\..\Draft\v001", [int]$W = 1280, [int]$H = 720, [int]$N = 48)
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
New-Item -ItemType Directory -Force $Out | Out-Null
function Start-Part($what, $times, $w, $h, $n) {
  while (@(Get-Process blender -ErrorAction SilentlyContinue).Count) { Start-Sleep 20 }
  & $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film07.py" -- $what $Out $times $w $h $n *>> "$Out\$what.log"
  "$what exit $LASTEXITCODE, $((Get-ChildItem $Out -Filter f_*.png).Count) pictures of 1320"
}
if (-not (Test-Path "$Out\light\wall_out.exr")) { Start-Part wall 'in,out' 720 1280 128 }
foreach ($what in 'world', 'desk') { foreach ($try in 1..3) { $r = Start-Part $what all $W $H $N; $r; if ($r -match 'exit 0') { break } } }
