"""Tests the lines of kvrun.py that are new since the trial, with a pretend server. No model, no network."""
import json, sys, time
import kvrun
Q = [json.loads(l) for l in open("data/retest-questions.jsonl", encoding="utf-8")]
W = {"calls": 0, "starts": [], "wrong": set(), "slow": 0, "ahead": 0}
real_time = time.time; time.time = lambda: real_time() + W["ahead"]          # a clock the pretend server can move forward
class Fake:
    def __init__(s, binary, model, cache, extra=(), env=None, places=36864):
        s.cmd = [binary, "-ctk", cache, "-c", str(places)]; s.load_s = 0; s.cache = [("1", str(places), "5", cache, cache)]; s.p = type("P", (), {"poll": lambda _: None})(); W["starts"].append((cache, places)); W["ahead"] += W["slow"]
    def text(s): return "load_tensors:        CUDA0 model buffer size =  7165.44 MiB\n llama_kv_cache:      CUDA0 KV buffer size =   720.00 MiB\n llama_kv_cache:      CUDA0 rotation buffer size =     2.70 MiB\n sched_reserve:      CUDA0 compute buffer size =   180.52 MiB\n"
    def stop(s): pass
    def post(s, path, b): return {"prompt": "<user>Hello"}
    def ask(s, q, max_tokens=512):
        W["calls"] += 1; W.setdefault("room", {})[q["id"]] = max_tokens
        t = "nothing" if q["id"] in W["wrong"] or q["kind"] == "oolong" else "\n".join(q["gold"]); return dict(text=t, tool_calls=[], finish="stop", read=1, wrote=1, seconds=0)
kvrun.Server = Fake; kvrun.sh = lambda c: ("17000 MiB" if "memory.used" in c else "NVIDIA L40S, 46068 MiB, 1") if "nvidia-smi" in c else "v"; kvrun.download = lambda m, p: {}
from jobs import job
_print = print; kvrun.print = lambda *a, **k: None; bad = 0
def check(name, ok):
    global bad; _print("ok  " if ok else "FAIL", name); bad += not ok
answers = lambda d: {k: v for k, v in d.items() if isinstance(v, dict) and "finish" in v}
sizes = lambda d: {k: v for k, v in d.items() if "|size|" in k}
def run(store, **k):
    W.update(calls=0, starts=[], wrong=set(), slow=0); W.update(k); j = job("gemma"); j["limit_s"] = k.get("limit", j["limit_s"]); return kvrun.run_job(j, Q, store, "bin", j["limit_s"], "L40S")
n = {k: sum(q["kind"] == k for q in Q) for k in ("chain", "oolong", "code4", "code8", "code16")}
d = {}; r = run(d); check(f"all 8-code answers right: 16 codes are asked too, {len(answers(d))} answers", r == "finished" and len(answers(d)) == sum(n.values()))
check("room for each kind: 1,024, 128, 512, 1,024, 2,048", {q["kind"]: W["room"][q["id"]] for q in Q} == dict(chain=1024, oolong=128, code4=512, code8=1024, code16=2048))
check("memory: 2 lengths and 3 sizes, after the 8 codes and before the 16", len(sizes(d)) == 6 and W["starts"] == [("f16", 36864)] + [(c, p) for p in (8192, 262144) for c in ("f16", "q8_0", "q4_0")] + [("f16", 36864)] and all(len(v["buffers"]) == 4 and v["card_used"] for v in sizes(d).values()))
r = run(d); check("started again when all is there: asks and measures nothing", r == "finished" and W["calls"] == 0 and W["starts"] == [])
d = {}; one = next(q["id"] for q in Q if q["kind"] == "code8"); r = run(d, wrong={one}); check("one 8-code answer wrong: 16 codes are left out, with a note", len(answers(d)) == sum(n.values()) - n["code16"] and any("|skipped code16" in k for k in d) and len(sizes(d)) == 6)
d = {}; r = run(d, slow=100, limit=400); check(f"slow starts: all questions but the 16 codes answered, then {len(sizes(d))} of 6 memory figures, clean end", "time limit" in r and 0 < len(sizes(d)) < 6 and len(answers(d)) == sum(n.values()) - n["code16"] and any("memory figures not complete" in str(v) for v in d.values()))
r = run(d); check("started again with time: only the missing figures and the 16 codes", r == "finished" and len(sizes(d)) == 6 and W["calls"] == n["code16"])
time.time = real_time
import importlib; from unittest import mock
real = importlib.reload(kvrun); seen = []
with mock.patch.object(real.subprocess, "Popen", side_effect=lambda c, **k: seen.append(c) or (_ for _ in ()).throw(OSError("stop here"))):
    for p in (36864, 262144):
        try: real.Server("bin", "m", "q4_0", places=p)
        except OSError: pass
check("the real command names the places once, everything else is as in the trial", [c[c.index("-c") + 1] for c in seen] == ["36864", "262144"] and all(c.count("-c") == 1 for c in seen) and [x for x in seen[0] if x != "36864"] == [x for x in seen[1] if x != "262144"] and set(real.COMMON) <= set(seen[0]))
_print(bad, "failed"); sys.exit(bool(bad))
