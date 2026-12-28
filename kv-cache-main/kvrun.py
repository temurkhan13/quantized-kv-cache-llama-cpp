"""Runs one job on a rented machine: gets the model, starts llama-server once for each cache size, asks, and hands every answer
out the moment it exists. Plain Python, so the check without a graphics card runs exactly the same lines."""
import hashlib, json, os, re, subprocess, threading, time, urllib.request
from mark import mark

COMMON = ("-c 36864 -np 1 -b 2048 -ub 512 -fa on -ngl 99 --cache-ram 0 --fit off --jinja --reasoning off "
          "--no-cache-prompt --ctx-checkpoints 0 --load-mode none --seed 1 -lv 4 --host 127.0.0.1 --port 8080").split()
HF = "https://huggingface.co/{}/resolve/{}/{}"

def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()

def download(m, path, parts=8):
    """Straight from the public page to the machine's own disk, in 8 pieces, then the checksum of the whole file."""
    url = HF.format(m["repo"], m["revision"], m["file"]); t0 = time.time()
    if not (os.path.exists(path) and os.path.getsize(path) == m["bytes"]):
        with open(path, "wb") as f: f.truncate(m["bytes"])
        step = m["bytes"] // parts + 1; errors = []
        def get(i):
            a, end = i * step, min((i + 1) * step, m["bytes"])
            for n in range(6):
                try:
                    r = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{end - 1}", "User-Agent": "kv-study"}), timeout=60)
                    if r.status != 206: raise OSError("no part given")
                    with open(path, "r+b") as f:
                        f.seek(a)
                        while a < end:
                            b = r.read(1 << 22)
                            if not b: raise OSError("ended early")
                            f.write(b); a += len(b)
                    return
                except OSError as e: err = e; time.sleep(2 * n + 1)
            errors.append(str(err))
        T = [threading.Thread(target=get, args=(i,)) for i in range(parts)]; [t.start() for t in T]; [t.join() for t in T]
        if errors: raise RuntimeError("download failed: " + errors[0])
    t1 = time.time(); h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 24): h.update(b)
    if h.hexdigest() != m["sha256"]: raise RuntimeError(f"checksum wrong: {h.hexdigest()}")
    return {"download_s": round(t1 - t0, 1), "checksum_s": round(time.time() - t1, 1)}

def chat_form(m):
    """The chat form out of the head of the real model file. Reads only the first part of the file, not the model."""
    import struct
    url = HF.format(m["repo"], m["revision"], m["file"]); size = 64 << 20
    b = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes=0-{size - 1}", "User-Agent": "kv-study"}), timeout=120).read(size); at = 0
    def num(f):
        nonlocal at
        n = struct.calcsize("<" + f); v = struct.unpack_from("<" + f, b, at)[0]; at += n; return v
    def word():
        nonlocal at
        n = num("Q"); v = b[at:at + n]; at += n; return v
    ONE = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}
    def value(t):
        nonlocal at
        if t == 8: return word()
        if t != 9: return num(ONE[t])
        kind, n = num("I"), num("Q")
        if kind == 8 or kind == 9:
            for _ in range(n): value(kind)
        else: at += n * struct.calcsize("<" + ONE[kind])
    if b[:4] != b"GGUF": raise RuntimeError("not a model file")
    at = 8; num("Q"); n = num("Q")
    for _ in range(n):
        k = word().decode(); v = value(num("I"))
        if k == "tokenizer.chat_template": return v.decode()
    raise RuntimeError("no chat form in the head of the file")

class Server:
    def __init__(s, binary, model, cache, extra=(), env=None, places=36864, ub=512):
        s.log = f"/tmp/server-{int(time.time() * 1000)}.log"; s.cmd = [binary, "-m", model, "-ctk", cache, "-ctv", cache, "-c", str(places), *COMMON[2:], *extra]; s.cmd[s.cmd.index("-ub") + 1] = str(ub)
        s.p = subprocess.Popen(s.cmd, stdout=open(s.log, "w"), stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}); t0 = time.time()
        while True:
            if s.p.poll() is not None: raise RuntimeError("server ended at the start:\n" + s.text()[-3000:])
            try:
                if urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=2).status == 200: break
            except OSError: pass
            if time.time() - t0 > 300: s.stop(); raise RuntimeError("server not ready after 300 s:\n" + s.text()[-3000:])
            time.sleep(0.5)
        s.load_s = round(time.time() - t0, 1)
        want = {"f16": "f16", "q8_0": "q8_0", "q4_0": "q4_0"}[cache]
        s.cache = re.findall(r"size =\s*([\d.]+) MiB \(\s*(\d+) cells,\s*(\d+) layers.*?K \((\w+)\):.*?V \((\w+)\)", s.text())
        if not s.cache or any(c[3] != want or c[4] != want for c in s.cache): s.stop(); raise RuntimeError(f"cache is not {want}: {s.cache}\n" + s.text()[-3000:])
        got = re.findall(r"n_ubatch\s*=\s*(\d+)", s.text())             # the noise step changes this one number, so the start log has to show it
        if not got or set(got) != {str(ub)}: s.stop(); raise RuntimeError(f"n_ubatch is not {ub}: {got}")
    def text(s): return open(s.log, errors="replace").read()
    def stop(s):
        s.p.terminate()
        try: s.p.wait(20)
        except subprocess.TimeoutExpired: s.p.kill(); s.p.wait()
    def post(s, path, body, timeout=240):
        r = urllib.request.Request("http://127.0.0.1:8080" + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(r, timeout=timeout))
    def ask(s, q, max_tokens=512):
        b = {"messages": q.get("messages") or [{"role": "user", "content": q["prompt"]}], "temperature": 0, "seed": 1, "max_tokens": max_tokens, "cache_prompt": False}
        if q.get("tools"): b["tools"] = q["tools"]
        t0 = time.time(); r = s.post("/v1/chat/completions", b); c = r["choices"][0]; m = c["message"]; t = r["timings"]
        return dict(text=m.get("content") or "", thinking=m.get("reasoning_content") or "", tool_calls=m.get("tool_calls") or [], finish=c["finish_reason"],
                    read=t["prompt_n"], from_cache=t.get("cache_n", 0), read_ms=round(t["prompt_ms"]), wrote=t["predicted_n"], write_ms=round(t["predicted_ms"]), seconds=round(time.time() - t0, 2))

