<#
.SYNOPSIS  Run the upstream Goal Planner + rigid-stack tests and the MindPros planner self-test.
.NOTES     Only run on request (project rule). Logs: F:\mindpros\production\logs\
#>
$stack = 'F:\3d-stack'
$env:PATH = "$stack\sculta\target\release;$stack\hullyeah\target\release;$stack\jolteon\target\release;$stack\bonedry\target\release;$env:PATH"
$logs = 'F:\mindpros\production\logs'; New-Item -ItemType Directory -Force $logs | Out-Null
Push-Location "$stack\sculta"
foreach ($suite in 'goal-planner','rigid-stack') {
  $log = "$logs\tests_$suite.log"
  cmd /c "python -m unittest discover -s examples/$suite -v > `"$log`" 2>&1"
  "{0,-14} exit={1} {2}" -f $suite, $LASTEXITCODE, ((Get-Content $log | Select-String '^Ran |^OK|^FAILED') -join ' ')
}
Pop-Location
python "$PSScriptRoot\gp_selftest.py" "$logs\gp_selftest.json"
