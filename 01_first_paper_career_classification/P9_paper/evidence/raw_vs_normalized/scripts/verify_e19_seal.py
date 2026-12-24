# -*- coding: utf-8 -*-
"""Re-verify the E19 seal. Read-only; writes nothing, so it can be run at any time.

Re-hashes every artefact in provenance/E19_ARTEFACT_MANIFEST.csv, recomputes the root over
`path\\0size\\0sha256\\n` lines in manifest order and compares it with the root declared in
provenance/E19_FROZEN.txt. Also re-verifies that the two SOURCE freeze roots are still the ones
E19 was computed from.

The three sealing artefacts (E19_ARTEFACT_MANIFEST.csv, E19_FROZEN.txt,
E19_PROVENANCE_SEALED.json) are written after the manifest and are therefore not members of it,
exactly as ARTEFACT_MANIFEST.csv and FROZEN.txt are not members of the two representation
freezes.

Usage:  python -I verify_e19_seal.py "<Final Data root>"
"""
import csv, hashlib, io, os, sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
SRC = {"RAW": (os.path.join(ROOT, "research", "academic_research", "04_raw_E11_E18",
                            "e18_freeze", "results"),
               "01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5"),
       "NORMALIZED": (os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18",
                                   "e18_freeze", "results"),
                      "5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f")}


def check(base, manifest):
    rows = list(csv.DictReader(io.open(os.path.join(base, manifest), encoding='utf-8-sig')))
    h, bad = hashlib.sha256(), []
    for r in rows:
        fp = os.path.join(base, r['path'])
        if not os.path.exists(fp):
            bad.append(r['path'] + " (missing)")
            continue
        d = open(fp, 'rb').read()
        if hashlib.sha256(d).hexdigest() != r['sha256'] or str(len(d)) != str(r['size_bytes']).strip():
            bad.append(r['path'])
        h.update(("%s\0%s\0%s\n" % (r['path'], r['size_bytes'], r['sha256'])).encode('utf-8'))
    return len(rows), bad, h.hexdigest()


ok = True
for name, (base, expect) in SRC.items():
    n, bad, root = check(base, "ARTEFACT_MANIFEST.csv")
    good = root == expect and not bad
    ok &= good
    print("%-11s source freeze  %-5s  %s  (%d artefacts, %d mismatches)"
          % (name, "PASS" if good else "FAIL", root, n, len(bad)))

n, bad, root = check(OUT, os.path.join("provenance", "E19_ARTEFACT_MANIFEST.csv"))
txt = io.open(os.path.join(OUT, "provenance", "E19_FROZEN.txt"), encoding='utf-8').read()
declared = [l.split(": ", 1)[1].strip() for l in txt.splitlines() if l.startswith("root_sha256")][0]
good = root == declared and not bad
ok &= good
print("%-11s E19 seal       %-5s  %s  (%d artefacts, %d mismatches)"
      % ("E19", "PASS" if good else "FAIL", root, n, len(bad)))
if bad:
    for b in bad[:20]:
        print("    mismatch: %s" % b)
print("\nSEAL %s" % ("VERIFIED" if ok else "BROKEN"))
sys.exit(0 if ok else 1)
