"""Modal side. Nothing here runs by itself: only `modal run --detach kvapp.py::trial --job <job>` starts a card.
No Volume, no secret, no deploy, no web address, no region choice, no second try, nothing kept warm."""
import json, os, time
import modal
HERE = os.path.dirname(os.path.abspath(__file__)); TAG = "b13368"      # the ready-made build of commit 7b923e60, the same as v1.2.0
REL = f"https://github.com/ggml-org/llama.cpp/releases/download/{TAG}"
PARTS = [(f"llama-{TAG}-bin-ubuntu-cuda-13.5-x64.tar.gz", "5e02a5c20816617e12a1a80bccb28adb796effd60a277280bedece458d7f3ebd"),
         (f"cudart-llama-{TAG}-bin-ubuntu-cuda-13.5-x64.tar.gz", "23b3f4a151e762dc15690450a4504b6d0e32cce441a6b6fbe9ae9c5cb3cb875d")]
image = (modal.Image.from_registry("ubuntu:24.04", add_python="3.12").apt_install("curl", "ca-certificates", "libgomp1", "libssl3t64")
         .run_commands("mkdir -p /opt/llama", *[f"cd /tmp && curl -fsSL --retry 5 {REL}/{f} -o p.tgz && echo '{s}  p.tgz' | sha256sum -c - && tar -xzf p.tgz -C /opt/llama --strip-components=1 && rm p.tgz" for f, s in PARTS])
         .env({"LD_LIBRARY_PATH": "/opt/llama"}))
image = image.add_local_dir(HERE, "/root/kv", ignore=["sources/**", "out/**", "**/__pycache__/**", "__pycache__/**"])   # scripts and questions, about 40 MB
app = modal.App("kv-cache-study")
STORE = "kv-cache-trial"                                   # a Modal Dict: small texts only, each entry goes by itself 7 days after the last use
SAFE = dict(image=image, min_containers=0, buffer_containers=0, max_containers=1, scaledown_window=2, retries=0, single_use_containers=True)

def go(name, attempt, questions, card):
    import sys; sys.path.insert(0, "/root/kv")
    from jobs import job; from kvrun import run_job
    store = modal.Dict.from_name(STORE, create_if_missing=True); Q = [json.loads(l) for l in open(questions, encoding="utf-8")]
    j = job(name, attempt); return run_job(j, Q, store, "/opt/llama/llama-server", j["limit_s"], card)

# The hard limit for one start: 30 minutes and a bit. jobs.py has a shorter limit of its own for each job.
@app.function(gpu="L40S", cpu=(2, 2), memory=(24576, 40960), timeout=1920, startup_timeout=300, **SAFE)
def trial(job: str, attempt: int = 1):
    assert job in ("control", "gemma", "qwen36", "qwen3"); return go(job, attempt, "/root/kv/data/trial-questions.jsonl", "L40S")

@app.function(cpu=(4, 4), memory=(4096, 8192), timeout=660, startup_timeout=300, **SAFE)
def smoke(job: str = "smoke", attempt: int = 1):
    """No graphics card. First the three test scripts, then a tiny model with short questions through the same lines of code."""
    import subprocess, sys
    assert job in ("smoke", "smoke2"); store = modal.Dict.from_name(STORE, create_if_missing=True)
    if job == "smoke":
        for f in ("test_marking.py", "test_marking.py data/main-questions.jsonl", "test_run.py", "test_summary.py"):
            r = subprocess.run([sys.executable, *f.split()], cwd="/root/kv", capture_output=True, text=True, timeout=45)
            store[f"smoke|note|{time.time():.2f}|{f}"] = {"code": r.returncode, "out": (r.stdout + r.stderr)[-6000:]}; print(f, "exit code", r.returncode, r.stdout.strip()[-200:], flush=True)
    return go(job, attempt, "/root/kv/data/smoke-questions.jsonl", None)
