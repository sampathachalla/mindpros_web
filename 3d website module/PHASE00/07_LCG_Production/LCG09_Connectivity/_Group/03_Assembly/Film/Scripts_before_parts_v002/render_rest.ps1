# The rest of the film after render_all: every step keeps finished pictures, so it can be stopped and started again.
param([int]$W=1280,[int]$H=720,[int]$N=40,[string]$Steps='press,press+,kb,kb+,desk,map')
$b='C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$film="$PSScriptRoot\.."
$master='F:\mindpros\06_Master_Workstation'
foreach($x in $Steps.Split(',')){ $t=Get-Date; $w0=$x.TrimEnd('+')
  if($x -eq 'desk'){
    $m=(Get-ChildItem $master -Recurse -Filter MW_P00_Master_v051.blend | Select-Object -First 1).FullName
    & $b -b $m --factory-startup --python-exit-code 3 -P "$PSScriptRoot\desk.py" -- "$film\Desk" all $W $H $N *> "$film\Tmp\all_desk.log" }
  elseif($x -ne $w0){ & $b -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film.py" -- $w0 "$film\Extra" extra $W $H $N *> "$film\Tmp\extra_$w0.log" }
  else { & $b -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film.py" -- $w0 "$film\Frames" all $W $H $N *> "$film\Tmp\all_$w0.log" }
  "$x exit $LASTEXITCODE, $([int]((Get-Date)-$t).TotalSeconds) s" | Tee-Object -Append "$film\render.log" }