GRACE = 60
def quit_now(): os._exit(1)
_now, _sleep = time.time, time.sleep                            # the real clock, also when a test changes time.time
BEAT, DEAD = 10, 45                                             # a sign of life every 10 seconds, too old after 45

def of_block(job, questions): return [q for q in questions if q.get("block") == job["block"]] if "block" in job else questions
def fingerprint(job, questions):
    """What the saved answers belong to: the questions this job asks, its steps, the server settings, the model file."""
    kinds = {k for s in job["steps"] for k in s.get("kinds", ())}
    return hashlib.sha256(json.dumps([[q for q in questions if q["kind"] in kinds], job["steps"], COMMON, job["model"], job.get("extra", ())], sort_keys=True).encode()).hexdigest()

def other_is_alive(store, key):
    """True if another machine is at this job right now. A sign that no longer moves belongs to a machine that is gone."""
    a = store.get(key)
    if not a or a["id"] == "finished" or _now() - a["t"] > DEAD: return False
    _sleep(DEAD); b = store.get(key); return b["id"] != "finished" and b != a
def run_job(job, questions, store, binary, limit_s, need_card=None):
    """The job's own clock. It stops asking at the limit, and 60 seconds later it ends the whole machine, whatever is going on."""
    questions = of_block(job, questions); name = job["name"]; alive = f"{name}|alive"; me = os.urandom(6).hex()
    refuse = lambda why: (store.__setitem__(f"{name}|note|{time.time():.2f}|end", why), print(why, flush=True), why)[-1]
    if other_is_alive(store, alive): return refuse("another machine is at this job, nothing asked")
    made = store.get(f"{name}|made with"); fp = fingerprint(job, questions)
    if made is None: store[f"{name}|made with"] = fp
    elif made != fp: return refuse("the saved answers belong to other questions or settings, nothing asked")
    clock = f"{name}|first start|{job.get('attempt', 1)}"; first = store.get(clock) or time.time(); over = threading.Event()
    def beat():
        while not over.wait(BEAT): store[alive] = {"id": me, "t": _now()}
    store[alive] = {"id": me, "t": _now()}; life = threading.Thread(target=beat, daemon=True); life.start()
    def end():
        try: store[f"{job['name']}|note|{time.time():.2f}|end"] = "hard end, 60 seconds after the limit"
        finally: quit_now()
    t = threading.Timer(max(1, limit_s + GRACE - (time.time() - first)), end); t.daemon = True; t.start()
    try: return _run(job, questions, store, binary, limit_s, need_card)
    finally: t.cancel(); over.set(); life.join(); store[alive] = {"id": "finished", "t": _now()}

def memory_figures(job, store, key, left, start, sizes):
    """Starts the program without a question at each number of places and size. False if the time does not last."""
    used = "nvidia-smi --query-gpu=memory.used --format=csv,noheader"
    for places in sizes:
        for tag, cache in (("f16", "f16"), ("q8", "q8_0"), ("q4", "q4_0")):
            k = key("size", str(places), tag)
            if store.get(k): continue
            if left() < 45: return False
            s = start(cache, places)
            try: store[k] = {"places": places, "cache": cache, "parts": s.cache, "buffers": re.findall(BUFFER, s.text()), "card_used": sh(used), "load_s": s.load_s}
            finally: s.stop()
            print(job["name"], "memory", places, tag, store[k]["parts"], store[k]["card_used"], flush=True)
    return True
BUFFER = r"(\w+) +(model|KV|RS|compute|rotation) buffer size *= +([\d.]+) MiB"

