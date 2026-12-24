#requires -Version 5.1
<#
    MALMAS PRODUCTION launcher - the 32 approved cells, resumable.

    Approved 2026-12-21: 3 rounds, 6 agents, at most 10 candidates per
    agent-round with no minimum, 200 trees, 5 player-grouped folds, low
    effort, claude-haiku-5-5, no temperature sent on any call.

    RESUMABLE BY CONSTRUCTION. A cell is skipped only when it carries a
    COMPLETE.json whose recorded SHA-256 still matches every artefact it
    names. That marker is written by the runner AFTER an integrity check, so:
      * an interrupted run resumes at the first unfinished cell;
      * a cell whose export failed - P1 completed four rounds and 78 paid
        calls, then died at the parquet write - has no marker and is re-run;
      * a cell whose files were truncated later fails the digest recheck and
        is re-run rather than silently inherited.

    What this script will NOT do, by construction:
      * it will not touch ANTHROPIC_API_KEY or any Claude Code setting
      * it will not write the key anywhere, echo it, or leave it set afterwards
      * it will not re-run a cell that is complete and verified
      * it will not exceed -MaxTotalSpendUsd across the whole run

    Usage (from any PowerShell window):
        .\run_production.ps1 -DryRunOnly    prove readiness, no key, no spend
        .\run_production.ps1 -PlanOnly      print the plan and exit
        .\run_production.ps1                run / resume production
        .\run_production.ps1 -Cell <cell>   run exactly that one cell
#>
[CmdletBinding()]
param(
    [switch]$DryRunOnly,
    [switch]$PlanOnly,
    # Central projection is $5.25 for all 32 cells, range $3.98-$6.52.
    # This ceiling is deliberately above the range's top.
    [double]$MaxTotalSpendUsd = 8.00,
    [double]$MaxSpendPerCellUsd = 0.40,
    [int]$MaxCallsPerCell = 120,
    # Stop after this many consecutive cell failures, so a systemic fault
    # cannot quietly spend the whole budget one cell at a time.
    [int]$MaxConsecutiveFailures = 2,
    # Run only the first N remaining cells, then stop. For a staged start.
    [int]$Limit = 0,
    # Run exactly ONE named cell, whatever else remains. For a second,
    # concurrent launcher: -Limit always takes the FIRST remaining cell, so
    # it can never reach a later one while an earlier one is still being
    # written. The cell must still be in the remaining list, so this cannot
    # re-pay for a cell that is already complete and verified.
    [string]$Cell = ''
)

$ErrorActionPreference = 'Stop'
$Impl = $PSScriptRoot
Set-Location $Impl
$Branch  = Split-Path $Impl -Parent
$Reports = Join-Path $Impl 'reports'
if (-not (Test-Path $Reports)) { New-Item -ItemType Directory $Reports | Out-Null }
$Tag = 'prd'

function Write-Rule([string]$t) {
    Write-Host ''
    Write-Host ('-' * 78) -ForegroundColor DarkGray
    Write-Host ("  {0}" -f $t) -ForegroundColor Cyan
    Write-Host ('-' * 78) -ForegroundColor DarkGray
}

# --------------------------------------------------------------------------
# 1. The plan, read from production_plan.py - the single authority on what
#    is done and what is left. Nothing about cells is hard-coded here.
# --------------------------------------------------------------------------
Write-Rule 'PLAN'
& python -X utf8 -I -W ignore production_plan.py
if ($LASTEXITCODE -ne 0) {
    Write-Host '  the plan could not be read; nothing was run.' -ForegroundColor Red
    exit 2
}
$remaining = @(& python -X utf8 -I -W ignore production_plan.py --remaining)
if ($LASTEXITCODE -ne 0) { exit 2 }
$remaining = $remaining | Where-Object { $_ -and $_.Trim() -ne '' }

