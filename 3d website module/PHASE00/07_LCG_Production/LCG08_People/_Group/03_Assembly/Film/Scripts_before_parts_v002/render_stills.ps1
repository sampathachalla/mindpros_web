# LCG08 look test. One Blender at a time; runs beside at most one other render and only with free memory. Never overwrites a picture.
# render_stills.ps1 -Ver v001 -Shots lens,owner -W 960 -H 540 -N 32
param([Parameter(Mandatory)][string]$Ver, [string]$Shots = 'lens,owner,overview,respect,vault', [int]$W = 960, [int]$H = 540, [int]$N = 32, [int]$Wait = 15)
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$F = Split-Path $PSScriptRoot
$out = "$F\Stills\$Ver"
New-Item -ItemType Directory -Force $out | Out-Null
foreach ($s in $Shots.Split(',')) {
# small stills may run beside one other render, only with memory to spare
  $ok = $false
  for ($t = 0; $t -le $Wait -and -not $ok; $t += 3) {
    $busy = @(Get-Process blender -ErrorAction SilentlyContinue).Count
    $ram = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
    $gpu = [int](nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits)
    $ok = $busy -eq 0 -or ($busy -eq 1 -and $W -le 1280 -and $ram -gt 1.5 -and $gpu -gt 2500)
    if (-not $ok) { Start-Sleep 3 }
  }
  if (-not $ok) { "$s skipped: busy=$busy, free RAM $([math]::Round($ram,1)) GB, free GPU $gpu MB"; continue }
  & $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\stills08.py" -- $s "$out\$s.png" $W $H $N *> "$out\$s.log"
  "$s exit $LASTEXITCODE  $((Select-String "$out\$s.log" -Pattern '^(DONE|ERROR|\w+Error)').Line)"
}
