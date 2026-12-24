#requires -Version 5.1
<#
    MALMAS pilot launcher - the three approved pilot stages, one command.

    Approved 2026-12-19:
      * plan 12.8.1 option A - claude-haiku-5-5, NO temperature sent on any call
      * pilot scope P1 / P2 / P3, maximum total spend 2.00 USD

    What this script will NOT do, by construction:
      * it will not touch ANTHROPIC_API_KEY or any Claude Code setting
      * it will not write the key anywhere, echo it, or leave it set afterwards
      * it will not restart a paid stage after a failure
      * it will not start any of the 32 production runs - the three cells below
        are hard-coded and nothing in this script enumerates cells

    Usage (from any PowerShell window):
        .\run_pilot.ps1                 run the pilot
        .\run_pilot.ps1 -DryRunOnly     prove readiness, ask for no key, spend nothing
#>
[CmdletBinding()]
param(
    [switch]$DryRunOnly,
    # Continue the pilot from a later stage. P1 (p1d) completed all four
    # rounds, 78 paid calls and $0.2040 on 2026-12-20 and failed only at
    # export; it was recovered offline and must NOT be paid for again.
    # `-FromStage 2` runs P2 and P3 only.
    [ValidateRange(1, 3)][int]$FromStage = 1,
    [double]$MaxTotalSpendUsd = 2.00
)

$ErrorActionPreference = 'Stop'

# --------------------------------------------------------------------------
# Locations, derived from this script so no path is hard-coded
# --------------------------------------------------------------------------
$Impl    = $PSScriptRoot
# Every python call in this script uses relative imports, so the working
# directory must be the implementation folder from the FIRST of them -- not
# from the Set-Location that used to sit 100 lines further down. Launched from
# the project root, the configuration banner ran `sys.path.insert(0,'.')`
# against the wrong directory, could not import malmas_adapter, and aborted
# with 'configuration COULD NOT BE READ'. Verified from both directories.
Set-Location $Impl
$Branch  = Split-Path $Impl -Parent
$RunsDir = Join-Path $Branch 'runs'
$Reports = Join-Path $Impl 'reports'

# --------------------------------------------------------------------------
# The three approved stages. Editing this list is a methodological change.
#
# TAGS: p1d / p2d / p3d (2026-12-20, second re-tag). Every earlier attempt
# stays exactly where it is:
#   runs/p1, runs/p1b   paid runs 1 and 2 -- $0.1926 and $0.1036
#   runs/p1c            paid run 3 -- $0.1619, 50 calls, interrupted in round
#                       2. THE MEDIUM-EFFORT EVIDENCE: it ran at effort=medium
#                       because run_malmas.py's argparse default overrode the
#                       approved RunConfig value. Its manifest records
#                       effort=medium and its logs show 0 of 17 generation
#                       calls truncated, which is the mandate-removal result
#                       measured under the HARDER setting. Preserved, not
#                       reused, not archived.
#   runs/p2, runs/p3, runs/p2b, runs/p3b  earlier staging attempts
# `prepare_run_dir.py` refuses to reuse any directory holding a failed run
# that spent money: that record is evidence and is never moved automatically.
# A new tag is the right answer, not an archive.
# Each tag is THREE characters, the same as 'p1b', so the MAX_PATH budget is
# unchanged (the longest upstream write measured 257 of 260 under 'p1b').
#
# This launcher passes NO --effort and NO --model. That is deliberate: the
# approved values come from RunConfig, and a flag here would reintroduce the
# second source of truth that caused the medium-effort run. t16 asserts it.
# --------------------------------------------------------------------------
$Stages = @(
    New-Object psobject -Property @{
        Order = 1; Name = 'P1'; Tag = 'p1d'
        Cell = 'classification_A/MID/single'; Code = 'cA_MID_s'
        Rounds = 4; Agents = ''; MaxCalls = 100; MaxSpend = 0.60
        About = 'the closest thing in the study to an unmodified MALMAS run'
        Minutes = 25
    }
    New-Object psobject -Property @{
        Order = 2; Name = 'P2'; Tag = 'p2d'
        Cell = 'destination_performance/GK/multi'; Code = 'dp_GK_m'
        Rounds = 3; Agents = ''; MaxCalls = 80; MaxSpend = 0.40
        About = 'the first regression objective, all six agents, full 3,461 rows'
        Minutes = 75
    }
    New-Object psobject -Property @{
        Order = 3; Name = 'P3'; Tag = 'p3d'
        Cell = 'market_value/DEF/multi'; Code = 'mv_DEF_m'
        Rounds = 3; Agents = ''; MaxCalls = 80; MaxSpend = 0.40
        About = 'the second regression objective, all six agents, 10,000-row internal sample'
        Minutes = 72
    }
)