def _run(job, questions, store, binary, limit_s, need_card=None):
    """store: anything that works like a dict. Keys: job|size|question. What is there already is not asked again."""
    now = time.time(); name = job["name"]; key = lambda *a: "|".join((name,) + a)
    clock = key("first start", str(job.get("attempt", 1)))    # a restart by Modal keeps the clock running, a new attempt by us sets it back
    first = store.get(clock) or now
    if first == now: store[clock] = now
    left = lambda: limit_s - (time.time() - first)          # also counts a run that was interrupted and started again
    note = lambda k, v: store.__setitem__(key("note", f"{time.time():.2f}", k), v)
    if left() <= 60: note("end", "time limit used up before the start"); return "time limit"
    card = sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader"); note("card", card or "none")
    if need_card and need_card not in card: note("end", "wrong card, nothing run"); return "wrong card"
    path = "/tmp/" + job["model"]["file"].split("/")[-1]
    note("program", sh(f"{binary} --version 2>&1")); note("model", {**job["model"], **download(job["model"], path)})
    Q = {q["id"]: q for q in questions}; done = 0
    for step in job["steps"]:
        if "sizes" in step:
            if memory_figures(job, store, key, left, lambda cache, places: Server(binary, path, cache, job.get("extra", ()), places=places), step["sizes"]): continue
            note("end", "time limit, memory figures not complete"); return "time limit"
        if "tool_lists" in step:                                 # no question is asked: the program reads every tool list in the chat form of each real model and says if it can't use one
            L = [q for q in map(json.loads, open(step["tool_lists"], encoding="utf-8")) if q["kind"] == "tool"]
            for m, info in step["forms"].items():
                form = chat_form(info); f = f"/tmp/form-{m}.jinja"; open(f, "w", encoding="utf-8").write(form); s = Server(binary, path, "f16", ("--chat-template-file", f)); bad, long = [], 0
                try:
                    for q in L:
                        try:
                            p = s.post("/apply-template", {"messages": q["messages"], "tools": q["tools"]})["prompt"]; long = max(long, len(p))
                            lost = [t["function"]["name"] for t in q["tools"] if t["function"]["name"] not in p]
                            if lost or q["messages"][-1]["content"].strip() not in p: bad.append([q["id"], "not in the text", lost[:5]])
                        except (OSError, KeyError, ValueError) as e: bad.append([q["id"], str(e), e.read().decode(errors="replace")[:300] if hasattr(e, "read") else ""])
                finally: s.stop()
                note("tool lists " + m, {"read": len(L), "refused": bad, "longest text, signs": long, "form, sha256": hashlib.sha256(form.encode()).hexdigest(), "form, signs": len(form)}); print("tool lists read in the form of", m, len(L), "refused", len(bad), "longest", long, flush=True)
            continue
        ids = [i for i in Q if Q[i]["kind"] in step["kinds"] and (Q[i].get("noise") or not step.get("noise"))]
        if "per_kind" in step: ids = [i for k in step["kinds"] for i in [j for j in ids if Q[j]["kind"] == k][:step["per_kind"]]]
        if step.get("only_if_all_right"):                        # the harder level is only asked when every answer of the level before is right
            tag, kind = step["only_if_all_right"]; before = [i for i in Q if Q[i]["kind"] == kind]; got = [mark(Q[i], store.get(key(tag, i)))[0] for i in before if store.get(key(tag, i))]
            if len(got) < len(before) or not all(got): note("skipped " + "+".join(step["kinds"]), f"{sum(got)} of {len(before)} right at {kind}"); continue
        todo = [i for i in ids if (store.get(key(step["tag"], i)) or {"finish": "error"})["finish"] == "error"]
        if not todo: continue
        if left() < 120: note("end", "time limit"); return "time limit"
        s = Server(binary, path, step["cache"], job.get("extra", ()), step.get("env"), ub=step.get("ub", 512))
        try:
            note("start " + step["tag"], {"command": " ".join(s.cmd), "env": step.get("env"), "load_s": s.load_s, "cache": s.cache, "log": s.text()[:60000]})
            if not store.get(key("template")): store[key("template")] = s.post("/apply-template", {"messages": [{"role": "user", "content": "Hello"}]})["prompt"]
            note("memory at the start " + step["tag"], sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader"))      # before the first question, as in the memory step
            for i in todo:
                if left() < 60: note("end", "time limit"); return "time limit"
                for n in (1, 2):                                                 # one bad reply must not stop the rest
                    t1 = time.time()
                    try: a = s.ask(Q[i], Q[i].get("max_tokens", 512)); break
                    except (OSError, KeyError, ValueError) as e:
                        body = e.read().decode(errors="replace")[:300] if hasattr(e, "read") else ""
                        a = dict(text="", tool_calls=[], finish="error", error=f"{type(e).__name__}: {e} {body}")
                        if "does not match the expected" in body: a.update(finish="unparsed", seconds=round(time.time() - t1, 2)); break
                        if s.p.poll() is not None: note("server died", s.text()[-6000:]); raise RuntimeError("server died:\n" + s.text()[-3000:])
                store[key(step["tag"], i)] = a; done += 1
                print(name, step["tag"], i, a.get("read"), a.get("wrote"), a.get("seconds"), a["finish"], flush=True)
            if m := sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader"): note("memory " + step["tag"], m)
        finally: s.stop()
    note("end", f"finished, {done} new answers in this run"); return "finished"
