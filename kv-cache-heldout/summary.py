"""Marks our answers with Held Out Lab's own marking, ranges and rule. Reads the newest out/answers-*.jsonl.
Usage: py -3 summary.py [--billed 1.70]. Ranges come from their analyze.py: 10,000 draws of whole documents."""
import argparse, glob, json, sys
sys.path.insert(0, "heldoutlab/harness")
import analyze as H, config as cfg, grade
SIZE = dict(A="f16", B="q8", E="q4")                               # their names for the three cache sizes
def records(A, Q, tag, kind):
    """Our saved answers in their form. Lost answers are left out, so nothing gets a verdict before all are there."""
    out = {}
    for q in Q:
        a = A.get((tag, q["id"]))
        if q["kind"] != kind or not a or a["finish"] == "error": continue
        if a["finish"] == "unparsed":                              # llama.cpp could not read the reply. Wrong, as they count a server error
            out[q["qid"]] = dict(qid=q["qid"], doc_id=q["doc_id"], ctx=q["ctx"], family=q["family"], correct=False, grader={"detail": "server error"}, truncated=False, server_error=True, turn=dict(wall_s=a.get("seconds", 0))); continue
        ok, detail = grade.grade(q["question"], a["text"])
        out[q["qid"]] = dict(qid=q["qid"], doc_id=q["doc_id"], ctx=q["ctx"], family=q["family"], correct=ok, grader=detail, truncated=a["finish"] == "length", turn=dict(content=a["text"], finish_reason=a["finish"], wall_s=a["seconds"], usage=dict(prompt_tokens=a["prompt_tokens"]),
            timings=dict(prompt_n=a["read"], prompt_ms=a["read_ms"], prompt_per_second=1000 * a["read"] / max(a["read_ms"], 1), predicted_n=a["wrote"], predicted_per_second=1000 * a["wrote"] / max(a["write_ms"], 1))))
    return out
def verdict(x, y):
    """Their rule 1 with their floor: a length where the unsqueezed cache gets under 25% can't show a loss and is left out."""
    c = H.compare(x, y, list(x)); keep = H.above_floor(c)
    return (c, keep, H.rule_1(H.compare(x, y, [q for q in x if x[q]["ctx"] in keep]), None, 0.0)[0] if keep else "NOT TESTABLE")
def judge(A, Q):
    R = {n: records(A, Q, t, "main") for n, t in SIZE.items()}; whole = sum(q["kind"] == "main" for q in Q); out = {"R": R, "noise": records(A, Q, "f16", "noise")}
    for n in ("B", "E"): out[n] = verdict(R["A"], R[n]) if len(R["A"]) == whole == len(R[n]) else None
    return out
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("--billed", type=float); arg = P.parse_args(); read = lambda f: [json.loads(l) for l in open(f, encoding="utf-8")]
    A = {tuple(r["key"].split("|")[1:3]): r["value"] for r in read(sorted(glob.glob("out/answers-*.jsonl"))[-1]) if r["key"].startswith("heldout|")}; Q = read("data/heldout-questions.jsonl"); J = judge(A, Q)
    T = {n: {r["qid"]: r for r in read(f"heldoutlab/their-results/{n}.jsonl")} for n in "AB"}; NAME = dict(A="not squeezed", B="8 bit", E="4 bit")
    f = lambda p: f"{p['diff']:+.1f} points lost, 95% {p['ci'][0]:+.1f} to {p['ci'][1]:+.1f}, only right without squeezing {p['x_only']}, only right with {p['y_only']}"
    for n, r in J["R"].items():
        if not r: print(NAME[n], "not asked"); continue
        d = H.describe(r); print(f"{NAME[n]}: {sum(x['correct'] for x in r.values())} of {len(r)} right |", {c: f"{v:.0f}%" for c, v in d["by_context"].items()}, "| cut off", d["truncated"], "| no answer line", d["no_answer_line"], "| reply that llama.cpp could not read", d["server_errors"], "|", f"theirs {sum(x['correct'] for x in T[n].values())} of 96" if n in T else "theirs: not measured")
        print("   reads and writes a second:", {c: (round(s["prefill_tok_s_median"] or 0), round(s["decode_tok_s_median"] or 0)) for c, s in d["speed"].items() if s["requests"]}, "| whole texts read:", sum(s["full_prefills"] for s in d["speed"].values()), "(theirs 12)")
        if n in T: print("   same mark as theirs:", sum(r[q]["correct"] == T[n][q]["correct"] for q in r), "of", len(r))
        print("   same number of word pieces read as theirs:", sum(r[q]["turn"]["usage"]["prompt_tokens"] == T["A"][q]["turn"]["usage"]["prompt_tokens"] for q in r if not r[q].get("server_error")), "of", len(r) - d["server_errors"], "(all wanted)")
    for n in ("B", "E"):
        if not J[n]: print(NAME[n], "against not squeezed: unfinished"); continue
        c, keep, v = J[n]; print(f"\n{NAME[n]} against not squeezed, by their rule: {v} | lengths used: {keep}", "" if len(keep) == 3 else "| THE VERDICT SAYS NOTHING ABOUT THE LENGTHS LEFT OUT")
        for k, p in c.items(): print("  ", k, f(p))
    common = [q for q in J["noise"] if q in J["R"]["A"]]
    if len(common) == 32: print("\nNoise, not squeezed with another seed, 16k:", f(H.paired(J["R"]["A"], J["noise"], common)))
    print("\nLost by our own fault:", sum(a["finish"] == "error" for a in A.values()), "| thinking in an answer:", sum(bool(a.get("thinking")) for a in A.values()), "| hours", round(sum(a.get("seconds", 0) for a in A.values()) / 3600, 2))
    if arg.billed is not None: print("Money, at most 2.50:", arg.billed, "go" if arg.billed <= 2.5 else "OVER")