if ($remaining.Count -eq 0) {
    Write-Host ''
    Write-Host '  every cell is complete and verified. Nothing to run.' -ForegroundColor Green
    exit 0
}
if ($Cell -ne '') {
    $picked = @($remaining | Where-Object { $_ -eq $Cell })
    if ($picked.Count -ne 1) {
        Write-Host ''
        Write-Host ("  -Cell '{0}' is not among the cells still to run." -f $Cell) -ForegroundColor Red
        Write-Host '  It is either complete and verified already, or misspelt.' -ForegroundColor Red
        Write-Host '  Still to run:' -ForegroundColor Red
        foreach ($r in $remaining) { Write-Host ("    {0}" -f $r) -ForegroundColor Red }
        exit 2
    }
    $remaining = $picked
    Write-Host ("  -Cell: only {0} will run, whatever else remains." -f $Cell) -ForegroundColor Yellow
}
if ($Limit -gt 0 -and $remaining.Count -gt $Limit) {
    $remaining = $remaining[0..($Limit - 1)]
    Write-Host ("  -Limit {0}: only the first {0} remaining cells will run." -f $Limit) -ForegroundColor Yellow
}
if ($PlanOnly) { exit 0 }

# --------------------------------------------------------------------------
# 2. Readiness - the offline battery, before any key is asked for
# --------------------------------------------------------------------------
Write-Rule 'READINESS'
& python -X utf8 -I -W ignore tests/run_all.py
if ($LASTEXITCODE -ne 0) {
    Write-Host '  the offline battery did not pass; production will not start.' -ForegroundColor Red
    exit 3
}

