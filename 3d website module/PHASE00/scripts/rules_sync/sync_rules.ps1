# Copies CLAUDE.md and its guides from F:\mindpros (the only place to edit them) to the phase00 branch of the web repo.
#   sync_rules.ps1            copy, commit only the rule files, push to GitHub
#   sync_rules.ps1 -Stage     copy and stage only (used by the repo's pre-commit hook)
#   sync_rules.ps1 -Check     only report what differs
param([switch]$Stage, [switch]$Check, [string]$Source = 'F:\mindpros', [string]$Repo = 'F:\3Dassetgenerator\mindpros_web')
$branch = 'phase00'
$docs = '00_Project_Management\01_Documentation'
$utf8 = New-Object Text.UTF8Encoding $false
function Read-Norm($p) { [IO.File]::ReadAllText($p).Replace("`r`n", "`n") }

if ((git -C $Repo branch --show-current) -ne $branch) {
    if ($Stage) { exit 0 }
    Write-Output "STOP: the repo is not on $branch. Nothing was changed."; exit 1
}
$files = @('CLAUDE.md') + @(Get-ChildItem "$Source\$docs\*.md" | ForEach-Object { "$docs\$($_.Name)" }) + "$docs\Source_Documents\Permanent_Cinematic_Production_Instructions_2026-12-22.md"
$changed = @()
foreach ($f in $files) {
    if (-not (Test-Path "$Source\$f")) { Write-Output "STOP: missing $Source\$f"; exit 1 }
    $text = Read-Norm "$Source\$f"
    if ($f -eq 'CLAUDE.md') {
        $text = $text.Replace('(web build rules: `AGENTS.md`)', '(web build rules: `AGENTS.md` on the `main` branch)')
        $note = '> **Branch note (`phase00`):** this branch holds the Phase 00 desk (master workstation) only, not the LCG01 motherboard section. This file is a copy of `F:\mindpros\CLAUDE.md`. Folders it names that are not in this repository (project state, registries, automation, visual references) exist only in `F:\mindpros` on the owner''s PC.'
        $i = $text.IndexOf("`n")
        $text = $text.Substring(0, $i) + "`n`n" + $note + $text.Substring($i)
    }
    $dst = "$Repo\$f"
    if ((Test-Path $dst) -and (Read-Norm $dst) -ceq $text) { continue }
    $git = $f.Replace('\', '/')
    if (-not $Check -and (git -C $Repo status --porcelain -- $git)) {
        Write-Output "STOP: $f has its own uncommitted edits in the repo. Move them to $Source first."; exit 1
    }
    $changed += [pscustomobject]@{ Dst = $dst; Git = $git; Text = $text }
}
if (-not $changed) { if (-not $Stage) { Write-Output 'Rules are already in sync.' }; if ($Stage -or $Check) { exit 0 } }
$changed | ForEach-Object { Write-Output "changed: $($_.Git)" }
if ($Check) { exit 0 }
foreach ($c in $changed) {
    New-Item -ItemType Directory -Force (Split-Path $c.Dst) | Out-Null
    [IO.File]::WriteAllText($c.Dst, $c.Text, $utf8)
    git -C $Repo -c core.safecrlf=false add -- $c.Git
    if ($LASTEXITCODE) { Write-Output 'STOP: git add failed'; exit 1 }
}
if ($Stage) { exit 0 }
if ($changed) {
    $id = @()
    if (-not (git -C $Repo config user.email)) { $id = '-c', "user.name=$(git -C $Repo log -1 --format=%an)", '-c', "user.email=$(git -C $Repo log -1 --format=%ae)" }
    $env:MP_RULES_SYNC = '1'
    git -C $Repo @id commit -q -m 'Sync project rules from F:\mindpros' -- @($changed.Git)
    $ok = $LASTEXITCODE -eq 0
    $env:MP_RULES_SYNC = $null
    if (-not $ok) { Write-Output 'STOP: commit failed'; exit 1 }
}
git -C $Repo push origin $branch
if ($LASTEXITCODE) { Write-Output 'STOP: push failed. The commit is saved on this PC; run this again later.'; exit 1 }
Write-Output 'Done: GitHub has the latest rules.'
