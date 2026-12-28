"""Reads the newest out/answers-*.jsonl and out/notes-*.jsonl and holds them against RULES.md. Usage: py -3 summary.py --billed 0.71"""
import argparse, glob, json, math
from mark import mark
P = argparse.ArgumentParser(); P.add_argument("--answers"); P.add_argument("--notes"); P.add_argument("--billed", type=float); arg = P.parse_args()
read = lambda f: [json.loads(l) for l in open(f, encoding="utf-8")]
A = {tuple(r["key"].split("|")[:3]): r["value"] for r in read(arg.answers or sorted(glob.glob("out/answers-*.jsonl"))[-1])}; N = read(arg.notes or sorted(glob.glob("out/notes-*.jsonl"))[-1])
Q = {q["id"]: q for q in read("data/retest-questions.jsonl")}; MODELS = ("gemma", "qwen36"); K = {k: [i for i in Q if Q[i]["kind"] == k] for k in ("chain", "oolong", "code4", "code8", "code16")}
def res(j, k):
    r = [(i, A[j, "f16", i]) for i in K[k] if (j, "f16", i) in A and A[j, "f16", i]["finish"] != "error"]; return r, sum(mark(Q[i], a)[0] for i, a in r)
def line(name, value, verdict): print(f"{verdict:<11}{name}: {value}")
for j in MODELS:
    for k in K:
        r, right = res(j, k)
        if not r: print(j, k, "not asked"); continue
        states = {}
        for i, a in r: s = mark(Q[i], a)[1]; states[s] = states.get(s, 0) + 1
        print(j, k, f"{right} of {len(r)} |", states, "| wrote up to", max(a["wrote"] for _, a in r), "| seconds each", round(sum(a["seconds"] for _, a in r) / len(r), 1))
print("\n--- Rules ---")
G = sum(Q[i]["guess"] for i in K["oolong"]); need = math.ceil(G + 0.20 * len(K["oolong"])); v = {}
for j in MODELS:
    r, right = res(j, "oolong"); full = len(r) == len(K["oolong"]); v[j] = None if not full else right >= need
    line(f"{j}: counting, at least {need} of {len(K['oolong'])} (guessing gives {G:.1f})", f"{right} of {len(r)}", "unfinished" if not full else "go" if v[j] else "OUT")
line("Counting", "", "unfinished" if None in v.values() else "STAYS" if all(v.values()) else "GOES")
for j in MODELS:
    r, right = res(j, "chain"); cut = sum(a["finish"] == "length" for _, a in r)
    line(f"{j}: chains still cut off at 1,024, at most 1 of 6", f"{cut} of {len(r)}", "unfinished" if len(r) < 6 else "go" if cut <= 1 else "change")
level = None; whole = True
for k in ("code4", "code8", "code16"):
    x = {}
    for j in MODELS:
        r, right = res(j, k); skipped = k == "code16" and any(n["key"].startswith(f"{j}|note|") and "|skipped code16" in n["key"] for n in N)
        x[j] = "too easy" if len(r) == 15 and right == 15 else "too hard" if len(r) == 15 and right < 3 else "good" if len(r) == 15 else "not needed" if skipped else None
        line(f"{j}: {k}, 3 to 14 of 15", f"{right} of {len(r)}", x[j] or "unfinished")
    if level is None and None in x.values(): whole = False
    if level is None and "good" in x.values() and "too hard" not in x.values(): level = k
line("Codes, the first level that is good for one model and too hard for none", level or "none", "unfinished" if not whole else "TAKE" if level else "GOES")
line("Answers lost by our own fault, 0", sum(a["finish"] == "error" for a in A.values()), "look"); line("Answers with thinking in them, 0", sum(bool(a.get("thinking")) for a in A.values()), "look"); line("Answers that reused an old cache, 0", sum(a.get("from_cache", 0) > 0 for a in A.values()), "look")
old = {tuple(r["key"].split("|")[:3]): r["value"] for f in sorted(glob.glob("../kv-cache-compression/out/answers-*.jsonl"))[-1:] for r in read(f)}
same = [A[j, "f16", i]["text"].startswith(old[j, "f16", i]["text"]) for j in MODELS for i in K["chain"] if (j, "f16", i) in A and (j, "f16", i) in old]
if same: line("Chains begin with the same text as in the trial, on another day and card", f"{sum(same)} of {len(same)}", "look")
if arg.billed is not None: line("Money, at most 1 dollar", arg.billed, "go" if arg.billed <= 1 else "OVER")
print("\n--- Card before the first question and after the last ---")
for n in N:
    if "|memory " in n["key"]: print(n["key"].split("|")[0], n["key"].split("|")[-1], n["value"])
print("\n--- Memory, MiB ---\nmodel, places, size: model + cache + fixed state + working space + rotation table on the card | all the card says")
for n in sorted((n for n in N if "|size|" in n["key"] and not n["key"].startswith("smoke")), key=lambda n: (n["key"].split("|")[0], n["value"]["places"], n["key"])):
    x = n["value"]; b = lambda kind: sum(float(z) for w, t, z in x["buffers"] if t == kind and "Host" not in w); print(*n["key"].split("|")[:1], x["places"], n["key"].split("|")[-1], f"{b('model'):.0f} + {b('KV'):.0f} + {b('RS'):.0f} + {b('compute'):.0f} + {b('rotation'):.0f} |", x["card_used"])
