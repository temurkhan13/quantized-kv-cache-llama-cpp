"""The trial, as data. Fixed before the first answer."""
def M(repo, revision, file, size, sha): return dict(repo=repo, revision=revision, file=file, bytes=size, sha256=sha)
MODELS = {}   # filled by 03_fix_models.py from Hugging Face's own figures, see models.json
import json, os
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.json")
if os.path.exists(_p): MODELS = json.load(open(_p))
LONG = ["oolong", "tool", "code", "chain"]
SIZES = (("f16", "f16"), ("q8", "q8_0"), ("q4", "q4_0"))
def long_steps(): return [dict(tag="f16", cache="f16", kinds=LONG)] + [dict(tag=t, cache=c, kinds=LONG, per_kind=5) for t, c in SIZES[1:]]
JOBS = {
    # name: steps, and the hard limit in seconds. The limit covers everything from the first start, also a restart by Modal.
    "control": dict(model="qwen25", limit_s=1500, steps=[dict(tag=t, cache=c, kinds=["gsm"]) for t, c in SIZES]
        + [dict(tag="f16again", cache="f16", kinds=["gsm"], per_kind=20),
           dict(tag="q4norot", cache="q4_0", kinds=["gsm"], env={"LLAMA_ATTN_ROT_DISABLE": "1"}, only_if_right_at_least=("q4", 0.20))]),
    "gemma": dict(model="gemma", limit_s=1800, steps=long_steps()),
    "qwen36": dict(model="qwen36", limit_s=1800, steps=long_steps()),
    "qwen3": dict(model="qwen3", limit_s=900, steps=[dict(tag="f16", cache="f16", kinds=LONG, per_kind=3), dict(tag="q4", cache="q4_0", kinds=LONG, per_kind=3)]),
    # no graphics card, a tiny model, 2 short questions: only tests the way through
    "smoke": dict(model="tiny", limit_s=420, steps=[dict(tag=t, cache=c, kinds=["gsm", "smalltool"], per_kind=2) for t, c in SIZES]),
    # the same again, to see that a run goes on and its answers can be fetched after this PC has hung up
    "smoke2": dict(model="tiny", limit_s=420, steps=[dict(tag=t, cache=c, kinds=["gsm", "smalltool", "cuttool"]) for t, c in SIZES[:2]]),
}
def job(name, attempt=1): return {**JOBS[name], "name": name, "attempt": attempt, "model": MODELS[JOBS[name]["model"]]}
