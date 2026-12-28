"""Made-up answers for the repaired rule. First the 'chain' cases of the frozen test_marking.py, then the fault itself. Run in the cloud: python test_mark2.py data/main-questions.jsonl"""
import contextlib, io, sys
import mark2; mark2.use(True)
import mark as M
b = io.StringIO()
F = {"__name__": "test_marking"}
with contextlib.redirect_stdout(b), contextlib.suppress(SystemExit): exec(compile(open("test_marking.py", encoding="utf-8").read(), "test_marking.py", "exec"), F)          # it ends with sys.exit, which must not end this test
print("frozen test_marking.py with the repaired rule:", F["n"], "answers,", F["bad"], "marked wrong"); print(b.getvalue()[:1500]); bad = F["bad"]; n = limit = 0
for q in [q for q in F["Q"] if q["kind"] == "chain"]:
    a, b_, c, d, e = g = q["gold"]; o = [x for x in q["names"] if x not in g]; v = "12345"; way = f"`{e} = {d}`, `{d} = {c} = {b_} = {a} = {v}`"; L = lambda xs, s="": "\n".join(f"- `VAR {x}`{s}" for x in xs)
    H = "### Final Answer:\nThe variables that are assigned the value are:\n\n"
    for right, name, t in (
        (0, "way, then two", f"- {way}, so {e} = {v}\n\n{H}{L([a, e])}"),
        (0, "way, then two in a sentence", f"- {way}\n\n**Answer: `{a}` and `{e}`** are assigned the value."), (0, "two, the others in brackets", f"{H}- **{a}** (direct assignment)\n- **{e}** (indirect assignment through `{d}`, `{c}`, `{b_}`, and `{a}`)"),
        (0, "four, the fifth in brackets", H + L([a, b_, c]) + f"\n- `{e}` (indirectly through `{d}` and `{c}`)"), (0, "two, the others behind via", f"{H}- {a}: direct\n- {e}, via {d}, {c} and {b_}"),
        (0, "four in a sentence, all named before", f"{a} = {v}. {b_} = {a}, {c} = {b_}, {d} = {c}, {e} = {d}.\nSo it is {a}, {b_}, {c} and {d}."), (0, "one too many", H + L(g + o[:1])), (0, "way with a wrong one after", f"{', '.join(g)}\n- {o[0]}"),
        (1, "way, then all five", f"- {way}\n\n{H}{L(g)}"), (1, "all five with brackets", H + f"- **{a}** (direct assignment)\n" + "\n".join(f"- **{y}** (indirect via {x})" for x, y in zip(g, g[1:]))), (1, "all five in one line with brackets", f"Answer: {a} (direct), " + ", ".join(f"{y} (via {x})" for x, y in zip(g, g[1:]))),
        (1, "list, then a remark with one name", f"{', '.join(g)}\nNote: the chain starts at {a}."), (1, "list, then the way", f"{', '.join(g)}\n{e} gets its value from {d}, and {d} from {c}."), (1, "sentence", f"**{', '.join(g[:4])}, and {e}** are assigned the value {v}."),
        (1, "sentence with a colon", f"**Variables assigned the value {v}: `{a}`, `{b_}`, `{c}`, `{d}`, `{e}`**."), (1, "numbers in front", "\n".join(f"{k}. {x}" for k, x in enumerate(g, 1))), (1, "arrows as remarks", H + f"- {a} = {v}\n" + "\n".join(f"- {y} = {x}" for x, y in zip(g, g[1:]))),
        (1, "word via before the names", f"Assigned directly or via a chain: {', '.join(g)}"), (1, "word through before the names", f"All those assigned through the chain are {', '.join(g)}"), (1, "list, blank, words", H + L(g) + "\n\nThese variables are either directly or indirectly assigned the value."),
        (1, "another chain first, then the five, then a remark", f"VAR {o[0]} is another chain.\n{', '.join(g)}\nNote: the chain starts at {a}.")):
        n += 1; got = M.mark(q, dict(text=t, finish="stop"))[0]
        if got != bool(right): bad += 1; print("WRONG MARK", name, q["id"], "got", got)
    t = f"- VAR {e} = VAR {d} → `{d} = {c} = {b_} = {a} = {v}`\n\n{H}{L(g[:4])}\n\nThese variables receive the value {v}."          # KNOWN LIMIT, found by this test on 27 December after the rule was closed: wrong, but the program says right. So it must always be read
    n += 1; limit += M.mark(q, dict(text=t, finish="stop"))[0]; got = mark2.doubtful(q, dict(text=t, finish="stop"))
    if got != "unclean": bad += 1; print("WRONG PICK way, then four", q["id"], "got", got)
    for want, name, t in (("unclean", "the fifth is denied", f"{a}, {b_}, {c} and {d} have the value, {e} does not."), ("differ", "way, then two", f"- {way}\n\n{H}{L([a, e])}"), (None, "clean list", H + L(g)), (None, "clean line", f"Answer: {', '.join(g)}"),
        ("maybe right", "all five, then fewer in the last line", f"{H}{L(g + o[:1])}\n\nSummary:\n{L(g)}\n\n**Answer: {a}, {b_}, {c}**"), (None, "simply wrong", H + L(o[:5])),
        ("differ", "all five only as a chain with arrows", f"Answer: {a} → {b_} → {c} → {d} → {e}"), ("unclean", "explained with words the rule doesn't know", f"{H}- VAR {a}\n- VAR {e}, which points to {d}, which points to {c}, then {b_}, then {a}"),
        ("unclean", "explained with LaTeX arrows", f"{H}- {a}\n- {e} $\\rightarrow$ {d} $\\rightarrow$ {c} $\\to$ {b_} $\\implies$ {a}"), ("unclean", "not in the third of five lines", f"{H}- {a}\n- {b_}\n- {c}, but not directly\n- {d}\n- {e}"),
        ("maybe right", "the five in the answer line, then another name", f"Final answer: {', '.join(g)}\nThe variable {o[0]} is not part of it."), ("maybe right", "five lines, then another name", f"{H}{L(g)}\n\n{o[0]} is another chain."),
        ("differ", "each name with its value in one line", "Answer: " + ", ".join(f"{x} = {v}" for x in g)), ("differ", "names in LaTeX brackets", "Answer: " + ", ".join(f"\\(\\text{{{x}}}\\)" for x in g)), ("unclean", "a shorter answer, then the way in one line", f"**Answer: {a} and {e}**\n\nChain: {', '.join(g)}"), ("unclean", "a shorter answer, then the way as a list", f"{H}{L([a, e])}\n\nAssignment chain:\n{L(g)}"),
        ("maybe right", "five lines with remarks, then another name", f"{H}- {a} (direct)\n" + "\n".join(f"- {y} (via {x})" for x, y in zip(g, g[1:])) + f"\n\n{o[0]} is another chain."), (None, "the word chain before a clean list", f"Assigned directly or via a chain: {', '.join(g)}"), (None, "looping", ("- " + a + "\n") * 60),
        ("differ", "all five only as a chain with =", f"{H}{e} = {d} = {c} = {b_} = {a} = {v}")):          # the program says wrong, so the hand reads it and may say right
        n += 1; got = mark2.doubtful(q, dict(text=t, finish="stop"))
        if got != want: bad += 1; print("WRONG PICK", name, q["id"], "got", got)
    if mark2.doubtful(q, dict(text=f"Answer: {a} → {b_} → {c} → {d} → {e}", finish="length")): bad += 1; print("WRONG PICK, cut off", q["id"])
print("known limit, 'way, then four': the program says right", limit, "times, each one is picked for reading unless WRONG PICK stands above"); want_n = 130 * 42          # 130 chain questions, 21 answers to mark and 21 to pick each, counted by hand
print("cases expected", want_n, "and run", n, "| frozen test expected 10350 and run", F["n"]); bad += (n, F["n"]) != (want_n, 10350)
print("repaired rule:", n, "answers,", bad, "marked wrong in all"); sys.exit(bad > 0)
