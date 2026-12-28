"""Reads the newest out/answers-*.jsonl and out/notes-*.jsonl and says go, change or stop for each row of RULES.md. Usage: py -3 summary.py --billed <dollars from "modal billing summary">"""
import argparse, collections, glob, json
from mark import mark
p = argparse.ArgumentParser(); p.add_argument("--answers"); p.add_argument("--billed", type=float); arg = p.parse_args()
af = arg.answers or sorted(glob.glob("out/answers-*.jsonl"))[-1]; nf = "notes".join(af.rsplit("answers", 1))
Q = {q["id"]: q for f in ("trial", "smoke") for q in (json.loads(l) for l in open(f"data/{f}-questions.jsonl", encoding="utf-8"))}
A = {tuple(r["key"].split("|")): r["value"] for r in map(json.loads, open(af, encoding="utf-8"))}; NOTES = [json.loads(l) for l in open(nf, encoding="utf-8")]
KIND = {"oolong": 200, "tool": 200, "code": 60, "chain": 60}; NOISE = {"oolong": 38, "tool": 38, "code": 12, "chain": 12}     # the main run for one model
LIST = 1.99 + 2 * .0473 + 24 * .008                              # from Modal's price page
used = 0                                                           # card hours so far: from the first start of each attempt to its last note
for n in NOTES:
    if "|first start|" in n["key"] and not n["key"].startswith("smoke"):
        j = n["key"].split("|")[0]; later = [float(x["key"].split("|")[2]) for x in NOTES if x["key"].startswith(j + "|note|") and float(x["key"].split("|")[2]) >= n["value"]]
        starts = [x["value"] for x in NOTES if x["key"].startswith(j + "|first start|") and x["value"] > n["value"]]; later = [t for t in later if not starts or t < min(starts)]
        used += (max(later) - n["value"]) / 3600 if later else 0
PRICE = arg.billed / used if arg.billed and used else LIST        # the real price per card hour, once the credit was read
T = collections.defaultdict(list)
for (j, tag, q), a in A.items(): T[j, tag, Q[q]["kind"]].append((q, a, *mark(Q[q], a)))
print("job, size, kind: right of all | what went wrong | read/s, written/s, seconds each, longest text read")
for k in sorted(T):
    r = T[k]; w = collections.Counter(s for *_, s in r if s != "ok"); ok = [a for _, a, *_ in r if a.get("seconds")]
    rd, rm, wr, wm = (sum(a.get(x, 0) for a in ok) for x in ("read", "read_ms", "wrote", "write_ms"))
    print(*k, f": {sum(x[2] for x in r)} of {len(r)} | {dict(w) or '-'} | {rd / max(rm, 1) * 1000:.0f}, {wr / max(wm, 1) * 1000:.0f}, {sum(a['seconds'] for a in ok) / max(len(ok), 1):.1f}, {max([a.get('read', 0) for a in ok] or [0])}")
share = lambda j, t, k: (sum(x[2] for x in T[j, t, k]), len(T[j, t, k]))
print("\n--- Rules ---")
if not any(k[0] in ("control", "gemma", "qwen36", "qwen3") for k in A): print("only the check without a graphics card is here, nothing to judge"); raise SystemExit
def rule(name, value, verdict): print(f"{verdict:10} {name}: {value}")
UN = "unfinished"
f, m = share("control", "f16", "gsm"); r, n = share("control", "q4", "gsm"); r8, n8 = share("control", "q8", "gsm")
rule("Qwen2.5 7B unsqueezed, 70 of 100 or more", f"{f} of {m}", UN if m < 100 else "go" if f >= 70 else "STOP")
v = UN if n < 100 else "go" if r < 20 else "change"
if v == "change":
    x, y = share("control", "q4norot", "gsm"); v = UN if y < 100 else "go" if x < 20 else "no claim"; r = f"{r} of {n}, with the rotation off {x} of {y}"
