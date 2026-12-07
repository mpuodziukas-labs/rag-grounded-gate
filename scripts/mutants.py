"""Mutation proof: plant one break at a time in a copy of the gate; the selftest plus the
fixture table must catch every one. Exit 1 if any mutant survives or the control fails.

    python3 scripts/mutants.py
"""
import os
import stat
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gatelib  # noqa: E402

# (name, exact source text, replacement). Each old text must occur exactly once.
MUTANTS = [
    ("span check always passes", "        if span not in body:\n            return False,", "        if False:\n            return False,"),
    ("sha pin always passes", "        if actual not in grounded:", "        if False:"),
    ("source floor always passes", "    ok = distinct >= source_min", "    ok = True"),
    ("freshness ignores ttl", "if (gen_dt - chunk_dt).total_seconds() > ttl and not stale_flag:", "if False:"),
    ("attribution ratio always passes", "    ok = ratio >= attr_min", "    ok = True"),
    ("abstention never enforced", '    ok = answer.get("answer") == ABSTAIN\n    detail', "    ok = True\n    detail"),
    ("exit code always 0 on ungrounded", '    return 0 if verdict["ok"] else 1\n\ndef run_canary_like', "    return 0\n\ndef run_canary_like"),
    ("schema failure not exit 2", '        return 2\n    return 0 if verdict["ok"] else 1\n\ndef run_canary_like', '        return 1\n    return 0 if verdict["ok"] else 1\n\ndef run_canary_like'),
]


def run():
    """(killed, total, survivors, control_ok)."""
    with open(gatelib.GATE) as f:
        src = f.read()
    control_ok = gatelib.healthy(gatelib.GATE)
    killed, survivors = 0, []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (name, old, new) in enumerate(MUTANTS):
            if src.count(old) != 1:
                survivors.append(name + " (mutation did not apply exactly once)")
                continue
            path = os.path.join(tmp, "gate%d" % i)
            with open(path, "w") as f:
                f.write(src.replace(old, new))
            os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
            if gatelib.healthy(path):
                survivors.append(name)
            else:
                killed += 1
    return killed, len(MUTANTS), survivors, control_ok


def main():
    killed, total, survivors, control_ok = run()
    print("control (unmutated gate passes selftest and fixtures): %s" % ("yes" if control_ok else "NO"))
    for s in survivors:
        print("SURVIVED: %s" % s)
    print("mutants killed %d/%d" % (killed, total))
    return 0 if control_ok and not survivors and total >= 3 else 1


if __name__ == "__main__":
    sys.exit(main())
