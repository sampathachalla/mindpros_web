# LCG05 film: stories, then the showroom. Safe to run again: finished pictures are kept.
param([string]$Out = "$PSScriptRoot\..\Film\v001", [int]$W = 1280, [int]$H = 720, [int]$N = 64)
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
New-Item -ItemType Directory -Force $Out | Out-Null
foreach ($what in 'story', 'room') {
  & $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film05.py" -- $what 0,1,2,3,4 $Out all $W $H $N *> "$Out\$what.log"
  "$what exit $LASTEXITCODE, $((Get-ChildItem $Out -Filter f_*.png).Count) pictures of 990"
  if ($LASTEXITCODE) { break }
}
