"""What may be seen after a block, before the model is finished: the rule for Qwen3 8B's chains, the answers that were not squeezed, faults and money. No score with a squeezed cache.
It runs summary.py and lets only these lines through. Usage: py -3 after_block.py --start 2.42 --billed 4.60"""
import glob, json, subprocess, sys
for n in map(json.loads, open(sorted(glob.glob("out/notes-*.jsonl"))[-1], encoding="utf-8")):      # how each block ended, so nobody has to open its run log
    if n["key"].endswith("|end") and not n["key"].startswith("smoke"): print("Block", n["key"].split("|")[0], "ended:", n["value"])
r = subprocess.run([sys.executable, "summary.py", *[a for a in sys.argv[1:] if a != "--hand"]], capture_output=True, text=True, encoding="utf-8"); part = ""
for line in r.stdout.splitlines():
    if line.startswith("==="): part = line
    if part.startswith(("=== Faults", "=== Money")):
        if not line.startswith("16 codes"): print(line)
    elif line.startswith("==="): print(line) if "Gaps" not in line and "Memory" not in line else None
    elif line.startswith(("Section 4", "Taken out", "f16 ")): print(line)
print(r.stderr[-2000:]); sys.exit(r.returncode)
