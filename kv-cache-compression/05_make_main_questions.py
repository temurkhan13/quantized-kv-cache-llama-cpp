"""Makes the main run's 520 questions, the very same for every model and every cache size. Fixed before the first answer.
Usage: py -3 05_make_main_questions.py <folder with tok_*.json>. Writes data/main-questions.jsonl. Nothing from the trial is used again."""
import ast, collections, hashlib, json, random, re, sys
from tokenizers import Tokenizer
from tools import openai_tool, sent_name, words
from ruler import niah, chains
SEED = 20261228; TOOLS, MAXTOK = 15500, 31500
TOK = {k: Tokenizer.from_file(f"{sys.argv[1]}/tok_{k}.json") for k in ("gemma", "qwen36", "qwen3")}
ntok = lambda s: max(len(t.encode(s, add_special_tokens=False).ids) for t in TOK.values())
rows = lambda f: [json.loads(l) for l in open(f"sources/{f}", encoding="utf-8")]
used = json.load(open("data/used-in-trial.json")); out = []

# 1. Counting: 200 questions from the 53 texts that the trial left. At most 4 for each text: 70 of 8,192, 70 of 16,384, 60 of 32,768
def options(r):
    m = re.search(r"one of the labels: (.*?)\.?$", r["question"].strip()); return [x.strip() for x in m.group(1).rstrip(".").split(",")] if m else None
def ok(r):
    if len(ast.literal_eval(r["answer"])) != 1: return False
    o = options(r); return o is None or len(o) > 1
texts = {}
for r in rows("oolong_8_16_32k.jsonl"): texts.setdefault((int(r["context_len"]), r["dataset"], str(r["context_window_id"])), []).append(r)
for L, d, w in used["oolong_texts"]: del texts[int(L), d, str(w)]
rnd = random.Random(SEED)
for L, want in ((8192, 70), (16384, 70), (32768, 60)):
    K = sorted(k for k in texts if k[0] == L); three = set(rnd.sample(K, 4 * len(K) - want))      # these texts give 3 questions, the others 4
    for k in K:
        g = sorted((r for r in texts[k] if ok(r)), key=lambda r: r["id"])
        for r in sorted(rnd.sample(g, 3 if k in three else 4), key=lambda r: r["id"]):
            out.append(dict(id=f"oolong-{r['id']}", kind="oolong", length=L, text=f"{L}-{k[1]}-{k[2]}", prompt=r["context_window_text"] + "\n" + r["question"],
                            question=r["question"], answer_type=r["answer_type"].split(".")[-1], options=options(r), gold=str(ast.literal_eval(r["answer"])[0])))

# 2. Tool calls: all 200 of "multiple", with the same filler tools and the same rule as in the trial
ans = {a["id"]: a["ground_truth"] for a in rows("bfcl_answers_multiple.json")}
pool = {}
for f in ("multiple", "simple_python", "parallel_multiple"):
    for q in rows(f"bfcl_{f}.json"):
        for t in q["function"]: pool.setdefault(sent_name(t["name"]), t)
rnd = random.Random(SEED + 1); sp = rows("bfcl_multiple.json")
assert len(sp) == 200
for n, q in enumerate(rnd.sample(sp, 200)):
    own = q["function"]; right = next(iter(ans[q["id"]][0])); names = {sent_name(t["name"]) for t in own}
    fill = [t for s, t in sorted(pool.items()) if s not in names and not words(t["name"]) & words(right)]
    rnd.shuffle(fill); tools, size = [], sum(ntok(json.dumps(openai_tool(t))) for t in own)
    for t in fill:
        c = ntok(json.dumps(openai_tool(t)))
        if size + c > TOOLS: break
        tools.append(t); size += c
    pos = {0: 0, 1: len(tools) // 2, 2: len(tools)}[n % 3]
    tools[pos:pos] = own
    out.append(dict(id=f"tool-{q['id']}", kind="tool", text=q["id"], messages=q["question"][0], tools=[openai_tool(t) for t in tools],
                    function=own, gold=ans[q["id"]], position=("start", "middle", "end")[n % 3], n_tools=len(tools)))

# 3 and 4. RULER's wording (niah_multikey_3 and variable tracking), own generator, sizes by the largest count of the three models
rnd = random.Random(SEED + 2)
def fit(make):                           # largest size that stays under the limit
    lo, hi = 10, 6000
    while lo < hi:
        m = (lo + hi + 1) // 2
        if ntok(make(random.Random(1), m)[0]) <= MAXTOK: lo = m
        else: hi = m - 1
    return lo
for kind, make in (("code", niah), ("chain", chains)):
    size = int(fit(make) * 0.995)
    for i in range(60):
        prompt, gold, extra = make(rnd, size)
        out.append(dict(id=f"{kind}-m{i:02d}", kind=kind, text=f"{kind}-m{i:02d}", prompt=prompt, gold=gold, **extra))
    print(kind, "size", size)


# Order: the kinds take turns, so that a run that breaks off has some of each. The first of each kind are the 100 for the ordinary noise
rnd = random.Random(SEED + 9); by = {k: [q for q in out if q["kind"] == k] for k in ("oolong", "tool", "code", "chain")}
for v in by.values(): rnd.shuffle(v)
for k, n in (("oolong", 38), ("tool", 38), ("code", 12), ("chain", 12)):
    for q in by[k][:n]: q["noise"] = True
out = sorted((q for v in by.values() for q in v), key=lambda q: (by[q["kind"]].index(q) + 0.5) / len(by[q["kind"]]))
ids = [q["id"] for q in out]
assert len(set(ids)) == 520 and not set(ids) & set(used["ids"]) and sum("noise" in q for q in out) == 100
per = collections.Counter(q["text"] for q in out if q["kind"] == "oolong"); assert len(per) == 53 and max(per.values()) == 4
with open("data/main-questions.jsonl", "w", encoding="utf-8", newline="\n") as g:
    for q in out: g.write(json.dumps(q, ensure_ascii=False) + "\n")
for k in by:
    n = [ntok(q["prompt"]) if "prompt" in q else ntok(json.dumps(q["tools"]) + str(q["messages"])) for q in by[k]]
    print(k, len(n), "word pieces, largest count of the three:", min(n), "to", max(n), "together", sum(n))
print("texts", collections.Counter(per.values()), "answers wanted", collections.Counter((q["length"], q["answer_type"]) for q in by["oolong"]))
print(hashlib.sha256(open("data/main-questions.jsonl", "rb").read()).hexdigest())
