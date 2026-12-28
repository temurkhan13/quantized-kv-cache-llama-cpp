# Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.
"""The results with the repaired marking of chains, and the marks by the rule as fixed beside them. Only when no model is half done.
py -3 repaired.py --lists gemma                            writes out/pairs-gemma.md (up to 30 answers whose mark differs between two sizes) and out/doubt-gemma.md (every chain
                                                           answer that mark2.doubtful picks, all sizes, not squeezed and noise too). Size, mark and reason only in the key files
py -3 repaired.py --start 2.41 --billed 9.03              the whole summary, then the three ways of marking side by side
The hand has the last word on the answers in doubt-<model>.md. Two sessions read apart and save {"1": true, ...} in out/doubt-<model>-reader-<A or B>.json.
Where they differ, the coordinating session's word stands in out/doubt-<model>-decided.json. Without all that no result is shown."""
import glob, json, os, random, runpy, sys
import mark as M, mark2, summary as S
read = lambda f: [json.loads(l) for l in open(f, encoding="utf-8")]; frozen = M.mark; WAYS = ("hand", "program", "as fixed")
def load(): return S.load(read(sorted(glob.glob("out/answers-*.jsonl"))[-1])), {q["id"]: q for q in read("data/main-questions.jsonl")}
def use(way, H=()):
    """hand: repaired rule, and the hand's word where it was read (the main result). program: the repaired rule alone. as fixed: the rule of RULES.md."""
    mark2.use(way != "as fixed")
    def mark(q, a):
        right, state = frozen(q, a); k = (q["id"], a.get("text") or ""); return (H[k], state) if way == "hand" and k in H else (right, state)
    M.mark = S.mark = mark
def judge(way, A, Q, H=()): use(way, H); return S.judge(A, Q)
READERS = ("A", "B")
def by_hand(models, A, Q):
    """{(question, text): right}. The same text at two sizes has to have the same word."""
    H = {}; get = lambda f: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    for j in models:
        if not os.path.exists(f"out/doubt-{j}.md"): sys.exit(f"{j}: the lists are not written yet, so no result is shown")
        key = get(f"out/doubt-{j}-key.json"); one, two = (get(f"out/doubt-{j}-reader-{r}.json") for r in READERS); o1 = get(f"out/doubt-{j}-decided.json")
        if any(set(x) != {str(k[0]) for k in key} for x in (one, two)): sys.exit(f"{j}: not every answer in doubt has been read by both, so no result is shown")
        split = [n for n in one if one[n] != two[n]]
        if any(n not in o1 for n in split): sys.exit(f"{j}: the two readers differ on {', '.join(split)}, the coordinating session decides first")
        seen = [0, 0, 0, 0]
        for n, t, i, _, program in key:
            n = str(n); v = o1[n] if n in split else one[n]; k = (i, A[j, t, i]["text"])
            if not isinstance(v, bool) or H.get(k, v) != v: sys.exit(f"{j}: {n} is not right or wrong, or the same text was marked in two ways")
            H[k] = v; mark2.use(False); before = frozen(Q[i], A[j, t, i])[0]; seen[0] += before and not v; seen[1] += v and not before; seen[2] += program and not v; seen[3] += v and not program
        print(f"{S.NAME[j]}: {len(key)} answers read by both, the readers differed on {len(split)}. Against the rule as fixed: {seen[0]} from right to wrong, {seen[1]} from wrong to right. Against the repaired program: {seen[2]} and {seen[3]}")
    return H
def table(R, models):
    for j in models:
        print(f"\n=== {S.NAME[j]}, the ways of marking side by side. 'hand' is the main result ===")
        for t in ("q8", "q4", "noise"):
            for k in ("all", "chain"):
                for way in WAYS:
                    x = R[way][j]["sizes"][t][k]; r = x["range"]; print(f"{t:<6}{k:<6}{way:<9} not squeezed {x['before']}, then {x['after']} of {x['n']} | won {x['won']}, lost {x['lost']} |", f"{r[0]:+.1f} points, range {r[1]:+.1f} to {r[2]:+.1f}" if r else "-", "| " + R[way][j]["sizes"][t]["verdict"] if k == "all" and t != "noise" else "")
def lists(j, A, Q):
    if any(os.path.exists(f"out/{w}-{j}.md") for w in ("pairs", "doubt")): sys.exit("The lists are there already")
    m = judge("program", A, Q)[j]["marks"]; rnd = random.Random("by hand 2 " + j)
    show = lambda i, x: (json.dumps([c["function"] for c in A[j, x, i]["tool_calls"]], ensure_ascii=False) + " " if Q[i]["kind"] == "tool" else "") + (A[j, x, i]["text"] or "")
    ask = lambda i: Q[i]["messages"][0]["content"] if Q[i]["kind"] == "tool" else Q[i]["prompt"].rsplit("\n", 1)[-1]
    D = [(i, t) for t in ("q8", "q4") for i in Q if ("f16", i) in m and (t, i) in m and m["f16", i][0] != m[t, i][0]]; rnd.shuffle(D); key = []
    with open(f"out/pairs-{j}.md", "w", encoding="utf-8", newline="\n") as g:
        for n, (i, t) in enumerate(D[:30], 1):
            two = ["f16", t]; rnd.shuffle(two); key.append([n, i, *two, *(m[x, i][0] for x in two)]); g.write(f"## {n}\n\nQuestion: {ask(i)}\n\nRight: {json.dumps(Q[i]['gold'])}\n\n**A:** {show(i, two[0])}\n\n**B:** {show(i, two[1])}\n\n")
    json.dump(key, open(f"out/pairs-{j}-key.json", "w"), indent=0)
    X = sorted((t, i, w) for t, i in m for w in [mark2.doubtful(Q[i], A[j, t, i])] if w); rnd.shuffle(X)
    json.dump([[n, t, i, w, m[t, i][0]] for n, (t, i, w) in enumerate(X, 1)], open(f"out/doubt-{j}-key.json", "w"), indent=0)
    with open(f"out/doubt-{j}.md", "w", encoding="utf-8", newline="\n") as g:
        for n, (t, i, _) in enumerate(X, 1): g.write(f"## {n}\n\n{ask(i)}\n\nRight: {json.dumps(Q[i]['gold'])}\n\n{show(i, t)}\n\n")
    print(j, len(key), "of", len(D), "pairs to read,", len(X), "answers in doubt to read")
if __name__ == "__main__":
    A, Q = load(); begun = [j for j in S.MODELS if any(k[0] == j for k in A)]
    if "--lists" in sys.argv: j = sys.argv[sys.argv.index("--lists") + 1]; begun = [j]
    first = judge("program", A, Q)                                      # every question at every size and in the noise test, nothing lost by our own fault. Only what the server refused at all three sizes may be missing
    for j in begun:
        x = first[j]["sizes"]; gap = [t for t in x if x[t]["all"]["n"] != x[t]["all"]["want"] or x[t]["all"]["n"] == 0]
        if gap: sys.exit(f"{S.NAME[j]} is not finished ({', '.join(gap)}): nothing is shown")
    if "--lists" in sys.argv: lists(j, A, Q); sys.exit()
    H = by_hand(begun, A, Q); R = {w: judge(w, A, Q, H) for w in WAYS}; use("hand", H)
    print("REPAIRED MARKING, the main result"); sys.argv[0] = "summary.py"; runpy.run_path("summary.py", run_name="__main__"); table(R, begun)
