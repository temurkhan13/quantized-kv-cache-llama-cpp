"""Marks the saved answers again from the files in this folder and compares the results with the saved ones. Runs no model.
Usage: python reproduce.py     (run with Python 3.12, nothing to install)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = [("Main run, all three ways of marking", "kv-cache-main", ["repaired.py"], "out/results-final.txt"),
        ("Speed", "kv-cache-main", ["out/speed.py"], "out/speed.txt"),
        ("Held Out Lab's test on Gemma", "kv-cache-heldout", ["summary.py"], "out/results-heldout.txt")]
def lines(text):
    """Without empty lines and without the cost of the run, which can't be worked out from the answers."""
    return [l.strip() for l in text.splitlines() if l.strip() and not l.startswith(("=== Money", "Main run so far", "Money, at most"))]
bad = 0
for name, folder, command, saved in JOBS:
    where = os.path.join(HERE, folder)
    r = subprocess.run([sys.executable, "-B", *command], cwd=where, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})
    if r.returncode: bad += 1; print(name + ": FAILED\n" + r.stderr[-800:]); continue
    old = lines(open(os.path.join(where, saved), encoding="utf-8").read()); new = lines(r.stdout); same = old == new; bad += not same
    print(f"{name}: " + (f"same as the saved result, {len(old)} lines" if same else "DIFFERENT, first at: " + next((f"{a!r} / {b!r}" for a, b in zip(old, new) if a != b), f"{len(old)} and {len(new)} lines")))
sys.exit(bool(bad))
