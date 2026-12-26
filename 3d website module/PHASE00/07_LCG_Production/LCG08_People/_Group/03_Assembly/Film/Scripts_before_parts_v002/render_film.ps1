# LCG08 film pictures. Runs beside at most one other Blender, only with free memory; never stops anything. Safe to run again: finished pictures are kept.
# render_film.ps1 -Out ..\Draft_v001 -Shots 00,01 -Times all -W 1280 -H 720 -N 40 -Step 2 -Wait 600
param([Parameter(Mandatory)][string]$Out, [string]$Shots = '00,01', [string]$Times = 'all', [int]$W = 1280, [int]$H = 720, [int]$N = 40, [int]$Step = 2, [int]$Wait = 20)
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
New-Item -ItemType Directory -Force $Out | Out-Null
$sets = $Times.Split(';')
$i = 0
foreach ($s in $Shots.Split(',')) {
  $t = $sets[[math]::Min($i, $sets.Count - 1)]; $i++
  $ok = $false
  for ($k = 0; $k -le $Wait -and -not $ok; $k += 5) {
    $busy = @(Get-Process blender -ErrorAction SilentlyContinue).Count
    $os = Get-CimInstance Win32_OperatingSystem; $ram = $os.FreePhysicalMemory / 1MB; $all = $os.FreeVirtualMemory / 1MB
    $gpu = [int](nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits)
    $ok = $busy -eq 0 -or ($busy -eq 1 -and $W -le 1280 -and $ram -gt 1.5 -and $all -gt 4 -and $gpu -gt 2500)
    if (-not $ok) { Start-Sleep 5 }
  }
  if (-not $ok) { "$s skipped: busy=$busy, free RAM $([math]::Round($ram,1)) GB, free memory in all $([math]::Round($all,1)) GB, free GPU $gpu MB"; continue }
  & $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film08.py" -- $s $Out $t $W $H $N $Step *> "$Out\shot_$s.log"
  "$s exit $LASTEXITCODE  $((Select-String "$Out\shot_$s.log" -Pattern '^(DONE|ERROR|\w+Error)').Line)"
}
