param([switch]$All)   # without -All only the 10 review samples
$bl='C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'; $a='F:\mindpros\06_Master_Workstation\02_Assembly'
$p='f:\3Dassetgenerator\mindpros_web\3d website module\PHASE00\scripts\desk_film_v052.py'; $out='F:\mindpros\10_Cache\PHASE00_desk_film\v054'
New-Item -ItemType Directory -Force $out | Out-Null
$jobs=@(,@('desk','054','0,8,18,27,36,45,54,62,70,80')); if($All){ $jobs+=,@('desk','054'); $jobs+=,@('idle','054'); $jobs+=,@('inside','051') }
foreach($j in $jobs){
  foreach($try in 1..3){
    while(@(Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $_.CommandLine -match ' -b ' }).Count){ Start-Sleep 10 }
    & $bl -b "$a\MW_P00_Master_v$($j[1]).blend" --factory-startup --python-exit-code 3 -P $p -- $j[0] $out $j[2] | Select-String 'PICTURE|DONE|Traceback|Error' | ForEach-Object { $_.Line; Add-Content "$out\log.txt" $_.Line }
    if(-not $LASTEXITCODE){ break }
  }
}