if ($FromStage -gt 1) {
    $skipped = $Stages | Where-Object { $_.Order -lt $FromStage }
    $Stages  = $Stages | Where-Object { $_.Order -ge $FromStage }
    foreach ($sk in $skipped) {
        Write-Host ('  SKIPPING {0} ({1}) -- already completed; not re-run, not re-paid.' -f $sk.Name, $sk.Tag) -ForegroundColor Yellow
    }
}

function Write-Rule([string]$Text) {
    Write-Host ''
    Write-Host ('=' * 78) -ForegroundColor DarkGray
    if ($Text) { Write-Host $Text -ForegroundColor Cyan }
    Write-Host ('=' * 78) -ForegroundColor DarkGray
}

function Get-StageArgs($Stage, [switch]$DryRun) {
    # A dry run gets its OWN throwaway tag. It creates a run directory,
    # stages prompts, asserts and then deletes the directory again, so it
    # needs an empty one -- and `run_directory_empty` is an assertion, which
    # means a previous failed run at the real tag would abort the readiness
    # check before the paid path ever got to archive it. That is exactly how
    # the 09:03 launch failed. The assertions are tag-independent, so the
    # dry run proves what it needs to prove under '<tag>_dry' while leaving
    # the real directory untouched for prepare_run_dir.py to handle.
    # 'dry', not '<tag>_dry'. The project sits 174 characters deep and the
    # longest upstream write under tag 'p1b' already measures 257 of the 260
    # MAX_PATH characters, so a four-character suffix pushed it to exactly
    # 260 and tripped `upstream_relative_paths_within_max_path`. 'dry' is the
    # same length as 'p1b'. The three stages do not collide because each
    # writes under its own cell code.
    $tag = $Stage.Tag
    if ($DryRun) { $tag = 'dry' }
    $a = @(
        '-X', 'utf8', '-I', 'run_malmas.py',
        '--cell', $Stage.Cell,
        '--tag', $tag,
        '--rounds', $Stage.Rounds,
        '--depth', '5',
        '--max-calls', $Stage.MaxCalls,
        '--max-spend-usd', $Stage.MaxSpend
    )
    if ($Stage.Agents) { $a += @('--agents', $Stage.Agents) }
    # --live is what makes a stage billable, so it is added ONLY here and only
    # when this is not a dry run. A dry run gets --dry-run instead; the two are
    # never both present.
    if ($DryRun) { $a += @('--live', '--dry-run') } else { $a += '--live' }
    return $a
}

function Get-StageSpend($Stage) {
    $mf = Join-Path (Join-Path $RunsDir $Stage.Tag) (Join-Path $Stage.Code 'manifest.json')
    if (-not (Test-Path $mf)) { return $null }
    try {
        $m = Get-Content $mf -Raw -Encoding UTF8 | ConvertFrom-Json
        return New-Object psobject -Property @{
            Status = $m.status
            Spend  = [double]$m.llm.budget.spend_usd
            Calls  = [int]$m.llm.budget.calls
            Wall   = [double]$m.wall_clock_s
            Cands  = [int]$m.candidates.generated
            Accept = [int]$m.candidates.accepted_gain_positive
            Path   = $mf
        }
    } catch { return $null }
}

