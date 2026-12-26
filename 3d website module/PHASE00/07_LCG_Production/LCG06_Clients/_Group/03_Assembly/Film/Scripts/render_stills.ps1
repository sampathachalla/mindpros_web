# LCG06 look test. One own Blender at a time; small pictures may run beside one other render, only with memory to spare. Never overwrites a picture.
# render_stills.ps1 -Ver v001 -Shots m,discs -W 640 -H 360 -N 24
param([Parameter(Mandatory)][string]$Ver, [string[]]$Shots = @('contacts','m','hundred','shield','acam','discs'), [int]$W = 640, [int]$H = 360, [int]$N = 24, [int]$Wait = 30)
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$out = "$(Split-Path $PSScriptRoot)\Stills\$Ver"
New-Item -ItemType Directory -Force $out | Out-Null
foreach ($s in $Shots) {
  $ok = $false
  for ($t = 0; $t -le $Wait -and -not $ok; $t += 3) {
    $busy = @(Get-Process blender -ErrorAction SilentlyContinue).Count
    $ram = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
    $gpu = [int](nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits)
    $ok = $busy -eq 0 -or ($busy -eq 1 -and $W -le 1280 -and $ram -gt 1.5 -and $gpu -gt 2500)
    if (-not $ok) { Start-Sleep 3 }
  }
  if (-not $ok) { "$s skipped: $busy other Blender, free RAM $([math]::Round($ram,1)) GB, free GPU $gpu MB"; continue }
  & $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\stills06.py" -- $s "$out\$s.png" $W $H $N *> "$out\$s.log"
  "$s exit $LASTEXITCODE  $((Select-String "$out\$s.log" -Pattern '^(DONE|ERROR|\w*Error)|line \d+, in' | Select-Object -Last 3).Line -join ' | ')"
}
