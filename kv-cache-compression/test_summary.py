"""Made-up results in, known verdicts out."""
import json, subprocess, sys, tempfile, os
Q = [json.loads(l) for l in open("data/trial-questions.jsonl", encoding="utf-8")]; by = lambda k: [q for q in Q if q["kind"] == k]
def A(ok, q, sec=2, **k):
    g = q["gold"]; t = {"gsm": lambda: f"#### {g}", "code": lambda: g[0], "chain": lambda: " ".join(g)}.get(q["kind"], lambda: {"LABEL": "Label: ", "USER": "User: ", "COMPARISON": "Answer: "}[q["answer_type"]] + g if q["kind"] == "oolong" else "")()
    return dict(text=t if ok else "nothing useful", tool_calls=[], finish="stop", read=16000, read_ms=1500, wrote=50, write_ms=500, seconds=sec, from_cache=0, thinking="", **k)
def run(q4, twice, sec, fault=0, billed=1.5, only=None, slow=0, rot=None):
    R = [(f"control|f16|{q['id']}", A(i < 85, q)) for i, q in enumerate(by("gsm"))] + [(f"control|q8|{q['id']}", A(i < 80, q)) for i, q in enumerate(by("gsm"))] + [(f"control|q4|{q['id']}", A(i < q4, q)) for i, q in enumerate(by("gsm"))]
    R += [(f"control|f16again|{q['id']}", {**A(True, q), **({"text": "other"} if i >= twice else {})}) for i, q in enumerate(by("gsm")[:20])]
    for j in ("gemma", "qwen36", "qwen3"):
        for t, n in (("f16", 15), ("q8", 5), ("q4", 5)):
            for k in ("oolong", "tool", "code", "chain"): R += [(f"{j}|{t}|{q['id']}", A(i < 9, q, sec + slow * (q.get("length") == 32768))) for i, q in enumerate(by(k)[:n])]
    if rot is not None: R += [(f"control|q4norot|{q['id']}", A(i < rot, q)) for i, q in enumerate(by("gsm"))]
    if only: R = [x for x in R if only(x[0])]
    if fault: R[0][1].update(finish="error", error="x")
    d = tempfile.mkdtemp(); a, n = os.path.join(d, "answers-1.jsonl"), os.path.join(d, "notes-1.jsonl")
    open(a, "w", encoding="utf-8").write("\n".join(json.dumps({"key": k, "value": v}) for k, v in R)); open(n, "w").write("\n".join(json.dumps(x) for x in ({"key": "gemma|note|1000.00|card", "value": "NVIDIA L40S"}, {"key": "gemma|first start|1", "value": 1000.0}, {"key": "gemma|note|2800.00|end", "value": "finished"})))
    return subprocess.run([sys.executable, "summary.py", "--answers", a, "--billed", str(billed)], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})
bad = 0
def check(name, r, *want):
    global bad; ok = r.returncode == 0 and all(w in r.stdout for w in want); bad += not ok; print("ok  " if ok else "FAIL", name); ok or print(r.stdout[-2500:], r.stderr[-1500:])
r = run(5, 20, 4); check("all good", r, "go         Qwen2.5 7B at 4 bit, under 20 of 100: 5 of 100", "go         The same thing twice", "go         Hours for the main run, 3 of 3", "go         gemma unsqueezed, chain, 3 to 14 of 15: 9 of 15", "change     gemma unsqueezed, tool, 3 to 14 of 15: 0 of 15")
h = 3 * (3 * 520 * 4 + 100 * 4 + 4 * 180) / 3600; check(f"hours worked out by hand: {h:.2f}", r, f"{h:.2f} h, ")
check("money: half a card hour cost 1.50, so 3.00 an hour", r, f"go         Money, at most 25 dollars with the trial: 1.50 so far + {h:.2f} h x 3.00 = {1.5 + 3 * h:.2f}"); check("hours fit, money does not", run(5, 20, 4, billed=2.5), "go         Hours for the main run", "change     Money"); check("no collapse, extra run not there yet", run(60, 20, 4), f"{'unfinished':10} Qwen2.5 7B at 4 bit"); check("no collapse, but without the rotation", run(60, 20, 4, rot=5), f"{'go':10} Qwen2.5 7B at 4 bit, under 20 of 100: 60 of 100, with the rotation off 5 of 100"); check("no collapse either way", run(60, 20, 4, rot=60), f"{'no claim':10} Qwen2.5 7B at 4 bit"); check("not the same twice", run(5, 18, 4), "change     The same thing twice"); check("very different twice", run(5, 9, 4), "STOP       The same thing twice")
check("too slow", run(5, 20, 9), "change     Hours for the main run"); check("one answer lost", run(5, 20, 4, 1), "ASK AGAIN"); g = {q["id"]: q for q in Q}; cnt = {}
def first(n): cnt.clear(); return lambda k: cnt.setdefault(k.rsplit("|", 1)[0] + g[k.split("|")[2]]["kind"], []).append(k) or len(cnt[k.rsplit("|", 1)[0] + g[k.split("|")[2]]["kind"]]) <= n
r = run(5, 20, 4, only=first(12)); check("every row is unfinished when answers are missing", r, *(f"{'unfinished':10} {x}" for x in ("Qwen2.5 7B unsqueezed", "Qwen2.5 7B at 4 bit", "The same thing twice gives the same text, 20 of 20: 12 of 12", "gemma unsqueezed, tool", "gemma unsqueezed, code", "gemma unsqueezed, chain", "gemma: hours", "Hours for the main run, 1 of 3", "Money")))
r = run(5, 20, 4, only=lambda k: "tool" not in k and k.startswith("gemma")); check("a missing kind is shown", r, f"{'unfinished':10} gemma unsqueezed, tool, 3 to 14 of 15: 0 of 0")
r = run(5, 20, 4, slow=10); w = h + 3 * (60 * 3 * 10 + 38 * 60 / 200 * 10) / 3600; check(f"slower long texts count with their share: {w:.2f} hours", r, f"{w:.2f} h, "); print(bad, "failed"); sys.exit(bool(bad))
