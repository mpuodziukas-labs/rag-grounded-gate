"""Rebuild the README results block and SHA256SUMS from the code. Deterministic: no clock,
no randomness, no network. Exit 1 if the gate disagrees with fixtures/expected.tsv.

    python3 scripts/regen.py
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gatelib  # noqa: E402
import mutants  # noqa: E402

START, END = "<!-- regen:start -->", "<!-- regen:end -->"
SKIP_DIRS = {".git", "__pycache__"}
SKIP_FILES = {"SHA256SUMS", ".DS_Store"}


def table():
    fx = gatelib.run_fixtures(gatelib.GATE)
    passed, total, _ = gatelib.selftest_counts(gatelib.GATE)
    killed, n_mut, _, _ = mutants.run()
    matched = sum(1 for _, e, a, _ in fx if e == a)
    # Baseline: a gate that accepts every answer (always exit 0).
    base = sum(1 for _, e, _, _ in fx if e == 0)
    lines = [
        "| fixture | expected exit | gate exit | failing checks |",
        "|---|---|---|---|",
    ]
    for name, e, a, failed in fx:
        lines.append("| `%s` | %d | %d | %s |" % (name, e, a, ", ".join(failed) or "none"))
    lines += [
        "",
        "| measure | result |",
        "|---|---|",
        "| gate exit matches expected, fixtures | %d/%d |" % (matched, len(fx)),
        "| baseline `accept every answer` matches expected, fixtures | %d/%d |" % (base, len(fx)),
        "| built-in selftest assertions | %d/%d |" % (passed, total),
        "| planted breaks caught by selftest plus fixtures | %d/%d |" % (killed, n_mut),
    ]
    return "\n".join(lines), matched == len(fx)


def sums():
    rows = []
    for d, dirs, files in os.walk(gatelib.ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for fn in files:
            if fn in SKIP_FILES or fn.endswith(".pyc"):
                continue
            full = os.path.join(d, fn)
            rel = os.path.relpath(full, gatelib.ROOT)
            with open(full, "rb") as f:
                rows.append((rel, hashlib.sha256(f.read()).hexdigest()))
    rows.sort(key=lambda r: r[0].encode())
    return "".join("%s  %s\n" % (h, r) for r, h in rows)


def main():
    readme = os.path.join(gatelib.ROOT, "README.md")
    with open(readme) as f:
        text = f.read()
    if text.count(START) != 1 or text.count(END) != 1:
        print("README.md needs exactly one %s and one %s marker" % (START, END), file=sys.stderr)
        return 1
    block, ok = table()
    head, rest = text.split(START)
    tail = rest.split(END)[1]
    with open(readme, "w") as f:
        f.write(head + START + "\n" + block + "\n" + END + tail)
    with open(os.path.join(gatelib.ROOT, "SHA256SUMS"), "w") as f:
        f.write(sums())
    print(block)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
