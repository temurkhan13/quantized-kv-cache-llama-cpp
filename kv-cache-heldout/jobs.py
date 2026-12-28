"""Held Out Lab's test on Gemma 4 26B, as data. Fixed before the first answer."""
import json, os
MODELS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.json")))
# 4 bit before 8 bit: if the time runs out, the part that nobody has measured is there. Last their noise step: not squeezed, another seed, texts of 16k
STEPS = [dict(tag="f16", cache="f16", kinds=["main"]), dict(tag="q4", cache="q4_0", kinds=["main"]), dict(tag="q8", cache="q8_0", kinds=["main"]), dict(tag="f16", cache="f16", kinds=["noise"])]
JOBS = {"heldout": dict(model="gemma", limit_s=3600, steps=STEPS)} | {n: dict(model="tiny", limit_s=600, steps=STEPS) for n in ("smoke", "smoke2", "smoke3")}
def job(name, attempt=1): return {**JOBS[name], "name": name, "attempt": attempt, "model": MODELS[JOBS[name]["model"]]}