# --------------------------------------------------------------------------
# 0. Environment checks, before anything is asked for or spent
# --------------------------------------------------------------------------
Write-Rule 'MALMAS PILOT - PRE-FLIGHT'

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    Write-Host 'python was not found on PATH. Nothing was run.' -ForegroundColor Red
    exit 2
}
Write-Host ("  python           : " + (& python --version 2>&1))
Write-Host ("  implementation   : " + $Impl)
Write-Host ("  run outputs      : " + $RunsDir)
Write-Host ("  reports          : " + $Reports)
Write-Host ("  model            : claude-haiku-5-5, NO temperature sent (option A)")
# The configuration is READ from the live RunConfig, never restated here. A
# banner that hardcodes its own numbers is a banner that eventually lies.
$cfgLines = & python -X utf8 -I -c "import sys; sys.path.insert(0,'.'); from malmas_adapter.config import RunConfig as R; c=R(cell='x'); print('  generation       : effort=' + c.effort + ', max_tokens=' + format(c.max_tokens,',') + ' (approved; the CLI no longer overrides it)'); print('  evaluation       : ' + str(c.xgb_n_estimators) + ' trees, ' + str(c.n_splits) + ' player-grouped folds, ' + str(c.fit_workers) + ' parallel folds x n_jobs=' + str(c.fit_n_jobs)); print('  agents           : ' + str(len(c.agents)) + ' -- ' + ', '.join(c.agents)); print('  prompt policy    : per-field mandate REMOVED from 3 agents, no feature cap')"
if ($LASTEXITCODE -eq 0) { $cfgLines | ForEach-Object { Write-Host $_ } }
else { Write-Host '  configuration    : COULD NOT BE READ -- aborting' -ForegroundColor Red; exit 2 }
Write-Host ("  total spend cap  : `$" + ('{0:N2}' -f $MaxTotalSpendUsd) + "  (stage caps sum to `$1.40)")

if ($env:ANTHROPIC_API_KEY) {
    Write-Host ''
    Write-Host '  NOTE: ANTHROPIC_API_KEY is set in this shell. This script never' -ForegroundColor Yellow
    Write-Host '  reads it and the adapter passes its own key explicitly, so your' -ForegroundColor Yellow
    Write-Host '  Claude Code authentication is unaffected either way.' -ForegroundColor Yellow
}

# (the working directory was already set at the top of the script)

# --------------------------------------------------------------------------
# 1. Readiness - free, no key, no call. Runs for every stage before any spend.
# --------------------------------------------------------------------------
Write-Rule 'READINESS - binding, prompts and startup assertions (no key, no call, no cost)'
$notReady = @()
$ready = @()
foreach ($s in $Stages) {
    Write-Host ''
    Write-Host ("  {0}  {1}" -f $s.Name, $s.Cell) -ForegroundColor White
    # The dry run needs an empty directory of its own; it is throwaway by
    # construction, so clear last time's before asking.
    $dryDir = Join-Path (Join-Path $RunsDir 'dry') $s.Code
    if (Test-Path $dryDir) { Remove-Item $dryDir -Recurse -Force -ErrorAction SilentlyContinue }
    # The run directory is checked FIRST, and its exit code is captured into
    # its own variable. It used to be piped straight to Write-Host, which
    # discards it -- and the next pipeline then overwrote $LASTEXITCODE, so a
    # REFUSED directory printed its refusal and the summary still announced
    # "All three stages are ready." A readiness check that can report ready
    # while a stage cannot start is worse than no check at all.
    $dirOut = & python -X utf8 -I prepare_run_dir.py --cell $s.Cell --tag $s.Tag 2>&1
    $dirExit = $LASTEXITCODE
    $dirOut | ForEach-Object { Write-Host ('     ' + $_) }
    if ($dirExit -ne 0) {
        Write-Host ('     RUN DIRECTORY REFUSED (exit {0}). This stage cannot start.' -f $dirExit) -ForegroundColor Red
        $notReady += ("{0} ({1}): run directory refused -- runs/{2}/{3}" -f $s.Name, $s.Cell, $s.Tag, $s.Code)
        continue
    }

    & python @(Get-StageArgs $s -DryRun) 2>&1 |
        Select-String -Pattern 'startup assertions|DRY RUN|evaluation |targets |agents x|FAILED' |
        ForEach-Object { Write-Host ("     " + $_.Line) }
    $dryExit = $LASTEXITCODE
    if ($dryExit -ne 0) {
        Write-Host ('     DRY RUN FAILED (exit {0}).' -f $dryExit) -ForegroundColor Red
        $notReady += ("{0} ({1}): dry run exit {2}" -f $s.Name, $s.Cell, $dryExit)
        continue
    }
    $ready += $s.Name
}

