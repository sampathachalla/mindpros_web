<#
.SYNOPSIS
  Run one native command and record wall time, peak RAM (working set) and peak GPU memory delta.
.EXAMPLE
  .\Measure-Run.ps1 -Label jolteon_fast_gpu -Exe F:\3d-stack\jolteon\target\release\jolteon.exe -ArgList @('render','m.glb','--mode','fast','--out','o.png')
.NOTES
  VRAM is sampled from nvidia-smi total memory.used (WDDM does not expose per-process usage),
  so the reported value is peak minus the pre-run baseline. Appends one JSON line to -Log.
#>
param(
  [Parameter(Mandatory)] [string] $Label,
  [Parameter(Mandatory)] [string] $Exe,
  [string[]] $ArgList = @(),
  [string] $Log = "F:\mindpros\production\logs\bench.jsonl",
  [int] $SampleMs = 100
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force (Split-Path $Log) | Out-Null
$smi = (Get-Command nvidia-smi -ErrorAction SilentlyContinue).Source
function Get-Vram { if ($smi) { [int](& $smi --query-gpu=memory.used --format=csv,noheader,nounits | Select-Object -First 1) } else { -1 } }

$baseline = Get-Vram
$stdout = [IO.Path]::GetTempFileName(); $stderr = [IO.Path]::GetTempFileName()
$quoted = $ArgList | ForEach-Object { if ($_ -match '[\s"]') { '"' + ($_ -replace '"','\"') + '"' } else { $_ } }
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
$null = $p.Handle  # keep handle so ExitCode stays readable
$peakVram = $baseline; $peakWs = 0
while (-not $p.HasExited) {
  try { $p.Refresh(); if ($p.PeakWorkingSet64 -gt $peakWs) { $peakWs = $p.PeakWorkingSet64 } } catch {}
  $v = Get-Vram; if ($v -gt $peakVram) { $peakVram = $v }
  Start-Sleep -Milliseconds $SampleMs
}
$p.WaitForExit(); $sw.Stop()
try { if ($p.PeakWorkingSet64 -gt $peakWs) { $peakWs = $p.PeakWorkingSet64 } } catch {}

$tail = ((Get-Content $stdout -Tail 6) + (Get-Content $stderr -Tail 4)) -join "`n"
Remove-Item $stdout, $stderr -ErrorAction SilentlyContinue
$rec = [ordered]@{
  label = $Label; time = (Get-Date).ToString('s'); exit = $p.ExitCode
  wall_ms = [int]$sw.Elapsed.TotalMilliseconds
  peak_ram_mb = [math]::Round($peakWs / 1MB, 1)
  peak_vram_delta_mb = $(if ($baseline -ge 0) { $peakVram - $baseline } else { $null })
  tail = $tail
}
($rec | ConvertTo-Json -Compress) | Add-Content -Encoding utf8 $Log
"{0,-28} exit={1} wall={2}ms ram={3}MB vram+={4}MB" -f $Label, $rec.exit, $rec.wall_ms, $rec.peak_ram_mb, $rec.peak_vram_delta_mb
