"""The retest, as data. Fixed before the first answer."""
import json, os
MODELS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.json")))
STEPS = [dict(tag="f16", cache="f16", kinds=["chain", "oolong", "code4", "code8"]),
         dict(sizes=[8192, 262144]),                              # memory, before the 16 codes, so that a slow download can't cost us these figures
         dict(tag="f16", cache="f16", kinds=["code16"], only_if_all_right=("f16", "code8"))]
JOBS = {
    # limit_s: hard limit in seconds. It covers everything from the first start, also a restart by Modal
    "gemma": dict(model="gemma", limit_s=780, steps=STEPS),
    "qwen36": dict(model="qwen36", limit_s=660, steps=STEPS),
    # no graphics card, a tiny model, short questions: only tests the way through
    "smoke": dict(model="tiny", limit_s=420, steps=[dict(tag="f16", cache="f16", kinds=["gsm", "smalltool"]), dict(sizes=[2048, 4096])]),
}
def job(name, attempt=1): return {**JOBS[name], "name": name, "attempt": attempt, "model": MODELS[JOBS[name]["model"]]}
