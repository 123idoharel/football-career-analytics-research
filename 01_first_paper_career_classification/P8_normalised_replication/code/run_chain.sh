#!/usr/bin/env bash
# The E10 -> E17 chain, run after Phase A has finished all 64 pairs. Every step must exit 0 or the chain stops
# there (a STOP gate is never worked around). It ends at the first interpretive pause: the H1 / H2 labels.
#   then: run_phase2.py findings -> freeze -> h2b (pauses once for the H2B label) -> package
# Usage: bash run_chain.sh  [from-step]     steps: gate phase-b verify validate e10-summary compute
cd "$(dirname "$0")" || exit 2
PY=../../.venv-research/Scripts/python.exe
LOG=../logs/chain.log
mkdir -p ../logs
STEPS=(gate phase-b verify validate e10-summary compute)
start=${1:-gate}
run=0
for s in "${STEPS[@]}"; do
  [ "$s" = "$start" ] && run=1
  [ $run = 1 ] || continue
  echo "[$(date -u +%FT%TZ)] CHAIN step $s" | tee -a "$LOG"
  case $s in
    gate|phase-b|verify|validate) "$PY" run_e10.py "$s" ;;
    e10-summary) "$PY" run_phase2.py e10-summary ;;
    compute) "$PY" run_phase2.py compute --shap-workers 4 ;;
  esac
  rc=$?
  echo "[$(date -u +%FT%TZ)] CHAIN step $s exit $rc" | tee -a "$LOG"
  if [ $rc -ne 0 ]; then echo "CHAIN STOPPED at $s (exit $rc)" | tee -a "$LOG"; exit $rc; fi
done
echo "CHAIN REACHED THE H1/H2 LABEL PAUSE" | tee -a "$LOG"
