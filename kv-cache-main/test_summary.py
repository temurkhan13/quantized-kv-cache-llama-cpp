"""Made-up results with a known loss: does summary.py find it, and does it say 'not clear' when it should? No model."""
import json, random, sys
import summary
from stats import paired, verdict, MAIN
Q = {q["id"]: q for q in map(json.loads, open("data/main-questions.jsonl", encoding="utf-8"))}; ids = [i for i in Q if Q[i]["kind"] in ("tool", "chain")]; bad = 0
def check(name, ok):
    global bad; print("ok  " if ok else "FAIL", name); bad += not ok
def right(q): return dict(text="\n".join(q["gold"]), finish="stop", tool_calls=[]) if q["kind"] == "chain" else dict(text="", finish="tool_calls", tool_calls=[{"function": {"name": n.replace(".", "_"), "arguments": json.dumps({k: v[0] for k, v in a.items() if v and v[0] != ""})}} for n, a in q["gold"][0].items()])
WRONG = dict(text="I can't say.", finish="stop", tool_calls=[]); ERR = dict(text="", finish="error", tool_calls=[], error="HTTPError: HTTP Error 400: Bad Request"); LATE = dict(ERR, error="TimeoutError: timed out")
fine = [i for i in ids if summary.mark(Q[i], right(Q[i]))[0]]; check(f"a right answer can be built and is marked right for {len(fine)} of {len(ids)} questions", len(fine) >= 0.9 * len(ids)); print("     not built by this simple test:", [i for i in ids if i not in fine][:40])
def world(wrong, noise_wrong=(), models=("gemma",), drop=(), err=()):
    """wrong: {size: questions that are wrong there}. Everything else is right, as far as this test can build it."""
    return {(j, t, i): ERR if (t, i) in err else WRONG if i in (noise_wrong if t == "noise" else wrong.get(t, ())) or i not in fine else right(Q[i]) for j in models for t in ("f16", "q8", "q4", "noise") for i in ids if (t != "noise" or Q[i].get("noise")) and (t, i) not in drop}
rnd = random.Random(5); some = rnd.sample(fine, 200)
r = summary.judge(world({"q4": some[:60], "q8": some[:3]}), Q)["gemma"]["sizes"]
check("60 answers lost at 4 bit: BREAKS. 3 lost at 8 bit: SAFE", r["q4"]["verdict"] == "BREAKS" and r["q8"]["verdict"] == "SAFE TO 5 POINTS" and r["q4"]["all"]["lost"] == 60 and r["q4"]["all"]["won"] == 0)
check("the total is tool calls and chains together, 560", r["q4"]["all"]["n"] == 560 and r["q4"]["tool"]["n"] == 430 and r["q4"]["chain"]["n"] == 130)
r = summary.judge(world({"f16": some[:30], "q4": some[30:80]}), Q)["gemma"]["sizes"]; check(f"30 won and 50 lost, a loss of 3.6: {r['q4']['verdict']}", r["q4"]["verdict"] == "NOT CLEAR")
r = summary.judge(world({}, drop={("q4", ids[0])}), Q)["gemma"]["sizes"]; check("one answer missing: unfinished, and only at that size", r["q4"]["verdict"] == "unfinished" and r["q8"]["verdict"] == "SAFE TO 5 POINTS")
x = summary.judge(world({}, err={(t, ids[0]) for t in ("f16", "q8", "q4")}), Q)["gemma"]; check("refused at all three sizes: taken out, the rest counts", x["gone"] == [ids[0]] and x["sizes"]["q8"]["verdict"] == "SAFE TO 5 POINTS" and x["sizes"]["q8"]["all"]["n"] == 559)
x = summary.judge(world({}, err={("q4", ids[0])}), Q)["gemma"]; check("refused at one size only: unfinished, not taken out", not x["gone"] and x["sizes"]["q4"]["verdict"] == "unfinished")
x = world({}); x.update({("gemma", t, ids[0]): LATE for t in ("f16", "q8", "q4")}); x = summary.judge(x, Q)["gemma"]; check("timed out at all three sizes: not taken out, unfinished", not x["gone"] and x["sizes"]["q8"]["verdict"] == "unfinished")
m = summary.may_start; check("money: Qwen 3.6 with 3 blocks left may start at 13.90 spent, not at 14.10", m(13.90, 3, 1.0125, 2200) and not m(14.10, 3, 1.0125, 2200)); check("money: the last block may start as long as its own hard end fits", m(16.01, 1, 1.0125, 2200) and not m(16.03, 1, 1.0125, 2200)); check("money: at the very start Qwen3 8B may start", m(0, 4, 2.17, 4200))
no = [i for i in fine if Q[i].get("noise")][:40]; r = summary.judge(world({"q4": some[:60]}, noise_wrong=no), Q)["gemma"]["sizes"]; check("the same loss under a larger noise is no longer BREAKS", r["q4"]["verdict"] == "NOT CLEAR")
one = [i for i in ids if Q[i]["kind"] == "chain" and Q[i]["block"] == 1]
for keep, want in ((6, True), (7, False)):
    x = summary.judge(world({t: one[keep:] for t in ("f16", "q8", "q4")}, models=("qwen3", "gemma")), Q); check(f"Qwen3 8B, {keep} of {len(one)} chains right in block 1: {'tool calls alone' if want else 'chains go on'}", x["qwen3"]["tools_only"] == want and x["qwen3"]["sizes"]["q8"]["all"]["n"] == (430 if want else 560) and not x["gemma"]["tools_only"])
x = summary.judge(world({"q4": some[:60]}, models=("qwen3",)) | world({}, models=("gemma",)), Q); g = [y for y in summary.gaps(x)]; check("the gap between two models: 10.7 points at 4 bit and clear, 0 at 8 bit", [round(y[4][0], 1) for y in g] == [0.0, -10.7] and g[1][4][2] < 0 and g[0][4][1] < 0 < g[0][4][2])
# What the rule can show, if 12% of the answers change (the plan's guess). These figures stand in RULES.md, section 3
every = [Q[i]["group"] for i in ids]; tools = [Q[i]["group"] for i in ids if Q[i]["kind"] == "tool"]
def runs(groups, loss, times=2000):
    up, down = (0.12 - loss) / 2, (0.12 + loss) / 2; return [paired([(g, 1 if u < up else -1 if u < up + down else 0) for g in groups for u in [rnd.random()]], MAIN) for _ in range(times)]
share = lambda R, test: sum(map(test, R)) / len(R); under = lambda r: r[2] < 0; breaks = lambda r: verdict(*r, 0) == "BREAKS"; safe = lambda r: verdict(*r, 0) == "SAFE TO 5 POINTS"
for name, groups, more, want in (("560 questions", every, 0.062, (.79, .50, .80, .78)), ("430 tool calls alone", tools, 0.064, (.65, .50, .80, .64))):
    five, none = runs(groups, 0.05), runs(groups, 0.0); got = (share(five, under), share(five, breaks), share(runs(groups, more), breaks), share(none, safe))
    print(f"     {name}: true loss of 5 points, range under zero {got[0]:.0%}, verdict BREAKS {got[1]:.0%} | true loss of {100 * more:.1f} points, BREAKS {got[2]:.0%} | no loss, SAFE {got[3]:.0%}, BREAKS {share(none, breaks):.1%}")
    check(f"{name}: these shares are the ones in RULES.md, give or take 5 points, and BREAKS without a loss stays under 0.5%", all(abs(g - w) <= 0.05 for g, w in zip(got, want)) and share(none, breaks) < 0.005)
print(bad, "failed"); sys.exit(bool(bad))