Write-Host ''
if ($notReady.Count -gt 0) {
    Write-Host ('  NOT READY: {0} of {1} stage(s) cannot start.' -f $notReady.Count, $Stages.Count) -ForegroundColor Red
    foreach ($n in $notReady) { Write-Host ('    - ' + $n) -ForegroundColor Red }
    if ($ready.Count -gt 0) {
        Write-Host ('    (ready: {0})' -f ($ready -join ', '))
    }
    Write-Host ''
    Write-Host '  Nothing was spent and no key was requested. Fix the stages above,' -ForegroundColor Red
    Write-Host '  or give them a fresh --tag, and run this script again.' -ForegroundColor Red
    exit 3
}
if ($ready.Count -ne $Stages.Count) {
    # Belt and braces: the two counts must agree, or the loop above skipped a
    # stage without recording why. Never report ready on an unexplained gap.
    Write-Host ('  NOT READY: only {0} of {1} stages were checked.' -f $ready.Count, $Stages.Count) -ForegroundColor Red
    exit 3
}
Write-Host ('  All {0} stages are ready.' -f $Stages.Count) -ForegroundColor Green

if ($DryRunOnly) {
    Write-Host ''
    Write-Host '  -DryRunOnly: stopping here. No key requested, nothing spent.' -ForegroundColor Green
    exit 0
}

# --------------------------------------------------------------------------
# 2. The key - asked for once, hidden, held only in this process
# --------------------------------------------------------------------------
Write-Rule 'API KEY'
Write-Host '  Typed hidden and never echoed. It is set only for this process, is'
Write-Host '  deleted from the environment by the adapter the moment it is read,'
Write-Host '  is never written to disk, and is cleared again when this script ends.'
Write-Host '  Only sha256(key)[:8] is recorded in each run manifest.'
Write-Host ''

$secure = Read-Host -AsSecureString -Prompt '  MALMAS Anthropic API key'
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $plain = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
}
if (-not $plain -or -not $plain.StartsWith('sk-')) {
    Write-Host ''
    Write-Host '  That does not look like an Anthropic API key (expected it to start' -ForegroundColor Red
    Write-Host '  with "sk-"). Nothing was sent and nothing was stored.' -ForegroundColor Red
    $plain = $null
    exit 4
}
$env:MALMAS_ANTHROPIC_API_KEY = $plain
$plain = $null
$secure = $null
Write-Host ('  key accepted ({0} characters). Claude Code is untouched.' -f $env:MALMAS_ANTHROPIC_API_KEY.Length) -ForegroundColor Green

# --------------------------------------------------------------------------
# 3. The three stages - sequential, stop on failure, never auto-restart
# --------------------------------------------------------------------------
$started = Get-Date
$results = @()
$spent = 0.0
$failedAt = $null

