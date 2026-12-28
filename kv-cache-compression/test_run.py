"""Tests kvrun.run_job with a pretend server, no model and no network: every answer kept at once, a broken-off run goes on,
time limit, one bad reply, a dead server, wrong cache size, wrong card, wrong checksum, the rule for the extra control."""
import urllib.error, copy, json, os, sys, tempfile, time, hashlib, http.server, threading, io
import kvrun
Q = [json.loads(l) for l in open("data/trial-questions.jsonl", encoding="utf-8")]
W = {"unparsed": set(), "calls": 0, "die_at": None, "bad": set(), "cache_lie": False, "gsm_right_q4": False, "delay": 0, "starts": []}
class Fake:
    """Takes the place of the real server: same methods, same kind of answers."""
    def __init__(s, binary, model, cache, extra=(), env=None):
        s.cmd = [binary, "-ctk", cache]; s.load_s = 0; s.cache = [("1", "1", "1", cache, cache)]; s.c = cache; s.env = env; s.p = type("P", (), {"poll": lambda _: s.dead})(); s.dead = None
        W["starts"].append((cache, bool(env)))
    def text(s): return "log"
    def stop(s): pass
    def post(s, path, b): return {"prompt": "<user>Hello"}
    def ask(s, q, max_tokens=512):
        W["calls"] += 1; time.sleep(W["delay"])
        if W["die_at"] == W["calls"]: s.dead = 1; raise ConnectionResetError("gone")
        if q["id"] in W["bad"]: raise ValueError("odd reply")
        if q["id"] in W["unparsed"]: raise urllib.error.HTTPError("x", 500, "err", {}, io.BytesIO(b'{"error":{"message":"The model produced output that does not match the expected peg-native format"}}'))
        right = not (q["kind"] == "gsm" and s.c == "q4_0" and not W["gsm_right_q4"])
        return dict(text=f"#### {q['gold'] if right else 'x'}" if q["kind"] == "gsm" else "hm", tool_calls=[], finish="stop", read=1, wrote=1, seconds=0)
kvrun.Server = Fake; kvrun.sh = lambda c: W.get("card", "NVIDIA L40S, 46068 MiB, 1") if "nvidia-smi" in c else "v"
real_download = kvrun.download; kvrun.download = lambda m, p: {}
from jobs import job
def run(name, store, **k):
    att = k.pop("attempt", 1); j = job(name, att); W.update(k); return kvrun.run_job(j, Q, store, "bin", k.get("limit", j["limit_s"]), "L40S")
answers = lambda d: {k: v for k, v in d.items() if isinstance(v, dict) and "finish" in v}
def reset(): W.update(unparsed=set(), calls=0, die_at=None, bad=set(), gsm_right_q4=False, delay=0, starts=[], card="NVIDIA L40S, 46068 MiB, 1")
import builtins; _print = print
def check(name, ok): _print("ok  " if ok else "FAIL", name); check.bad += not ok
check.bad = 0; kvrun.print = lambda *a, **k: None

