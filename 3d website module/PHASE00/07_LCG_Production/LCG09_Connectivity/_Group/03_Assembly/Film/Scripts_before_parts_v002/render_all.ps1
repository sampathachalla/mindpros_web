# Renders the whole film, one Blender at a time. Safe to stop and start again: finished pictures are kept.
param([string]$Worlds='under,map,pad,press,kb',[int]$W=1280,[int]$H=720,[int]$N=40,[string]$Out="$PSScriptRoot\..\Frames")
$b='C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
foreach($x in $Worlds.Split(',')){ $t=Get-Date
  & $b -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film.py" -- $x $Out all $W $H $N *> "$PSScriptRoot\..\Tmp\all_$x.log"
  "$x exit $LASTEXITCODE, $([int]((Get-Date)-$t).TotalSeconds) s, $((Get-ChildItem $Out).Count) pictures" | Tee-Object -Append "$PSScriptRoot\..\render.log" }
