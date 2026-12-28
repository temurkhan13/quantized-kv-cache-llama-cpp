# Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.
"""Copies everything out of the Modal Dict to this PC. Run with python fetch.py. Deletes nothing."""
import json, modal, os, time
D = modal.Dict.from_name("kv-cache-heldout"); A, N = [], []
for k, v in D.items(): (A if isinstance(v, dict) and "finish" in v else N).append({"key": k, "value": v})
A.sort(key=lambda x: x["key"]); N.sort(key=lambda x: x["key"]); os.makedirs("out", exist_ok=True); t = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
for n, R in (("answers", A), ("notes", N)):
    with open(f"out/{n}-{t}.jsonl", "w", encoding="utf-8", newline="\n") as g:
        for r in R: g.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(A), "answers,", len(N), "notes, out/*-" + t)
