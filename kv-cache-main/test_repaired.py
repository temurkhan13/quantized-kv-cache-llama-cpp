# Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.
"""repaired.py with made-up answers, in a folder of its own. Run in the cloud: python test_repaired.py"""
import copy, glob, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(); bad = ran = 0
shutil.copytree(HERE, f"{T}/kv", ignore=shutil.ignore_patterns("out", "sources", "__pycache__")); os.chdir(f"{T}/kv"); os.makedirs("out")
Q = [q for q in map(json.loads, open("data/main-questions.jsonl", encoding="utf-8")) if q["kind"] in ("tool", "chain")]; C = [q for q in Q if q["kind"] == "chain"]
def check(what, ok, more=""):
    global bad, ran; ran += 1; bad += not ok; print("ok  " if ok else "FAIL", what, "" if ok else more[-600:])
def put(A): open("out/answers-1.jsonl", "w", encoding="utf-8").write("".join(json.dumps({"key": "|".join(k), "value": v}) + "\n" for k, v in A.items())); open("out/notes-1.jsonl", "w").write(json.dumps({"key": "gemma-1|note|1.00|end", "value": "finished"}) + "\n")
def run(*a): r = subprocess.run([sys.executable, "-X", "utf8", "repaired.py", *(a or ("--start", "2.41", "--billed", "9.03"))], capture_output=True, text=True, encoding="utf-8"); return r.returncode, r.stdout + r.stderr
def marks(who, d): json.dump(d, open(f"out/doubt-gemma-{who}.json", "w"))
shown = lambda s: "won " in s or "squeezed " in s
A = {}
for n, q in enumerate(Q):
    for t in ("f16", "q8", "q4") + (("noise",) if q.get("noise") else ()): A[f"gemma-{q['block']}", t, q["id"]] = dict(text=", ".join(q["gold"]) if q["kind"] == "chain" else "I can't.", finish="stop", tool_calls=[], seconds=1)
def say(t, q, text): A[f"gemma-{q['block']}", t, q["id"]]["text"] = text
g = C[0]["gold"]; say("q8", C[0], f"Answer: {' → '.join(g)}")                                             # right by hand, wrong by the program
g = C[1]["gold"]; say("q8", C[1], f"{' = '.join(g)} = 1\n\nSo the answer is {g[0]} and {g[1]}.")            # wrong by hand and program, right by the rule as fixed
g = C[2]["gold"]; say("q4", C[2], f"The names are:\n- {g[0]}\n- {g[4]}, which points to {', then '.join(g[1:4])}")   # wrong by hand, right by both programs
noisy = next(q for q in Q if q.get("noise")); B = copy.deepcopy(A); del B[f"gemma-{noisy['block']}", "noise", noisy["id"]]; put(B)
for a in ((), ("--lists", "gemma")): c, s = run(*a); check(f"noise answer missing, {a or 'results'}: stops", c and "not finished" in s and not shown(s) and not glob.glob("out/doubt*"), s)
B = copy.deepcopy(A); B[f"gemma-{C[5]['block']}", "q4", C[5]["id"]].update(finish="error", error="timed out", text=""); put(B)
for a in ((), ("--lists", "gemma")): c, s = run(*a); check(f"an answer lost by our own fault, {a or 'results'}: stops", c and "not finished" in s and not shown(s) and not glob.glob("out/doubt*"), s)
put(A); c, s = run(); check("lists not written: stops", c and "not written" in s and not shown(s), s)
c, s = run("--lists", "gemma"); key = json.load(open("out/doubt-gemma-key.json")); check("three answers are picked, and why", c == 0 and sorted(k[3] for k in key) == ["differ", "differ", "unclean"], s + str(key))
md = open("out/doubt-gemma.md", encoding="utf-8").read(); check("the list doesn't show size, group or question number", not any(w in md for w in ("q8", "q4", "f16", "noise", "differ", "unclean", "chain-")))
c, s = run("--lists", "gemma"); check("the lists are not written twice", c and "there already" in s, s)
c, s = run(); check("nobody has read: stops", c and "read by both" in s and not shown(s), s)
no = {k[2]: str(k[0]) for k in key}; right = {no[C[0]["id"]]: True, no[C[1]["id"]]: False, no[C[2]["id"]]: False}
marks("reader-A", right); c, s = run(); check("one has read: stops", c and "read by both" in s and not shown(s), s)
marks("reader-B", dict(list(right.items())[:2])); c, s = run(); check("a number is missing: stops", c and "read by both" in s and not shown(s), s)
marks("reader-B", {**right, no[C[2]["id"]]: True}); c, s = run(); check("the readers differ and the coordinating session hasn't decided: stops", c and "the coordinating session decides" in s and not shown(s), s)
marks("decided", {no[C[2]["id"]]: False}); c, s = run(); check("the coordinating session's word counts, and the difference is reported", c == 0 and "differed on 1." in s, s)
marks("reader-B", right); c, s = run(); L = s.splitlines(); line = lambda t, w: next((x for x in L if x.startswith(f"{t:<6}all   {w:<9}")), "")
got = {(t, w): line(t, w).split("then ")[-1].split(" of")[0] for t in ("q8", "q4") for w in ("hand", "program", "as fixed")}; n = len(C)
check("the three ways of marking count what they should", c == 0 and got == {("q8", "hand"): str(n - 1), ("q8", "program"): str(n - 2), ("q8", "as fixed"): str(n), ("q4", "hand"): str(n - 1), ("q4", "program"): str(n), ("q4", "as fixed"): str(n)}, str(got) + s)
check("what changed is counted in both directions", "differed on 0. Against the rule as fixed: 2 from right to wrong, 0 from wrong to right. Against the repaired program: 1 and 1" in s, s[:600])
check("the whole summary uses the hand's marks", any(x.startswith("q8    all") and f"right not squeezed {n}, squeezed {n - 1}" in x for x in L), s)
B = copy.deepcopy(A)
for t in ("f16", "q8", "q4"): B[f"gemma-{Q[0]['block']}", t, Q[0]["id"]].update(finish="error", error="HTTP Error 400: too long", text="")
if not Q[0].get("noise"): put(B); c, s = run(); check("refused by the server at all three sizes: goes on without it", c == 0 and "Taken out, refused by the server at all three sizes: 1" in s, s)
print("checks expected 17 and run", ran); bad += ran != 17
print("test_repaired:", bad, "failed"); sys.exit(bad > 0)
