"""
Phase 2 (E11-E18) and Phase 3 (H2B) runner, plus the three return summaries and the package files.

    python run_phase2.py e10-summary          SAGI_E10_RESULT_SUMMARY.md (after validate_e10 exits 0)
    python run_phase2.py compute [--shap-workers 4]
                                              E11 E12 E13 E14 E15 E16 E17 (evidence only), in order
    python run_phase2.py findings             E13 + E15 findings from findings_labels/H1.json, H2.json
    python run_phase2.py freeze               E18, then spec/validate_e11_e18.py (exit 0 required)
    python run_phase2.py h2b                  H2B (needs findings_labels/H2B.json), then spec/validate_h2b.py
    python run_phase2.py package              the two remaining summaries, EXECUTION_STATE, CHECKPOINT_MANIFEST
    python run_phase2.py <stage>              one stage: e11 e12 e13 e14 e15 e16 e17

Exit codes: 0 done · 1 a STOP gate failed (nothing downstream runs) · 3 waiting for an interpretive label.
E19 is never run.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

if os.environ.get("PYTHONHASHSEED") != "42" or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1":
    env = dict(os.environ, PYTHONHASHSEED="42", CUDA_VISIBLE_DEVICES="-1", TF_CPP_MIN_LOG_LEVEL="2",
               PYTHONIOENCODING="utf-8")
    sys.exit(subprocess.call([sys.executable] + sys.argv, env=env))

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE))
from p2_common import CKPT, D14, DH2B, E08_DIR, PACKAGE, RUN_DIR, StageStop, utc_now  # noqa: E402
from run_e10 import run_log  # noqa: E402


def stage(name, fn):
    t0 = time.perf_counter()
    print(f"[{utc_now()}] ===== {name} =====", flush=True)
    fn()
    run_log(name, "STAGE", "PASS", time.perf_counter() - t0)


def e14(workers):
    import p2_e14
    D14.mkdir(parents=True, exist_ok=True)
    logs = RUN_DIR / "logs" / "e14_workers"
    logs.mkdir(parents=True, exist_ok=True)
    procs = []
    for w in range(workers):
        fh = open(logs / f"w{w}.log", "a", encoding="utf-8")
        procs.append((subprocess.Popen([sys.executable, str(CODE / "p2_e14.py"), "worker", "--worker-id", str(w),
                                        "--n-workers", str(workers)], stdout=fh, stderr=subprocess.STDOUT,
                                       cwd=str(CODE), env=dict(os.environ, PYTHONWARNINGS="ignore")), fh))
    rcs = []
    for p, fh in procs:
        rcs.append(p.wait())
        fh.close()
    if any(rcs):
        raise StageStop(f"E14 worker exit codes {rcs} - see logs/e14_workers/")
    p2_e14.consolidate()


def cmd_compute(a):
    import p2_e11, p2_e12, p2_e13, p2_e15, p2_e16, p2_e17
    for name, fn in (("E11", p2_e11.run), ("E12", p2_e12.run), ("E13", p2_e13.run),
                     ("E14", lambda: e14(a.shap_workers)), ("E15", p2_e15.run), ("E16", p2_e16.run),
                     ("E17", p2_e17.run)):
        if a.skip and name in a.skip:
            continue
        stage(name, fn)
    import p2_e13 as e13
    print("\n" + e13.evidence_text())
    print("\nEvidence complete. Next: write findings_labels/H1.json and H2.json, then `run_phase2.py findings`.")


def cmd_findings(_):
    import p2_e13, p2_e15
    stage("E13_FINDINGS", p2_e13.findings)
    stage("E15_FINDINGS", p2_e15.findings)


def validate_p2():
    rc = subprocess.call([sys.executable, str(PACKAGE / "spec" / "validate_e11_e18.py"), str(RUN_DIR),
                          "--e07root", str(CKPT), "--e08root", str(E08_DIR), "--e10root", str(RUN_DIR)],
                         cwd=str(RUN_DIR))
    run_log("E11-E18", "VALIDATE", f"spec/validate_e11_e18.py exit {rc}")
    return rc


def cmd_freeze(_):
    import p2_e18
    stage("E18", p2_e18.run)
    rc = validate_p2()
    if rc != 0:
        raise StageStop(f"validate_e11_e18.py exit {rc}")


def cmd_h2b(_):
    import p3_h2b
    stage("H2B", p3_h2b.run)
    rc = subprocess.call([sys.executable, str(PACKAGE / "spec" / "validate_h2b.py"), str(DH2B),
                          "--e07root", str(CKPT), "--e09root", str(E08_DIR), "--e14root", str(RUN_DIR),
                          "--e15root", str(RUN_DIR), "--e18root", str(RUN_DIR), "--out", str(RUN_DIR)],
                         cwd=str(RUN_DIR))
    run_log("H2B", "VALIDATE", f"spec/validate_h2b.py exit {rc}")
    if rc != 0:
        raise StageStop(f"validate_h2b.py exit {rc}")


def cmd_e10_summary(_):
    import summaries
    summaries.e10()


def cmd_package(_):
    import summaries
    summaries.phase2()
    summaries.h2b()
    summaries.package()


def one(name):
    def f(a):
        import importlib
        if name == "e14":
            return stage("E14", lambda: e14(a.shap_workers))
        m = importlib.import_module(f"p2_{name}")
        stage(name.upper(), m.run)
    return f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["e10-summary", "compute", "findings", "freeze", "h2b", "package", "e11", "e12",
                                    "e13", "e14", "e15", "e16", "e17"])
    ap.add_argument("--shap-workers", type=int, default=4)
    ap.add_argument("--skip", nargs="*", default=[])
    a = ap.parse_args()
    cmds = {"e10-summary": cmd_e10_summary, "compute": cmd_compute, "findings": cmd_findings, "freeze": cmd_freeze,
            "h2b": cmd_h2b, "package": cmd_package}
    try:
        (cmds.get(a.cmd) or one(a.cmd))(a)
    except StageStop as e:
        print(f"\nSTOP: {e}", flush=True)
        run_log(a.cmd, "STOP", str(e)[:300])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