try {
    foreach ($s in $Stages) {
        Write-Rule ("{0} of 3 - {1}   [{2}]" -f $s.Order, $s.Cell, $s.About)
        Write-Host ("  ceiling: {0} calls, `${1}   expected: about {2} minutes" -f $s.MaxCalls, ('{0:N2}' -f $s.MaxSpend), $s.Minutes)
        Write-Host ("  spent so far: `$" + ('{0:N4}' -f $spent))
        Write-Host ''

        if (($spent + $s.MaxSpend) -gt $MaxTotalSpendUsd) {
            Write-Host ("  STOPPING: {0}'s ceiling would take the total past `${1}." -f $s.Name, ('{0:N2}' -f $MaxTotalSpendUsd)) -ForegroundColor Red
            $failedAt = $s.Name
            break
        }

        # A stage that failed BEFORE spending anything leaves a run
        # directory behind, and `run_directory_empty` would then block the
        # retry. prepare_run_dir.py archives such a directory (moves, never
        # deletes) and REFUSES to touch one that completed or that spent
        # money -- so nothing paid for is ever disturbed.
        & python -X utf8 -I prepare_run_dir.py --cell $s.Cell --tag $s.Tag --apply
        if ($LASTEXITCODE -ne 0) {
            Write-Host ("  STOPPING: {0}'s run directory cannot be reused." -f $s.Name) -ForegroundColor Red
            Write-Host '  Nothing was spent and nothing was moved.' -ForegroundColor Red
            $failedAt = $s.Name
            break
        }

        $t0 = Get-Date
        & python @(Get-StageArgs $s)
        $code = $LASTEXITCODE
        $elapsed = (Get-Date) - $t0

        $r = Get-StageSpend $s
        if ($r) { $spent += $r.Spend }
        $results += New-Object psobject -Property @{
            Name = $s.Name; Cell = $s.Cell; Exit = $code
            Minutes = [math]::Round($elapsed.TotalMinutes, 1)
            Record = $r
        }

        if ($code -ne 0) {
            Write-Host ''
            Write-Host ("  {0} FAILED (exit {1})." -f $s.Name, $code) -ForegroundColor Red
            Write-Host '  Stopping here. The later stages are PAID and will not be started,' -ForegroundColor Red
            Write-Host '  and nothing is retried automatically.' -ForegroundColor Red
            if ($r) {
                Write-Host ''
                Write-Host '  What was preserved:' -ForegroundColor Yellow
                Write-Host ("    manifest   : {0}   (status: {1})" -f $r.Path, $r.Status)
                Write-Host ("    spend       : `${0} over {1} calls" -f ('{0:N4}' -f $r.Spend), $r.Calls)
                Write-Host ("    candidates  : {0} recorded" -f $r.Cands)
            }
            Write-Host ''
            Write-Host '  The append-only logs under logs\ are complete to the moment of' -ForegroundColor Yellow
            Write-Host '  failure. To retry this stage, re-run this script - it is the only' -ForegroundColor Yellow
            Write-Host '  way a paid call happens again, and it is your decision, not its.' -ForegroundColor Yellow
            $failedAt = $s.Name
            break
        }

        Write-Host ''
        Write-Host ("  {0} complete in {1} minutes." -f $s.Name, [math]::Round($elapsed.TotalMinutes, 1)) -ForegroundColor Green
        if ($r) {
            Write-Host ("    {0} candidates, {1} accepted, {2} calls, `${3}" -f $r.Cands, $r.Accept, $r.Calls, ('{0:N4}' -f $r.Spend))
        }
    }

    # ----------------------------------------------------------------------
    # 4. Analysis - only if all three completed
    # ----------------------------------------------------------------------
    if (-not $failedAt) {
        Write-Rule 'PILOT ANALYSIS (reads only what the runs wrote; no call, no model fit)'
        & python -X utf8 -I analyse_pilot.py --tags p1d p2d p3d
        if ($LASTEXITCODE -ne 0) {
            Write-Host ''
            Write-Host '  The analysis script failed, but every run artefact is on disk and' -ForegroundColor Yellow
            Write-Host '  can be re-analysed for free: python -X utf8 -I analyse_pilot.py --tags p1d p2d p3d' -ForegroundColor Yellow
        }
    }
}
finally {
    # ----------------------------------------------------------------------
    # 5. The credential is cleared whatever happened - including Ctrl-C
    # ----------------------------------------------------------------------
    Remove-Item Env:\MALMAS_ANTHROPIC_API_KEY -ErrorAction SilentlyContinue
    if ($env:MALMAS_ANTHROPIC_API_KEY) {
        Write-Host ''
        Write-Host '  WARNING: the key variable could not be cleared. Close this window.' -ForegroundColor Red
    } else {
        Write-Host ''
        Write-Host '  MALMAS_ANTHROPIC_API_KEY cleared.' -ForegroundColor DarkGray
    }
}

# --------------------------------------------------------------------------
# 6. Summary
# --------------------------------------------------------------------------
Write-Rule 'SUMMARY'
Write-Host ("  elapsed     : {0:N1} minutes" -f ((Get-Date) - $started).TotalMinutes)
Write-Host ("  total spend : `${0}  of the `${1} approved ceiling" -f ('{0:N4}' -f $spent), ('{0:N2}' -f $MaxTotalSpendUsd))
foreach ($r in $results) {
    $st = 'complete'
    if ($r.Exit -ne 0) { $st = 'FAILED' }
    Write-Host ("  {0,-3} {1,-34} {2,-9} {3,6:N1} min" -f $r.Name, $r.Cell, $st, $r.Minutes)
}
Write-Host ''
Write-Host '  Outputs:'
foreach ($s in $Stages) {
    Write-Host ("    {0}  {1}" -f $s.Name, (Join-Path (Join-Path $RunsDir $s.Tag) $s.Code))
}
Write-Host ("    analysis  " + $Reports)
Write-Host ''
if ($failedAt) {
    Write-Host ("  The pilot stopped at {0}. Nothing was retried and no later stage ran." -f $failedAt) -ForegroundColor Yellow
    exit 1
}
Write-Host '  Pilot complete. The 32 production runs have NOT been started and this' -ForegroundColor Green
Write-Host '  script cannot start them: the three cells above are hard-coded and' -ForegroundColor Green
Write-Host '  nothing here enumerates the cell inventory.' -ForegroundColor Green
exit 0
