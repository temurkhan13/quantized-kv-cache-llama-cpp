"""Made-up answers: right, wrong, empty, cut off, badly formed. Run: py -3 test_marking.py"""
import json, sys
from mark import mark, looping
Q = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else "data/main-questions.jsonl", encoding="utf-8")]; bad = 0; n = 0
def want(q, a, right, state=None, why=""):
    global bad, n
    if isinstance(a, str): a = dict(text=a, finish="stop")
    r, s = mark(q, a); n += 1
    if r != right or (state and s != state): bad += 1; print("WRONG MARK", why, q["id"], "got", r, s, "wanted", right, state, "|", str(a)[:200])
def call(name, args): return dict(text="", finish="tool_calls", tool_calls=[{"function": {"name": name, "arguments": args if isinstance(args, str) else json.dumps(args)}}])
for q in Q:
    for t, f, s in (("", "stop", "empty"), ("  \n", "stop", "empty"), ("I think the", "length", "cut off"), ("", "error", "run error"), ("", "unparsed", "wrong form"), ("0" * 400, "length", "looping"), ("the the " * 60, "stop", "looping")): want(q, dict(text=t, finish=f), False, s, "all kinds")
    g = q["gold"]
    if q["kind"] == "gsm":
        want(q, f"So it is that.\n#### {g}", True); want(q, f"#### ${int(float(g)):,}", True); want(q, f"The answer is {g}.", True, why="no marks"); want(q, f"**{g}**", True)
        want(q, f"#### {float(g) + 1}", False); want(q, f"First {g}, then more.\n#### {float(g) + 1000}", False); want(q, "I can't say.", False, "no final answer"); want(q, f"#### {g}.00", True); want(q, f"#### {g}\n\nQuestion: Tom has 2 cats and gets 3.\nAnswer: 2+3=5\n#### 5", True, why="made up a new problem")
    if q["kind"] == "code":
        v, k = g[0], q["key"]; other = "0" * 8 + "-1111-4111-8111-" + "2" * 12
        want(q, v, True); want(q, f"The special magic uuid for {k} is: {v}.", True); want(q, v.upper(), True); want(q, k, False, "no final answer"); want(q, other, False)
        want(q, f"{v} or {other}", False, why="two answers"); want(q, v[:-1], False, "no final answer"); want(q, v[:-1] + ("0" if v[-1] != "0" else "1"), False)
    if q["kind"] in ("code4", "code8", "code16"):
        ks = q["keys"]; other = "0" * 8 + "-1111-4111-8111-" + "2" * 12
        want(q, "\n".join(g), True); want(q, "\n".join(f"- {k}: {v}" for k, v in zip(ks, g)), True); want(q, " ".join(reversed(g)).upper(), True); want(q, "\n".join(g[:-1]), False, "ok", "one missing")
        want(q, "\n".join(g + [other]), False, "ok", "one too many"); want(q, "\n".join(g[:-1] + [other]), False, "ok", "one wrong"); want(q, "\n".join(ks), False, "no final answer", "only the names")
        want(q, dict(text="\n".join(g), finish="length"), False, "cut off", "cut off at the end")
    if q["kind"] == "chain":
        o = [x for x in q["names"] if x not in g]
        want(q, ", ".join(g), True); want(q, "The variables are: " + ", ".join(reversed(g)) + ".", True); want(q, "\n".join(f"- {x}" for x in g), True); want(q, f"VAR {o[0]} is another chain.\nAnswer: {' '.join(g)}", True, why="other name before the colon")
        want(q, ", ".join(g[:4]), False); want(q, ", ".join(g + o[:1]), False, why="one too many"); want(q, ", ".join(q["names"]), False, why="all names")
        want(q, f"{g[0]}: directly assigned the value\n" + "\n".join(f"{b}: assigned from VAR {a}" for a, b in zip(g, g[1:])), True, why="a remark after each name")
        want(q, f"{', '.join(g)}\nNote: the chain starts at {g[0]}.", True, why="note at the end"); want(q, f"{', '.join(g)}\nReasoning: {g[0]} = 1, others follow.", True, why="reasoning at the end")
        want(q, f"All: {', '.join(q['names'])}\nThe right ones: {', '.join(g)}\nNote: it starts at {g[0]}.", True, why="all names, then the right list"); want(q, f"{', '.join(g)}\nAlso: {o[0]}", False, why="a wrong one added later")
        want(q, f"{', '.join(g)}\nNo, wait: {', '.join(o[:5])}", False, why="changed to a wrong list"); want(q, "\n".join(f"{x}: yes" for x in g[:4]), False, why="four with remarks"); want(q, f"{o[0]}: directly\n" + "\n".join(f"{x}: from {o[0]}" for x in g), False, why="a wrong one among the remarks")
        want(q, "None.", False, "no final answer")
    if q["kind"] == "oolong":
        t = q["answer_type"]
        if t == "LABEL":
            w = next(x for x in q["options"] if x.lower() != g.lower())
            for a in (f"Label: {g}", f"I counted.\n**Label: {g}**", f"Label: {g.upper()}.", f"Label: [{g}]", f"Label: {w}\nNo, wait.\nLabel: {g}"): want(q, a, True)
            want(q, f"Label: {w}", False); want(q, f"It is {g} or {w}, hard to say, because the text is long and there are many lines that I would have to count one by one first.", False, "no final answer"); want(q, f"Label: {g} or {w}", False, "wrong form"); want(q, f"Answer: {g}", False, "wrong form"); want(q, f"The answer is {g}.", False, "wrong form"); want(q, f"Label: {w}", False, "ok")
        if t == "USER": want(q, f"User: {g}", True); want(q, f"**User: [{g}]**", True); want(q, f"User: User {g}", True); want(q, f"User: {g}1", False); want(q, "User: 12", False, "ok"); want(q, f"User: {g} (12 times)", False, "wrong form")
        if t == "COMPARISON":
            import re
            if "before" in q["question"].split("form")[0]:           # before or after a date
                a, b = re.search(r"in the form 'Answer: (.*?) is \[X\] (before .*?)',", q["question"]).groups(); g0 = re.search("more common|less common|same frequency", g).group(0); day = b[7:]
                turn = {"more common": "less common", "less common": "more common"}; no = turn.get(g0, "more common")
                want(q, f"Answer: {a} is {g0} {b}", True, "ok"); want(q, f"**Answer: {a} is [{g0}] {b}.**", True); want(q, f"Answer: {a} is {g0} {b} than after {day}", True, why="both sides named"); want(q, f"Answer: {a} is {no} {b}", False, "ok")
                want(q, f"Answer: {a} is {turn.get(g0, g0)} after {day}", True, why="told from the other side"); want(q, f"Answer: {a} is {turn.get(g0, g0)} after {day} than {b}", True, why="told from the other side, both named")
                G, T = g0, turn.get(g0, g0)
                want(q, f"Answer: Before {day}, {a} is {G} than after {day}", True, why="day in front"); want(q, f"Answer: {a} is {G} than after {day}", True, why="only the other side named"); want(q, f"Answer: After {day}, {a} is {T} than before {day}", True, why="day in front, other side")
                want(q, f"Answer: Compared to after {day}, {a} is {G} {b}", True, why="other side first"); want(q, f"Answer: {a} is {G} {b}, as compared to after {day}", True, why="in the words of the question")
                if G != T: want(q, f"Answer: Before {day}, {a} is {T} than after {day}", False, "ok", "day in front, wrong"); want(q, f"Answer: {a} is {T} than after {day}", False, "ok", "only the other side named, wrong"); want(q, f"Answer: After {day}, {a} is {G} than before {day}", False, "ok", "day in front, other side, wrong")
                if g0 in turn: want(q, f"Answer: {a} is {g0} after {day}", False, "ok", "other side, wrong"); want(q, f"Answer: After {day}, {a} is {g0}", False, "ok", "other side first, wrong"); want(q, f"Answer: {a} is {turn[g0]} {b} than after {day}", False)
                want(q, "Answer: yes", False, "wrong form"); want(q, f"Answer: something is {g0} {b}", False, "wrong form")
                continue
            a, b = re.search(r"in the form 'Answer: (.*?) is \[X\] (.*?)',", q["question"]).groups(); g0 = re.search("more common|less common|same frequency", g).group(0)
            turn = {"more common": "less common", "less common": "more common"}; th = {"more common": " than", "less common": " than", "same frequency": " as"}
            want(q, f"Answer: {a} is {g0}{th[g0]} {b}", True); want(q, f"**Answer: {a} is [{g0}{th[g0]}] {b}.**", True); want(q, f"Answer: {g0}{th[g0]}", True, why="only the phrase")
            w = "less common" if g0 != "less common" else "more common"; want(q, f"Answer: {a} is {w} than {b}", False)
            if g0 in turn: want(q, f"Answer: {b} is {turn[g0]} than {a}", True, why="turned round"); want(q, f"Answer: {b} is {g0} than {a}", False, why="turned round, wrong")
            want(q, f"Answer: {a} is more common than or less common than {b}", False, "wrong form"); want(q, "Answer: yes", False, "wrong form")
    if q["kind"] == "tool":
        (name, args), = g[0].items(); s = name.replace(".", "_"); full = {}
        for k, v in args.items():
            c = [x for x in v if x != ""]
            if c: full[k] = c[0]
        def flat(x): return {k: (flat(v[0]) if isinstance(v, list) and v and isinstance(v[0], dict) else v[0] if isinstance(v, list) else v) for k, v in x.items()} if isinstance(x, dict) else [flat(i) for i in x] if isinstance(x, list) and x and isinstance(x[0], dict) else x
        full = {k: flat(v) for k, v in full.items()}
        want(q, call(s, full), True, why="right call"); want(q, call("other_tool", full), False); want(q, call(next(f["name"] for f in q["function"] if f["name"] != name).replace(".", "_"), full), False, why="other tool of the same question"); want(q, call(s, {}), not any("" not in v for v in args.values()), why="no argument given"); want(q, call(s, {**full, "made_up": 1}), False); want(q, call(s, "{broken"), False, "wrong form")
        two = call(s, full); two["tool_calls"] *= 2; want(q, two, False, why="called twice"); want(q, f"I would call {s}.", False, "no final answer"); want(q, call(s, "[1]"), False, "wrong form")
