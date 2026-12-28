"""Made-up answers for block 1 of Qwen3 8B, to see what after_block.py lets through. No graphics card. Runs at Modal: modal run test_after_block.py"""
import json, os, subprocess, sys
import modal
image = modal.Image.debian_slim(python_version="3.12").add_local_dir(os.path.dirname(os.path.abspath(__file__)), "/root/kv", ignore=["sources/**", "out/**", "**/__pycache__/**", "__pycache__/**"])
app = modal.App("kv-cache-after-block-test")
@app.function(image=image, timeout=300, cpu=1.0, memory=1024, max_containers=1, scaledown_window=2, retries=0)
def go():
    import shutil
    shutil.copytree("/root/kv", "/tmp/kv"); os.chdir("/tmp/kv"); os.makedirs("out", exist_ok=True); sys.path.insert(0, "/tmp/kv")
    Q = [q for q in map(json.loads, open("data/main-questions.jsonl", encoding="utf-8")) if q["block"] == 1]; bad = 0
    with open("out/answers-1.jsonl", "w", encoding="utf-8") as g:
        for n, q in enumerate(Q):
            for t in ("f16", "q8", "q4") + (("noise",) if q.get("noise") else ()):
                a = dict(text="", finish="unparsed" if t == "f16" and n < 3 else "error" if t == "q4" and n == 5 else "stop" if t == "f16" else "length", tool_calls=[], seconds=7.77 if t != "f16" else 1, error="made-up fault" if n == 5 else "")
                g.write(json.dumps({"key": "|".join(("qwen3-1", t, q["id"])), "value": a}) + "\n")
    with open("out/notes-1.jsonl", "w", encoding="utf-8") as g: g.write(json.dumps({"key": "qwen3-1|note|1.00|end", "value": "finished, 446 new answers in this run"}) + "\n")
    def run(f, *a): r = subprocess.run([sys.executable, f, "--start", "2.42", "--billed", "4.50", *a], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
    code, seen = run("after_block.py", "--hand"); code2, whole = run("summary.py"); print(seen); print("---- held back:"); print("\n".join(x for x in whole.splitlines() if x.strip() and x not in seen))
    def check(what, ok):
        nonlocal bad; bad += not ok; print("ok  " if ok else "FAIL", what)
    lines = seen.splitlines(); fault = [i for i, x in enumerate(lines) if x.startswith("=== Faults")][0]
    check("both programs end without an error", code == code2 == 0)
    check("the end of the block is shown", any(x.startswith("Block qwen3-1 ended: finished") for x in lines))
    check("badly formed calls without squeezing are shown: 3", any(x.startswith("f16   ") and "error 500: 3 " in x for x in lines))
    check("the rule for the chains is shown", any(x.startswith("Section 4") for x in lines))
    check("the lost answer and the money are shown", "made-up fault" in seen and "MAY START" in seen)
    check("before the faults, no line about 8 bit, 4 bit or the other batch size", not any(w in x for x in lines[:fault] for w in ("q8", "q4", "noise", "squeezed 0", "7.77", "BREAKS", "won ")))
    check("summary.py does have such lines, so the test means something", any(x.startswith("q8 ") for x in whole.splitlines()))
    check("--hand writes no list", not [f for f in os.listdir("out") if f.startswith("hand")])
    print(bad, "failed"); return bad
@app.local_entrypoint()
def main(): sys.exit(1 if go.remote() else 0)
