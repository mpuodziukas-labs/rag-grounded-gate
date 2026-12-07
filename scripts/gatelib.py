"""Shared helpers for regen.py and mutants.py. Stdlib only, no network, no randomness."""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = os.path.join(ROOT, "rag-grounded-gate")


def expected():
    """[(fixture, expected_exit)] from fixtures/expected.tsv, the single source for REPRO.sh and regen."""
    rows = []
    with open(os.path.join(ROOT, "fixtures", "expected.tsv")) as f:
        for line in f:
            line = line.rstrip("\n")
            if line:
                name, rc = line.split("\t")
                rows.append((name, int(rc)))
    return rows


def run_gate(gate, args):
    p = subprocess.run([sys.executable, gate] + args, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, p.stdout, p.stderr


def run_fixtures(gate):
    """[(fixture, expected_rc, actual_rc, failed_checks)] for every fixture in expected.tsv."""
    out = []
    for name, exp in expected():
        d = os.path.join(ROOT, "fixtures", name)
        rc, so, _ = run_gate(gate, ["check", os.path.join(d, "answer.json"), os.path.join(d, "chunks")])
        failed = []
        try:
            verdict = json.loads(so)
            failed = [k for k, v in verdict["checks"].items() if not v["ok"]]
        except (ValueError, KeyError):
            failed = ["unparseable verdict"]
        out.append((name, exp, rc, failed))
    return out


def selftest_counts(gate):
    """(passed, total, rc) parsed from the gate's own summary line; (0, 0, rc) if the line is absent."""
    rc, so, _ = run_gate(gate, ["--selftest"])
    m = re.search(r"(\d+)/(\d+) PASS (\d+) FAIL", so)
    if not m:
        return 0, 0, rc
    return int(m.group(1)), int(m.group(2)), rc


def healthy(gate):
    """True when the gate under test passes its selftest and returns the expected exit on every fixture."""
    p, t, rc = selftest_counts(gate)
    fx = run_fixtures(gate)
    return rc == 0 and t > 0 and p == t and all(e == a for _, e, a, _ in fx)
