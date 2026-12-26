param([string]$World,[string]$Times,[string]$Out="$PSScriptRoot\..\Stills",[int]$W=1280,[int]$H=720,[int]$N=40)
$b='C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$log="$PSScriptRoot\..\Tmp\$World.log"
& $b -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film.py" -- $World $Out $Times $W $H $N *> $log
"$World exit $LASTEXITCODE"
Select-String $log -Pattern 'FRAME|, line \d|rror' | % { $_.Line.Trim() } | Select-Object -Last 14