rule("Qwen2.5 7B at 4 bit, under 20 of 100", r if isinstance(r, str) else f"{r} of {n}", v); rule("Qwen2.5 7B at 8 bit, nobody has tested it", f"{r8} of {n8}", UN if n8 < 100 else "look")
s = [A["control", "f16", q]["text"] == a["text"] for q, a, *_ in T["control", "f16again", "gsm"] if ("control", "f16", q) in A]
rule("The same thing twice gives the same text, 20 of 20", f"{sum(s)} of {len(s)}", UN if len(s) < 20 else "go" if all(s) else "change" if sum(s) >= 17 else "STOP")
PLAN = {"gemma": {"f16": 15, "q8": 5, "q4": 5}, "qwen36": {"f16": 15, "q8": 5, "q4": 5}, "qwen3": {"f16": 3, "q4": 3}}
LEN = {8192: 70, 16384: 70, 32768: 60}                                 # counting questions of the main run by length, see 05_make_main_questions.py
total = 0; whole = 0
for j, plan in PLAN.items():
    out = full = 0
    for k in KIND:
        r, n = share(j, "f16", k)
        if plan["f16"] < 15: continue
        x = 3 <= r <= 14; full += n >= 15; out += n >= 15 and not x; rule(f"{j} unsqueezed, {k}, 3 to 14 of 15", f"{r} of {n}", UN if n < 15 else "go" if x else "change")
    if out == 4: rule(f"{j}: every kind outside", "", "STOP")
    if any(len(T[j, t, k]) < n for t, n in plan.items() for k in KIND): rule(f"{j}: hours of the main run", "answers are missing", UN); continue
    whole += 1; mean = lambda v: sum(v) / len(v)
    def sec(t, k):                                                       # mean seconds, for counting weighed by the lengths of the main run
        v = lambda L: [a.get("seconds", 0) for q, a, *_ in T[j, t, k] if L is None or Q[q]["length"] == L]
        return mean(v(None)) if k != "oolong" else sum(n * mean(v(L)) for L, n in LEN.items()) / 200
    tags = [t if t in plan else "q4" for t in ("f16", "q8", "q4")]      # qwen3 has no q8 in the trial: q4 stands in
    ask = sum(KIND[k] * sum(sec(t, k) for t in tags) + NOISE[k] * sec("f16", k) for k in KIND)
    mod = next((n["value"] for n in NOTES if n["key"].startswith(j + "|note|") and n["key"].endswith("|model")), {}); load = [n["value"]["load_s"] for n in NOTES if n["key"].startswith(j + "|") and "|start " in n["key"]]
    extra = 4 * (mod.get("download_s", 120) + mod.get("checksum_s", 30) + 30) + 14 * (sum(load) / max(len(load), 1))   # 4 runs, 14 server starts
    h = (ask + extra) / 3600; total += h; print(f"           {j}: main run {h:.2f} hours, of these {extra / 3600:.2f} for loading, {h * PRICE:.2f} dollars")
rule(f"Hours for the main run, {whole} of 3 models, 9 or less", f"{total:.2f} h, {total * PRICE:.2f} dollars", UN if whole < 3 else "go" if total <= 9 else "change")
if arg.billed is None: rule("Money, at most 25 dollars with the trial", "read 'modal billing summary' and give --billed", UN)
else: all_ = arg.billed + total * PRICE; rule("Money, at most 25 dollars with the trial", f"{arg.billed:.2f} so far + {total:.2f} h x {PRICE:.2f} = {all_:.2f}", UN if whole < 3 else "go" if all_ <= 25 else "change")
err = [(k, a.get("error"), s) for k, a in A.items() for s in [mark(Q[k[2]], a)[1]] if s == "run error" or s.startswith("checker")]; rule("Answers lost by our own fault, 0", len(err), "go" if not err else "ASK AGAIN"); [print("   ", e) for e in err[:10]]
th = sum(bool(a.get("thinking")) for a in A.values()); rule("Answers with thinking in them, 0", th, "go" if not th else "STOP"); c = sum(a.get("from_cache", 0) > 0 for a in A.values()); rule("Answers that reused an old cache, 0", c, "go" if not c else "STOP")
for n in NOTES:
    if any(n["key"].endswith(x) for x in ("|card", "|program", "|end", "|skipped")) or "|memory" in n["key"]: print(n["key"], n["value"])
    if "|start " in n["key"]: print(n["key"], n["value"]["cache"], "load", n["value"]["load_s"])
