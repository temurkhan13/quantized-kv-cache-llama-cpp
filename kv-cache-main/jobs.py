"""The main run, as data. Fixed before the first answer. One job is one block of about 140 questions, at all three cache sizes."""
import json, os
MODELS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.json")))
SIZES = (("f16", "f16"), ("q8", "q8_0"), ("q4", "q4_0"))
def steps(kinds, places=(), noise=True):
    return ([dict(sizes=list(places))] if places else []) + [dict(tag=t, cache=c, kinds=kinds) for t, c in SIZES] + ([dict(tag="noise", cache="f16", kinds=kinds, noise=True, ub=256)] if noise else [])
PLACES = dict(qwen3=[8192, 32768, 40960], gemma=[32768, 131072], qwen36=[32768, 131072])       # memory, not measured before. Only in block 1
LIMIT = dict(qwen3=4200, gemma=2200, qwen36=2200)      # seconds from the first start, also after a restart by Modal
JOBS = {f"{m}-{b}": dict(model=m, block=b, limit_s=LIMIT[m], steps=steps(["tool", "chain"], PLACES[m] if b == 1 else ())) for m in LIMIT for b in (1, 2, 3, 4)}
# only if RULES.md, section 4 takes the chains away from Qwen3 8B
JOBS |= {f"qwen3-{b}-tools": dict(model="qwen3", block=b, limit_s=1500, steps=steps(["tool"])) for b in (2, 3, 4)}
# only if RULES.md, section 6 allows it. At the very end, shown apart
JOBS |= {f"{m}-codes": dict(model=m, block=9, limit_s=s, steps=steps(["code16"], noise=False)) for m, s in (("qwen3", 2900), ("gemma", 1700), ("qwen36", 1500))}
# no graphics card, a tiny model, short questions: tests the way through, with a noise step, memory figures and all tool lists
JOBS["smoke"] = dict(model="tiny", block=1, limit_s=1000, steps=[dict(sizes=[2048])] + [dict(tag=t, cache=c, kinds=["gsm", "smalltool"]) for t, c in SIZES]
                     + [dict(tag="noise", cache="f16", kinds=["gsm", "smalltool"], noise=True, ub=256), dict(tool_lists="/root/kv/data/main-questions.jsonl", forms={m: MODELS[m] for m in LIMIT})])
JOBS["smoke2"] = JOBS["smoke3"] = JOBS["smoke"]        # the same again after a repair
def job(name, attempt=1): return {**JOBS[name], "name": name, "attempt": attempt, "model": MODELS[JOBS[name]["model"]]}