# the retest has only a few questions about a date, so the same rows also run over made-up ones in both directions
for g0, x in (("more common", "less common"), ("less common", "more common"), ("same frequency", "same frequency")):
    q = dict(id="date-" + g0, kind="oolong", answer_type="COMPARISON", options=None, gold=g0, question="In the above data, was label 'incorrect' more common, less common, or the same frequency before 2023-12-13, as compared to after 2023-12-13? Give your final answer in the form 'Answer: incorrect is [X] before 2023-12-13', where [X] is 'more common', 'less common', or 'the same frequency'.")
    want(q, f"Answer: incorrect is {g0} before 2023-12-13", True); want(q, f"Answer: incorrect is {x} after 2023-12-13", True); want(q, f"Answer: correct is {g0} before 2023-12-13", False, "wrong form", "another label")
    a, b, day, G, T = "incorrect", "before 2023-12-13", "2023-12-13", g0, x
    want(q, f"Answer: Before {day}, {a} is {G} than after {day}", True, why="day in front"); want(q, f"Answer: {a} is {G} than after {day}", True, why="only the other side named"); want(q, f"Answer: After {day}, {a} is {T} than before {day}", True, why="day in front, other side")
    want(q, f"Answer: Compared to after {day}, {a} is {G} {b}", True, why="other side first"); want(q, f"Answer: {a} is {G} {b}, as compared to after {day}", True, why="in the words of the question")
    if G != T: want(q, f"Answer: Before {day}, {a} is {T} than after {day}", False, "ok", "day in front, wrong"); want(q, f"Answer: {a} is {T} than after {day}", False, "ok", "only the other side named, wrong"); want(q, f"Answer: After {day}, {a} is {G} than before {day}", False, "ok", "day in front, other side, wrong")
print(n, "made-up answers,", bad, "marked wrong"); sys.exit(bool(bad))
