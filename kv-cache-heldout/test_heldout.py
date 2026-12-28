"""Tests our part with a pretend server and with Held Out Lab's own saved answers. No model."""
import json, sys
import kvrun, summary
from jobs import job
Q = [json.loads(l) for l in open("data/heldout-questions.jsonl", encoding="utf-8")]; bad = 0
_print = print; kvrun.print = lambda *a, **k: None
def check(name, ok):
    global bad; _print("ok  " if ok else "FAIL", name); bad += not ok
T = {n: {r["qid"]: r for r in map(json.loads, open(f"heldoutlab/their-results/{n}.jsonl", encoding="utf-8"))} for n in "AB"}; theirs = json.load(open("heldoutlab/their-results/report.json"))
def as_ours(r): t = r["turn"]; return dict(text=t["content"], finish="length" if r["truncated"] else "stop", prompt_tokens=t["usage"]["prompt_tokens"], read=t["timings"]["prompt_n"], read_ms=t["timings"]["prompt_ms"], wrote=t["timings"]["predicted_n"], write_ms=t["timings"]["predicted_ms"], seconds=t["wall_s"])
A = {(tag, q): as_ours(r) for tag, n in (("f16", "A"), ("q8", "B"), ("q4", "B")) for q, r in T[n].items()}; J = summary.judge(A, Q); c, keep, v = J["B"]
check("their saved answers through our summary: the same marks, all 192", all(J["R"][n][q]["correct"] == T[n][q]["correct"] for n in "AB" for q in T[n]))
check("the same loss, the same range, the same verdict as in their report", c == theirs["A_minus_B"] and v == theirs["verdict"]["q8_0_is_free"] == "NOT RESOLVED" and keep == theirs["verdict"]["contexts_used"])
A.pop(("q4", next(iter(T["B"])))); check("one answer missing at 4 bit: no verdict there, 8 bit stays", summary.judge(A, Q)["E"] is None and summary.judge(A, Q)["B"] is not None)
low = {k: ({**a, "text": "ANSWER: nothing"} if "-48k-" in k[1] or (k[0] == "q4" and "-16k-" in k[1]) else a) for k, a in {**A, ("q4", next(iter(T["B"]))): as_ours(next(iter(T["B"].values())))}.items()}; J = summary.judge(low, Q)
check("under 25% at 48k: that length is left out. A large loss at 16k: NOT FREE", J["E"][1] == ["4k", "16k"] and J["E"][2] == "NOT FREE")
x = next(q for q in T["B"] if T["B"][q]["correct"]); bad_reply = {**low, ("q8", x): dict(text="", finish="unparsed", error="does not match the expected format", seconds=3, tool_calls=[])}; J = summary.judge(bad_reply, Q)
check("a reply that llama.cpp could not read: wrong, counted apart, the rest goes on", J["B"] is not None and J["R"]["B"][x]["correct"] is False and summary.H.describe(J["R"]["B"])["server_errors"] == 1 and sum(r["correct"] for r in J["R"]["B"].values()) == sum(r["correct"] for r in summary.judge(low, Q)["R"]["B"].values()) - (1 if summary.judge(low, Q)["R"]["B"][x]["correct"] else 0))
asked = []; starts = []; read = []
class Fake:
    def __init__(s, binary, model, cache, extra=(), env=None, places=65536, ub=512): s.cmd = [binary]; s.load_s = 0; s.cache = []; s.p = None; starts.append((cache, places))
    def text(s): return ""
    def stop(s): pass
    def settings(s): read.append(1); return {"min_p": 0.05}
    def post(s, path, b): return {"prompt": ""}
    def ask(s, q, max_tokens=None): asked.append(q); return dict(text="x", finish="stop", read=1, wrote=1, seconds=0)
kvrun.Server = Fake; kvrun.sh = lambda c: "NVIDIA L40S" if "nvidia-smi" in c else "v"; kvrun.download = lambda m, p: {}
d = {}; r = kvrun.run_job(job("heldout"), Q, d, "bin", 3600, "L40S")
check("order: not squeezed, 4 bit, 8 bit, noise. 320 questions", r == "finished" and starts == [("f16", 65536), ("q4_0", 65536), ("q8_0", 65536), ("f16", 65536)] and len(asked) == 320 and [q["id"] for q in asked[:96]] == [q["id"] for q in asked[96:192]] == list(T["A"]))
check("the settings of the server are saved at every start", read.count(1) == 4 and {k.split("settings ")[1] for k in d if "|settings " in k} == {"f16", "q4", "q8"})      # the pretend server starts twice within a hundredth of a second, so two notes may share a name
b = asked[0]["body"]; check("what is sent: their settings, thinking off, the same seed at every size", {k: b[k] for k in ("temperature", "top_p", "top_k", "min_p", "max_tokens", "cache_prompt", "chat_template_kwargs")} == dict(temperature=1.0, top_p=0.95, top_k=64, min_p=0.05, max_tokens=8192, cache_prompt=True, chat_template_kwargs={"enable_thinking": False}) and asked[0]["body"] == asked[96]["body"] == asked[192]["body"])
check("the noise step has the same texts and other seeds", all(q["body"]["messages"] == p["body"]["messages"] and q["body"]["seed"] != p["body"]["seed"] for q in asked[288:] for p in asked[:96] if p["qid"] == q["qid"]) and len(asked[288:]) == 32)
check("questions on one document follow each other, so the text is read once", sum(a["doc_id"] != b["doc_id"] for a, b in zip(asked[:95], asked[1:96])) == 11)
check("the job ends before Modal's own limit, and costs at most 2.50", job("heldout")["limit_s"] + kvrun.GRACE < 3720 and 3720 * 2.36 / 3600 <= 2.5)
_print(bad, "failed"); sys.exit(bool(bad))