reset(); d = {}; r = run("control", d); check("control: 3 x 100 and 20 again, no extra run when it collapses", r == "finished" and len(answers(d)) == 320 and not any(e for _, e in W["starts"]))
reset(); d = {}; r = run("control", d, gsm_right_q4=True); check("control: extra run with the rotation off when it does not collapse", len(answers(d)) == 420 and W["starts"][-1] == ("q4_0", True))
reset(); d = {}; r = run("gemma", d); check("gemma: 60 unsqueezed, 20 and 20 squeezed", len(answers(d)) == 100)
sq = {k.split("|")[2] for k in answers(d) if "|q4|" in k}; check("the 20 squeezed ones are 5 of each kind, and all were asked unsqueezed", len(sq) == 20 and sq <= {k.split("|")[2] for k in answers(d) if "|f16|" in k})
reset(); d = {}; r = run("qwen3", d); check("qwen3: 12 and 12, a counting question of each length", len(answers(d)) == 24 and {q["length"] for q in Q if f"qwen3|q4|{q['id']}" in d and q["kind"] == "oolong"} == {8192, 16384, 32768})
reset(); d = {}
try: run("gemma", d, die_at=31)
except RuntimeError: pass
n = len(answers(d)); W.update(die_at=None, calls=0); r = run("gemma", d); check("broken off at answer 31: 30 were safe, the next start asks only the other 70", n == 30 and W["calls"] == 70 and len(answers(d)) == 100)
W["calls"] = 0; r = run("gemma", d); check("started once more when all is there: asks nothing", W["calls"] == 0 and r == "finished")
reset(); d = {}; bad = Q[3]["id"]; r = run("gemma", d, bad={bad}); a = d[f"gemma|f16|{bad}"]; check("one bad reply: tried twice, kept as an error, the rest goes on", a["finish"] == "error" and len(answers(d)) == 100)
W.update(bad=set(), calls=0); run("gemma", d); check("the next start asks only the failed ones again", W["calls"] == sum(bad == k.split("|")[2] for k in answers(d)) and not any(v["finish"] == "error" for v in answers(d).values()))
reset(); d = {}; bad = next(q["id"] for q in Q if q["kind"] == "tool"); run("gemma", d, unparsed={bad}); a = d[f"gemma|f16|{bad}"]; W["calls"] = 0; run("gemma", d)
check("a badly formed call: error 500 once, kept as the model's mistake, not asked again", a["finish"] == "unparsed" and W["calls"] == 0 and len(answers(d)) == 100)
from mark import mark; check("and marked as wrong form", mark(next(q for q in Q if q["id"] == bad), a) == (False, "wrong form"))
reset(); d = {}; out = []; kvrun.quit_now = lambda: out.append(1); kvrun.GRACE = -1799; run("gemma", d, delay=0.05); check("the hard end comes also while a job is busy", out == [1] and any("hard end" in str(v) for v in d.values())); kvrun.GRACE = 60
kvrun.DEAD = 1.0; reset(); d = {"gemma|alive": {"id": "other", "t": time.time()}}; r = run("gemma", d); check("a sign of life that no longer moves (Modal took the machine away): goes on", r == "finished" and W["calls"] == 100)
reset(); d = {"gemma|alive": {"id": "other", "t": time.time()}}; stop = threading.Event()
def other():
    while not stop.wait(0.2): d["gemma|alive"] = {"id": "other", "t": time.time()}
o = threading.Thread(target=other); o.start(); r = run("gemma", d); stop.set(); o.join(); check("the same job is running on another machine: asks nothing", "another machine" in r and W["calls"] == 0)
kvrun.DEAD = 45; reset(); d = {}; run("qwen3", d); W["calls"] = 0; keep = kvrun.COMMON; kvrun.COMMON = keep + ["-x"]; r = run("qwen3", d); check("saved answers were made with other settings: asks nothing", "other questions or settings" in r and W["calls"] == 0); kvrun.COMMON = keep
Q[3]["prompt"] = Q[3].get("prompt", "") + "x"; r = run("qwen3", d); check("a question was changed: asks nothing", "other questions" in r and W["calls"] == 0); Q[3]["prompt"] = Q[3]["prompt"][:-1]; check("and with the old ones again: goes on", run("qwen3", d) == "finished")
reset(); d = {}; d["gemma|first start|1"] = time.time() - 1800; r = run("gemma", d); check("time already used before a restart by Modal: stops without a question", r == "time limit" and W["calls"] == 0)
r = run("gemma", d, attempt=2); check("a new attempt by us sets the clock back", r == "finished")
reset(); d = {}; o = kvrun.time.time; base = o(); step = [0]
class Clock:
    sleep = staticmethod(time.sleep); strftime = staticmethod(time.strftime)
    @staticmethod
    def time(): step[0] += 30; return base + step[0]
kvrun.time = Clock; r = run("gemma", d); kvrun.time = time; check(f"fast clock: stops at the limit with {len(answers(d))} answers kept", r == "time limit" and 0 < len(answers(d)) < 100)
reset(); d = {}; r = run("gemma", d, card="NVIDIA A10, 23028 MiB, 1"); check("wrong card: nothing is asked", r == "wrong card" and W["calls"] == 0)

# download and checksum against a small web server on this PC
blob = os.urandom(5_000_003)
class H(http.server.BaseHTTPRequestHandler):
    drop = [1]
    def do_GET(s):
        a, b = map(int, s.headers["Range"][6:].split("-")); s.send_response(206); s.send_header("Content-Length", str(b - a + 1)); s.end_headers()
        if H.drop and a > 0: H.drop.pop(); s.wfile.write(blob[a:a + 1000]); s.close_connection = True; return
        s.wfile.write(blob[a:b + 1])
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
kvrun.HF = f"http://127.0.0.1:{srv.server_port}/{{}}/{{}}/{{}}"; p = os.path.join(tempfile.mkdtemp(), "m")
m = dict(repo="a", revision="b", file="c", bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest()); real_download(m, p); check("download in 8 pieces, one cut off on the way: file is right", open(p, "rb").read() == blob)
try: real_download({**m, "sha256": "0" * 64}, p); check("wrong checksum stops", False)
except RuntimeError as e: check("wrong checksum stops", "checksum" in str(e))
_print(check.bad, "failed"); sys.exit(bool(check.bad))
