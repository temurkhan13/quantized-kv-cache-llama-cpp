"""Turns Held Out Lab's public documents into our list, one row for each question. Their selection (first 4 documents of each length), their order, their text, their seeds.
Usage: py -3 make_questions.py. The code that decides all this is theirs: heldoutlab/harness/run.py and config.py, unchanged."""
import hashlib, json, sys
sys.path.insert(0, "heldoutlab/harness")
import config as cfg, run
raw = open("heldoutlab/tasks/public.jsonl", "rb").read(); assert hashlib.sha256(raw).hexdigest() == "7d7274f658054674c0a1347a2918999c6333465cc8b832d9a9ea23e88df248d1"
docs = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]; m = cfg.MODELS["gemma4"]; out = []
for kind, contexts in (("main", cfg.CONTEXTS), ("noise", cfg.NOISE_CONTEXTS)):
    for d in run.select_docs(docs, contexts, cfg.FALLBACK_DOCS_PER_CONTEXT):
        for q in d["questions"]:
            body = {"model": "local", "messages": run.messages_for(d, q), "seed": cfg.question_seed(kind, q["qid"]), "max_tokens": cfg.max_tokens("gemma4"), "stream": False, "cache_prompt": True, **m["sampler"], **m["extra_body"]}
            out.append(dict(id=("noise-" if kind == "noise" else "") + q["qid"], kind=kind, qid=q["qid"], ctx=d["ctx"], doc_id=d["doc_id"], family=q["family"], question=q, body=body))
theirs = {a: {r["qid"]: r for r in map(json.loads, open(f"heldoutlab/their-results/{a}.jsonl", encoding="utf-8"))} for a in "AB"}; mine = [q for q in out if q["kind"] == "main"]
assert len(mine) == 96 and len(out) == 128 and all([q["qid"] for q in mine] == list(theirs[a]) and all(q["body"]["seed"] == theirs[a][q["qid"]]["seed"] for q in mine) for a in "AB")
with open("data/heldout-questions.jsonl", "w", encoding="utf-8", newline="\n") as g:
    for q in out: g.write(json.dumps(q, ensure_ascii=False) + "\n")
# for the check without a card: 3 questions on the shortest document, short answers
small = [{**q, "body": {**q["body"], "max_tokens": 160}} for q in mine[:3]] + [{**mine[0], "id": "noise-" + mine[0]["id"], "kind": "noise", "body": {**mine[0]["body"], "max_tokens": 160, "seed": 5}}]
open("data/smoke-questions.jsonl", "w", encoding="utf-8", newline="\n").write("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in small))
print(len(out), "rows. The 96 questions, their order and their seeds are the same as in Held Out Lab's own answers"); print({k: m[k] for k in ("sampler", "extra_body", "max_tokens")})
