<#
.SYNOPSIS  One-screen health check for the MindPros 3D pipeline (engines, Blender, GPU, MCP).
.EXAMPLE   powershell -File F:\mindpros\production\tools\Check-Env.ps1
#>
$ErrorActionPreference = 'Continue'
$stack = 'F:\3d-stack'
$blender = "$env:LOCALAPPDATA\Programs\Blender Foundation\Blender 5.3\blender.exe"
$fail = 0
function Report($name, $ok, $detail) { $s = if ($ok) { 'OK  ' } else { 'FAIL'; $script:fail++ }; "{0} {1,-16} {2}" -f $s, $name, $detail }

$env:PATH = "$env:USERPROFILE\.cargo\bin;$env:PATH"
$rc = (& rustc --version 2>$null); Report 'rust' ($LASTEXITCODE -eq 0) $rc
foreach ($e in 'sculta','hullyeah','jolteon','bonedry') {
  $exe = "$stack\$e\target\release\$e.exe"
  $commit = (git -C "$stack\$e" rev-parse --short HEAD 2>$null)
  $ver = if ($e -eq 'jolteon') { ((& $exe --help 2>&1 | Select-Object -First 1) -split ' ')[1] } else { (& $exe --version 2>&1 | Select-Object -First 1) -replace "^$e ", '' }
  $mcp = if ($e -eq 'bonedry') { $exe } else { "$stack\$e\target\release\$e-mcp.exe" }
  Report $e ((Test-Path $exe) -and (Test-Path $mcp)) "$ver @ $commit"
}
$py = (& python --version 2>&1); Report 'python' ($LASTEXITCODE -eq 0) $py
$bv = (& $blender --version 2>$null | Select-Object -First 1); Report 'blender' ([bool]$bv) $bv
$gpu = (& nvidia-smi --query-gpu=name,memory.used,memory.total,driver_version --format=csv,noheader 2>$null); Report 'nvidia' ([bool]$gpu) $gpu
$vk = (& vulkaninfo --summary 2>$null | Select-String 'deviceName' | ForEach-Object { ($_ -split '=')[1].Trim() }) -join ' | '; Report 'vulkan' ([bool]$vk) $vk
$free = [math]::Round((Get-PSDrive F).Free / 1GB); $freeC = [math]::Round((Get-PSDrive C).Free / 1GB); Report 'disk' ($free -gt 20) "F: ${free}GB free, C: ${freeC}GB free"
$os = Get-CimInstance Win32_OperatingSystem; Report 'ram' $true ("{0:N1}GB free of {1:N1}GB" -f ($os.FreePhysicalMemory/1MB), ($os.TotalVisibleMemorySize/1MB))

$tools = (& python "$PSScriptRoot\gp_client.py" tools 2>&1 | Select-Object -Last 1); Report 'goal-planner' ($tools -match 'achieve') "gateway handshake: $tools"
$mcpJson = 'F:\mindpros\.mcp.json'
if (Test-Path $mcpJson) { $names = (Get-Content $mcpJson -Raw | ConvertFrom-Json).mcpServers.PSObject.Properties.Name -join ', '; Report '.mcp.json' $true $names } else { Report '.mcp.json' $false 'missing' }
$bw = Get-NetTCPConnection -State Listen -LocalPort 9877 -ErrorAction SilentlyContinue
$bwTok = Test-Path (Join-Path $env:APPDATA 'blenderwright\token-9877')
Report 'blender-socket' ([bool]$bw -and $bwTok) $(if ($bw -and $bwTok) { 'blenderwright listening on 9877 (token-9877 present)' } else { 'blenderwright not on 9877: start Blender > N-panel > blenderwright > Start Server (port 9877)' })
"`n$fail check(s) failed"
