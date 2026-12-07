"""Pytest entry point: runs the gate's own selftest and every fixture row.

Stdlib only and offline, like the gate itself. These tests call the same
commands as `make test`, so pytest and make agree on what passing means.
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)


def test_selftest_counts_all_pass():
    p = run([sys.executable, "rag-grounded-gate", "--selftest"])
    assert p.returncode == 0, p.stdout + p.stderr
    m = re.search(r"selftest: (\d+)/(\d+) PASS 0 FAIL", p.stdout)
    assert m, p.stdout
    assert m.group(1) == m.group(2) and int(m.group(1)) > 0


def test_every_fixture_row_matches_expected():
    p = run(["bash", "REPRO.sh"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "REPRO OK" in p.stdout
    assert not re.search(r"^(FAIL|BAD)\b", p.stdout, re.M), p.stdout


def test_valid_fixture_passes_and_broken_one_fails():
    good = run([sys.executable, "rag-grounded-gate", "check", "fixtures/01-valid/answer.json", "fixtures/01-valid/chunks"])
    bad = run([sys.executable, "rag-grounded-gate", "check", "fixtures/04-span-mismatch/answer.json", "fixtures/04-span-mismatch/chunks"])
    assert good.returncode == 0, good.stdout + good.stderr
    assert bad.returncode != 0, bad.stdout
