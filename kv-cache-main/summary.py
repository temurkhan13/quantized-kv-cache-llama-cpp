# Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.
"""Reads the newest out/answers-*.jsonl and out/notes-*.jsonl and holds them against RULES.md.
py -3 summary.py --start 2.48 --billed 5.10     --start: Modal's summary before the first block, --billed: now
py -3 summary.py --hand                         also writes the lists for reading by hand, with the cache size hidden"""
import argparse, collections, glob, json, random
from mark import mark
from stats import paired, mean_range, verdict, MAIN, EXTRA
from jobs import JOBS
MODELS = ("qwen3", "gemma", "qwen36"); KINDS = ("tool", "chain"); PRICE = 2.36 / 3600; NAME = dict(qwen3="Qwen3 8B", gemma="Gemma 4 26B", qwen36="Qwen 3.6 35B")
GUESS = dict(qwen3=8.68 / 4, gemma=4.09 / 4, qwen36=4.05 / 4)       # dollars for one block, calculated before the run
def load(rows):
    """{(model, size, question): answer}"""
    return {(k[0].split("-")[0], k[1], k[2]): r["value"] for r in rows for k in [r["key"].split("|")]}
def refused(a):
    """The server itself said no to this question. A time-out or a lost connection is something else and is asked again."""
    return bool(a) and a.get("finish") == "error" and ("HTTP Error 400" in a.get("error", "") or "HTTP Error 500" in a.get("error", ""))
def may_start(spent, left, each, limit_s, cap=17.5):
    """The next block of a model up to its hard end, and the rest of this model at the expected price, have to fit. left: its blocks not done, with the next one."""
    return spent + max(0, left - 1) * each + (limit_s + 60) * PRICE <= cap
def judge(A, Q):
    """All results as data, so that test_summary.py can check them with made-up answers."""
    R = {}
    for j in MODELS:
        ids = {k: [i for i in Q if Q[i]["kind"] == k] for k in KINDS}
        # refused by the server at all three sizes, also at the second try: out for this model. Anything else that got lost: asked again
        gone = [i for k in KINDS for i in ids[k] if all(refused(A.get((j, t, i))) for t in ("f16", "q8", "q4"))]
        M = {(t, i): mark(Q[i], A[j, t, i]) for t in ("f16", "q8", "q4", "noise") for k in KINDS for i in ids[k] if (j, t, i) in A and A[j, t, i]["finish"] != "error"}
        first = [M["f16", i][0] for i in ids["chain"] if Q[i]["block"] == 1 and ("f16", i) in M]; n1 = sum(Q[i]["block"] == 1 for i in ids["chain"])
        hard = len(first) == n1 and sum(first) < 0.20 * n1; tools_only = j == "qwen3" and hard
        r = R[j] = dict(gone=gone, marks=M, chains_first=(sum(first), len(first), n1), tools_only=tools_only, sizes={})
        kinds = ("tool",) if tools_only else KINDS; right = lambda t, i: int(M[t, i][0])
        for t in ("q8", "q4", "noise"):
            out = {}
            for name, ks in (("all", kinds), ("tool", ("tool",)), ("chain", ("chain",))):
                want = [i for k in ks for i in ids[k] if i not in gone and (t != "noise" or Q[i].get("noise"))]
                have = [i for i in want if ("f16", i) in M and (t, i) in M]; d = [(Q[i]["group"], right(t, i) - right("f16", i)) for i in have]
                out[name] = dict(n=len(have), want=len(want), before=sum(right("f16", i) for i in have), after=sum(right(t, i) for i in have), won=sum(x > 0 for _, x in d), lost=sum(x < 0 for _, x in d),
                                 range=paired(d, MAIN if name == "all" and t != "noise" else EXTRA) if len(have) > 1 else None, changes=dict(zip(have, d)))
            r["sizes"][t] = out
        noise = r["sizes"]["noise"]["all"]
        for t in ("q8", "q4"):
            x = r["sizes"][t]["all"]; whole = x["n"] == x["want"] and noise["n"] == noise["want"] and x["n"] > 0
            r["sizes"][t]["verdict"] = verdict(*x["range"], noise["range"][0]) if whole else "unfinished"
    return R