if ($DryRunOnly) {
    Write-Rule 'DRY RUN'
    $c = $remaining[0]
    & python -X utf8 -I -W ignore run_malmas.py --cell $c --tag 'dry' `
        --rounds 3 --depth 5 --max-calls 2 --max-spend-usd 0.01 --live --dry-run
    $code = $LASTEXITCODE
    Write-Host ''
    if ($code -eq 0) {
        Write-Host '  dry run passed. No key was requested and nothing was spent.' -ForegroundColor Green
    } else {
        Write-Host '  dry run FAILED.' -ForegroundColor Red
    }
    exit $code
}

# --------------------------------------------------------------------------
# 3. The key - asked for once, hidden, held only in this process
# --------------------------------------------------------------------------
Write-Rule 'API KEY'
Write-Host '  Typed hidden and never echoed. It is set only for this process, is'
Write-Host '  deleted from the environment by the adapter the moment it is read,'
Write-Host '  is never written to disk, and is cleared again when this script ends.'
Write-Host '  Only sha256(key)[:8] is recorded in each run manifest.'
Write-Host ''
Write-Host ("  cells to run : {0}" -f $remaining.Count)
Write-Host ("  ceiling      : `${0:N2} total, `${1:N2} and {2} calls per cell" -f $MaxTotalSpendUsd, $MaxSpendPerCellUsd, $MaxCallsPerCell)
Write-Host ''

# The prompt is RETRIED rather than fatal. The readiness battery runs
# before this point and takes 13-29 minutes, so exiting on a paste that did
# not register charges that whole battery again for one keystroke - and the
# prompt is hidden, so the user cannot see that nothing arrived. Three
# attempts, each normalised and each diagnosed specifically, without ever
# echoing the value. The key itself is never printed; only its length is,
# because a length is what tells the user whether their paste landed.
$plain = $null
for ($attempt = 1; $attempt -le 3; $attempt++) {
    $secure = Read-Host -AsSecureString -Prompt '  MALMAS Anthropic API key'
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    try {
        $raw = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)
    } finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
    $secure = $null
    if ($null -eq $raw) { $raw = '' }

    # A paste can arrive wrapped in the quotes it was copied inside, or with
    # whitespace the terminal kept. Both still carry the key; neither is a
    # reason to charge another battery run.
    $cand = $raw.Trim()
    $stripped = @()
    if ($cand.Length -ne $raw.Length) { $stripped += 'surrounding whitespace' }
    if ($cand.Length -ge 2) {
        $q = $cand.Substring(0, 1)
        if (($q -eq '"' -or $q -eq "'") -and $cand.EndsWith($q)) {
            $cand = $cand.Substring(1, $cand.Length - 2).Trim()
            $stripped += 'surrounding quotes'
        }
    }
    $raw = $null

    if ($cand -eq '') {
        Write-Host ''
        Write-Host '  Nothing arrived at the prompt. It is hidden, so a paste that did' -ForegroundColor Yellow
        Write-Host '  not register looks exactly like pressing Enter. Try right-click' -ForegroundColor Yellow
        Write-Host '  to paste, or Ctrl+Shift+V, then Enter.' -ForegroundColor Yellow
    } elseif (-not $cand.StartsWith('sk-')) {
        Write-Host ''
        Write-Host ('  What arrived does not start with "sk-" ({0} characters read).' -f $cand.Length) -ForegroundColor Yellow
        Write-Host '  Nothing was sent and nothing was stored.' -ForegroundColor Yellow
    } else {
        if ($stripped.Count -gt 0) {
            Write-Host ('  note: {0} removed before use.' -f ($stripped -join ' and ')) -ForegroundColor DarkGray
        }
        if (-not $cand.StartsWith('sk-ant-')) {
            Write-Host '  note: Anthropic keys normally begin "sk-ant-". Accepting it as' -ForegroundColor Yellow
            Write-Host '  given; a wrong key fails on the first call, before any spend.' -ForegroundColor Yellow
        }
        $plain = $cand
        $cand = $null
        break
    }
    $cand = $null
    if ($attempt -lt 3) {
        Write-Host ("  attempt {0} of 3 - try again." -f $attempt) -ForegroundColor Yellow
        Write-Host ''
    }
}
if (-not $plain) {
    Write-Host ''
    Write-Host '  No usable key after 3 attempts. Nothing was sent and nothing was' -ForegroundColor Red
    Write-Host '  stored. The plan and every completed cell are untouched.' -ForegroundColor Red
    exit 4
}
$env:MALMAS_ANTHROPIC_API_KEY = $plain
$plain = $null
Write-Host ('  key accepted ({0} characters). Claude Code is untouched.' -f $env:MALMAS_ANTHROPIC_API_KEY.Length) -ForegroundColor Green

# --------------------------------------------------------------------------
# 4. The cells - sequential, resumable, never re-paying for a finished one
# --------------------------------------------------------------------------
$started = Get-Date
$results = @()
$spent = 0.0
$consecutiveFailures = 0
$i = 0

try {
    foreach ($cell in $remaining) {
        $i++
        Write-Rule ("{0} of {1} - {2}" -f $i, $remaining.Count, $cell)

        # Re-check completion immediately before paying. A cell can have been
        # finished by an earlier interrupted attempt in this same session.
        $stateJson = & python -X utf8 -I -W ignore -c @"
import sys, json
sys.path.insert(0, '.')
from production_plan import run_dir_for
from malmas_adapter import checkpoint
d = run_dir_for(sys.argv[1])
done, why = (False, 'not started')
if d.exists():
    done, why = checkpoint.is_complete(d)
calls, spend = checkpoint.paid_calls_recorded(d) if d.exists() else (0, 0.0)
print(json.dumps({'done': done, 'why': why, 'calls': calls, 'spend': spend}))
"@ $cell
        $state = $stateJson | ConvertFrom-Json
        if ($state.done) {
            Write-Host ('  already complete and verified ({0}); skipped, nothing paid.' -f $state.why) -ForegroundColor Green
            $results += [pscustomobject]@{ Cell = $cell; Outcome = 'skipped'; Spend = 0.0 }
            continue
        }
        if ($state.calls -gt 0) {
            Write-Host ('  a previous attempt spent ${0:N4} over {1} calls and did not complete;' -f $state.spend, $state.calls) -ForegroundColor Yellow
            Write-Host '  its round checkpoints and logs are preserved. This attempt starts the cell afresh.' -ForegroundColor Yellow
        }

        $budgetLeft = $MaxTotalSpendUsd - $spent
        if ($budgetLeft -le $MaxSpendPerCellUsd) {
            Write-Host ('  STOPPING: only ${0:N2} of the ${1:N2} ceiling remains.' -f $budgetLeft, $MaxTotalSpendUsd) -ForegroundColor Yellow
            break
        }
        $cellCap = [Math]::Min($MaxSpendPerCellUsd, $budgetLeft)

        & python -X utf8 -I -W ignore run_malmas.py --cell $cell --tag $Tag `
            --rounds 3 --depth 5 --max-calls $MaxCallsPerCell `
            --max-spend-usd $cellCap --live
        $code = $LASTEXITCODE

        # Spend is read from the append-only record, not from this script's
        # arithmetic, so an interrupted cell still contributes its real cost.
        $after = & python -X utf8 -I -W ignore -c @"
import sys, json
sys.path.insert(0, '.')
from production_plan import run_dir_for
from malmas_adapter import checkpoint
d = run_dir_for(sys.argv[1])
done, why = checkpoint.is_complete(d) if d.exists() else (False, 'absent')
calls, spend = checkpoint.paid_calls_recorded(d) if d.exists() else (0, 0.0)
print(json.dumps({'done': done, 'why': why, 'calls': calls, 'spend': spend}))
"@ $cell
        $a = $after | ConvertFrom-Json
        $spent += [double]$a.spend

        if ($code -eq 0 -and $a.done) {
            Write-Host ('  COMPLETE and verified. {0} calls, ${1:N4}. Running total ${2:N4}.' -f $a.calls, $a.spend, $spent) -ForegroundColor Green
            $results += [pscustomobject]@{ Cell = $cell; Outcome = 'complete'; Spend = [double]$a.spend }
            $consecutiveFailures = 0
        } else {
            $why = if ($a.done) { 'exit code ' + $code } else { $a.why }
            Write-Host ('  NOT COMPLETE ({0}). {1} calls, ${2:N4} spent and recorded.' -f $why, $a.calls, $a.spend) -ForegroundColor Red
            Write-Host '  Nothing paid for is lost: logs, definitions and round checkpoints are on disk.' -ForegroundColor DarkGray
            $results += [pscustomobject]@{ Cell = $cell; Outcome = 'failed'; Spend = [double]$a.spend }
            $consecutiveFailures++
            if ($consecutiveFailures -ge $MaxConsecutiveFailures) {
                Write-Host ''
                Write-Host ('  STOPPING: {0} cells failed in a row. Re-run this script after' -f $consecutiveFailures) -ForegroundColor Red
                Write-Host '  diagnosing; completed cells will be skipped and not paid for again.' -ForegroundColor Red
                break
            }
        }
    }
}
finally {
    Remove-Item Env:\MALMAS_ANTHROPIC_API_KEY -ErrorAction SilentlyContinue
    if ($env:MALMAS_ANTHROPIC_API_KEY) {
        Write-Host '  WARNING: the key variable could not be cleared.' -ForegroundColor Red
    } else {
        Write-Host ''
        Write-Host '  MALMAS_ANTHROPIC_API_KEY cleared.' -ForegroundColor DarkGray
    }
}

# --------------------------------------------------------------------------
# 5. The report
# --------------------------------------------------------------------------
Write-Rule 'SUMMARY'
$elapsed = (Get-Date) - $started
foreach ($r in $results) {
    $c = switch ($r.Outcome) { 'complete' { 'Green' } 'skipped' { 'DarkGray' } default { 'Red' } }
    Write-Host ('  {0,-9} {1,-38} ${2:N4}' -f $r.Outcome, $r.Cell, $r.Spend) -ForegroundColor $c
}
Write-Host ''
Write-Host ('  elapsed      : {0:hh\:mm\:ss}' -f $elapsed)
Write-Host ('  spent now    : ${0:N4} of the ${1:N2} ceiling' -f $spent, $MaxTotalSpendUsd)
Write-Host ''
& python -X utf8 -I -W ignore production_plan.py | Select-Object -Last 8
Write-Host ''
Write-Host '  Re-run this script to continue. Verified cells are skipped and' -ForegroundColor Cyan
Write-Host '  are never paid for twice.' -ForegroundColor Cyan
