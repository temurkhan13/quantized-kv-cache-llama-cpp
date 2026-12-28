"""Tests the way through a block with a pretend server. No model, no network."""
import collections, importlib, json, sys, time
from unittest import mock
import kvrun
from jobs import job, JOBS
Q = [json.loads(l) for l in open("data/main-questions.jsonl", encoding="utf-8")]; BY = {q["id"]: q for q in Q}
W = dict(calls=0, starts=[], slow=0, ahead=0, refuse=set()); real_time = time.time; time.time = lambda: real_time() + W["ahead"]      # a clock the pretend server can move forward
class Fake:
    def __init__(s, binary, model, cache, extra=(), env=None, places=36864, ub=512): s.cmd = [binary]; s.load_s = 0; s.cache = [("1", str(places), "5", cache, cache)]; s.p = type("P", (), {"poll": lambda _: None})(); W["starts"].append((cache, places, ub))
    def text(s): return "CUDA0 model buffer size =  7165.44 MiB\n CUDA0 KV buffer size =   720.00 MiB\n"
    def stop(s): pass
    def post(s, path, b): return {"prompt": "<user>Hello"}
    def ask(s, q, max_tokens=512):
        W["calls"] += 1; W["ahead"] += W["slow"]; W.setdefault("room", {})[q["kind"]] = max_tokens
        if q["id"] in W["refuse"]: raise ValueError("the server can't use this tool list")
        return dict(text="x", tool_calls=[], finish="stop", read=1, wrote=1, seconds=0)
kvrun.Server = Fake; kvrun.sh = lambda c: ("17000 MiB" if "memory.used" in c else "NVIDIA L40S, 46068 MiB, 1") if "nvidia-smi" in c else "v"; kvrun.download = lambda m, p: {}
_print = print; kvrun.print = lambda *a, **k: None; bad = 0
def check(name, ok):
    global bad; _print("ok  " if ok else "FAIL", name); bad += not ok
answers = lambda d: {tuple(k.split("|")): v for k, v in d.items() if isinstance(v, dict) and "finish" in v}
def run(store, name, **k): W.update(calls=0, starts=[], slow=0, refuse=set()); W.update(k); j = job(name, k.get("attempt", 1)); return kvrun.run_job(j, Q, store, "bin", j["limit_s"], "L40S")
START = [("f16", 36864, 512), ("q8_0", 36864, 512), ("q4_0", 36864, 512), ("f16", 36864, 256)]
def whole(m):
    d = {}; ok = all(run(d, f"{m}-{b}") == "finished" for b in (1, 2, 3, 4)); a = answers(d); c = collections.Counter((t, BY[i]["kind"]) for _, t, i in a); return d, a, ok and len(a) == 3 * 560 + 100 and c == {**{(t, k): n for t in ("f16", "q8", "q4") for k, n in (("tool", 430), ("chain", 130))}, ("noise", "tool"): 77, ("noise", "chain"): 23}
for m in ("qwen3", "gemma", "qwen36"):
    d, a, ok = whole(m); check(f"{m}: four blocks give every question once at each size, and 100 for the noise", ok and len({(t, i) for _, t, i in a}) == len(a)); check(f"{m}: a block starts not squeezed, 8 bit, 4 bit, then batch size 256", W["starts"] == START)
check("room: 512 for tool calls, 1,024 for chains", W["room"] == dict(tool=512, chain=1024))
d = {}; run(d, "qwen3-1"); check("Qwen3 8B, block 1: memory at 3 lengths and 3 sizes comes first", W["starts"] == [(c, p, 512) for p in (8192, 32768, 40960) for c in ("f16", "q8_0", "q4_0")] + START and sum("|size|" in k for k in d) == 9)
r = run(d, "qwen3-1"); check("started again when all is there: asks nothing", r == "finished" and W["calls"] == 0 and W["starts"] == [])
d = {}; r = run(d, "gemma-2", slow=20); n = len(answers(d)); check(f"too slow: a clean end after {n} answers", r == "time limit" and 0 < n < 446)
r = run(d, "gemma-2", attempt=2); check("second attempt: only the missing answers", r == "finished" and W["calls"] == 3 * 140 + 25 - n and len(answers(d)) == 3 * 140 + 25)
one = next(q["id"] for q in Q if q["block"] == 3 and q["kind"] == "tool"); d = {}; r = run(d, "qwen36-3", refuse={one}); e = [k for k, v in answers(d).items() if v["finish"] == "error"]; check("a refused question doesn't stop the block and is marked as our fault", r == "finished" and {k[2] for k in e} == {one} and len(e) >= 3)
r = run(d, "qwen36-3", attempt=2); check("second attempt asks only that question again", r == "finished" and W["calls"] == len(e) and not [1 for v in answers(d).values() if v["finish"] == "error"])
d = {}; run(d, "qwen3-2-tools"); a = answers(d); check("without chains: only tool calls of that block", {BY[i]["kind"] for _, _, i in a} == {"tool"} and {BY[i]["block"] for _, _, i in a} == {2} and sum(t == "f16" for _, t, _ in a) == 108)
d = {}; run(d, "gemma-codes"); a = answers(d); check("codes: 30 at three sizes, room for 2,048, no noise step", len(a) == 90 and {BY[i]["kind"] for _, _, i in a} == {"code16"} and W["room"]["code16"] == 2048 and len(W["starts"]) == 3)
d = {}; run(d, "gemma-1"); j = job("gemma-1"); other = [{**q, "max_tokens": 9} for q in Q]; check("other questions in the same store: refused", "other questions" in kvrun.run_job(j, other, d, "bin", 100, "L40S"))
check("wrong card: nothing is asked", kvrun.run_job(job("gemma-4"), Q, {}, "bin", 1000, "H100") == "wrong card")
check("no block may run longer than Modal's own limit", all(j["limit_s"] + kvrun.GRACE < 4800 for j in JOBS.values()))
time.time = real_time; real = importlib.reload(kvrun); seen = []
with mock.patch.object(real.subprocess, "Popen", side_effect=lambda c, **k: seen.append(c) or (_ for _ in ()).throw(OSError("stop here"))):
    for u in (512, 256):
        try: real.Server("bin", "m", "q4_0", ub=u)
        except OSError: pass
check("the real command: batch size stands once, 512 or 256, all else is the same as in the trial", [c[c.index("-ub") + 1] for c in seen] == ["512", "256"] and all(c.count("-ub") == 1 for c in seen) and [x for x in seen[0] if x != "512"] == [x for x in seen[1] if x != "256"] and set(real.COMMON) <= set(seen[0]))
_print(bad, "failed"); sys.exit(bool(bad))