def gaps(R):
    for t in ("q8", "q4"):
        for a, b in (("qwen3", "gemma"), ("qwen3", "qwen36"), ("gemma", "qwen36")):
            X, Y = (R[m]["sizes"][t]["tool" if R["qwen3"]["tools_only"] and "qwen3" in (a, b) else "all"]["changes"] for m in (a, b)); same = sorted(set(X) & set(Y))
            if len(same) > 1 and R[a]["sizes"][t]["verdict"] != "unfinished" != R[b]["sizes"][t]["verdict"]: yield t, a, b, len(same), mean_range([(X[i][0], X[i][1] - Y[i][1]) for i in same], EXTRA)

if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("--start", type=float); P.add_argument("--billed", type=float); P.add_argument("--cap", type=float, default=17.5); P.add_argument("--hand", action="store_true"); arg = P.parse_args()
    read = lambda f: [json.loads(l) for l in open(f, encoding="utf-8")]; A = load(read(sorted(glob.glob("out/answers-*.jsonl"))[-1])); N = read(sorted(glob.glob("out/notes-*.jsonl"))[-1])
    Q = {q["id"]: q for q in read("data/main-questions.jsonl")}; R = judge(A, Q); LIVE = [j for j in MODELS if any(k[0] == j for k in A)]
    f = lambda r: f"{r[0]:+.1f} points, range {r[1]:+.1f} to {r[2]:+.1f}" if r else "-"
    for j in LIVE:
        r = R[j]; print(f"\n=== {NAME[j]} ==="); c, n, n1 = r["chains_first"]
        if j == "qwen3": print(f"Section 4: first block, not squeezed, chains right {c} of {n}:", "unfinished" if n < n1 else "UNDER 20%, NO MORE CHAINS, tool calls alone count" if r["tools_only"] else "20% or more, chains go on")
        print("Taken out, refused by the server at all three sizes:", len(r["gone"]), *[f"\n   {i}: {A[j, 'f16', i].get('error', '')[:300]}" for i in r["gone"]])
        for t in ("q8", "q4", "noise"):
            for name in ("all", "tool", "chain"):
                x = r["sizes"][t][name]; print(f"{t:<6}{name:<6}{x['n']} of {x['want']} | right not squeezed {x['before']}, {'other batch size' if t == 'noise' else 'squeezed'} {x['after']} | won {x['won']}, lost {x['lost']} | {f(x['range'])}", "| " + r["sizes"][t]["verdict"] if name == "all" and t != "noise" else "")
        for k in KINDS:
            x = r["sizes"]["q8"][k]; s = x["before"] / x["n"] if x["n"] else None; print(k, "not squeezed:", "-" if s is None else f"{s:.0%}, " + ("too hard to show a loss" if s < .2 else "too easy to be sure of a normal task" if s > .95 else "good"))
        for t in ("f16", "q8", "q4", "noise"):
            for k in KINDS:
                v = [i for i in Q if Q[i]["kind"] == k and (t, i) in r["marks"]]
                if v: a = [A[j, t, i] for i in v]; print(f"{t:<6}{k:<6}{sum(r['marks'][t, i][0] for i in v)} of {len(v)}", dict(collections.Counter(r["marks"][t, i][1] for i in v)), "| badly formed calls, error 500:", sum(y["finish"] == "unparsed" for y in a), "| seconds each", round(sum(y.get("seconds", 0) for y in a) / len(a), 2))
        for t in ("q8", "q4"):
            for what in ("source", "position"):
                g = collections.defaultdict(lambda: [0, 0, 0])
                for i in Q:
                    if Q[i]["kind"] == "tool" and (t, i) in r["marks"] and ("f16", i) in r["marks"]: y = g[Q[i][what]]; y[0] += 1; y[1] += r["marks"]["f16", i][0]; y[2] += r["marks"][t, i][0]
                print(f"{t} tool calls by {what} (asked, right not squeezed, right squeezed), described only:", dict(g))
    print("\n=== Gaps between two models, extra, 95% range. Named only if zero is outside ===")
    for t, a, b, n, x in gaps(R): print(t, NAME[a], "minus", NAME[b], f"on {n} questions:", f(x), "| clear" if x[1] > 0 or x[2] < 0 else "| not clear")
    print("\n=== Faults ==="); err = [k for k, a in A.items() if a["finish"] == "error" and k[2] not in R.get(k[0], {}).get("gone", ())]
    print("To be asked again, lost by our own fault:", len(err), *["\n   " + " ".join(k) + ": " + A[k].get("error", "")[:200] for k in err[:10]]); print("Answers with thinking in them, 0 wanted:", sum(bool(a.get("thinking")) for a in A.values())); print("Answers that reused an old cache, 0 wanted:", sum(a.get("from_cache", 0) > 0 for a in A.values()))
    for k, a in A.items():
        if k[2] in Q and a["finish"] != "error" and mark(Q[k[2]], a)[1].startswith("checker error"): print("Checker error, look by hand:", k)
    c16 = [i for i in Q if Q[i]["kind"] == "code16"]
    for j in LIVE:
        for t in ("f16", "q8", "q4"):
            v = [mark(Q[i], A[j, t, i])[0] for i in c16 if (j, t, i) in A]
            if v: print("16 codes, described only, no verdict:", NAME[j], t, sum(v), "of", len(v))
    print("\n=== Memory, MiB ===\nmodel, places, size: model + cache + fixed state + working space + rotation table on the card | all the card says")
    for n in N:
        if "|size|" in n["key"] and not n["key"].startswith("smoke"): x = n["value"]; b = lambda kind: sum(float(z) for w, t, z in x["buffers"] if t == kind and "Host" not in w); print(n["key"].split("|")[0], x["places"], n["key"].split("|")[-1], " + ".join(f"{b(k):.0f}" for k in ("model", "KV", "RS", "compute", "rotation")), "|", x["card_used"])
    if arg.start is not None and arg.billed is not None:
        print("\n=== Money ==="); done = {n["key"].split("|")[0] for n in N if n["key"].endswith("|end") and str(n["value"]).startswith("finished")}; spent = arg.billed - arg.start; print(f"Main run so far {spent:.2f} of at most {arg.cap:.2f}")
        for j in MODELS:
            only = R[j]["tools_only"]; blocks = [f"{j}-{b}" + ("-tools" if only and b > 1 else "") for b in (1, 2, 3, 4)]; left = [b for b in blocks if b not in done]; each = 0.70 if only else GUESS[j]
            if left: print(f"{NAME[j]}: {len(left)} blocks left, about {each * len(left):.2f}. Next: {left[0]}, at most {(JOBS[left[0]]['limit_s'] + 60) * PRICE:.2f} |", "MAY START" if may_start(spent, len(left), each, JOBS[left[0]]["limit_s"], arg.cap) else "STOP, ask the coordinating session"); break
    if arg.hand:
        for j in LIVE:
            rnd = random.Random("by hand " + j); m = R[j]["marks"]; D = [(i, t) for t in ("q8", "q4") for i in Q if ("f16", i) in m and (t, i) in m and m["f16", i][0] != m[t, i][0]]; rnd.shuffle(D); key = []
            with open(f"out/hand-{j}.md", "w", encoding="utf-8", newline="\n") as g:
                for n, (i, t) in enumerate(D[:30], 1):
                    two = ["f16", t]; rnd.shuffle(two); key.append([n, i, *two, *(m[x, i][0] for x in two)]); q = Q[i]
                    ask = q["messages"][0]["content"] if q["kind"] == "tool" else q["prompt"].rsplit("\n", 1)[-1]; show = lambda x: json.dumps([c["function"] for c in A[j, x, i]["tool_calls"]], ensure_ascii=False) + " " + A[j, x, i]["text"] if q["kind"] == "tool" else A[j, x, i]["text"]
                    g.write(f"## {n}\n\nQuestion: {ask}\n\nRight: {json.dumps(q['gold'])}\n\n**A:** {show(two[0])}\n\n**B:** {show(two[1])}\n\n")
            json.dump(key, open(f"out/hand-{j}-key.json", "w"), indent=0); print("by hand:", j, len(key), "of", len(D), "answers whose mark differs, sizes only in the key file")
