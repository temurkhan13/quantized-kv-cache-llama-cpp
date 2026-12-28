"""Makes the trial's questions. Fixed seed, same output every time. Usage: py -3 02_make_trial_questions.py <folder with tok_*.json>
None of these questions, and none of the three Oolong texts, may be used in the main run (data/used-in-trial.json)."""
import ast, json, random, re, string, sys, uuid, hashlib
from tokenizers import Tokenizer
SEED = 20261227
N = 15                                   # per kind
TOK = {k: Tokenizer.from_file(f"{sys.argv[1]}/tok_{k}.json") for k in ("gemma", "qwen36", "qwen3")}
ntok = lambda s: max(len(t.encode(s, add_special_tokens=False).ids) for t in TOK.values())
rows = lambda f: [json.loads(l) for l in open(f"sources/{f}", encoding="utf-8")]
out, used = [], {"oolong_texts": [], "ids": []}

# 1. Oolong: three whole texts are given to the trial, one of each length, 5 questions each
R = [r for r in rows("oolong_8_16_32k.jsonl")]
def options(r):
    m = re.search(r"one of the labels: (.*?)\.?$", r["question"].strip()); return [x.strip() for x in m.group(1).rstrip(".").split(",")] if m else None
def ok(r):
    if len(ast.literal_eval(r["answer"])) != 1: return False       # two right answers
    o = options(r); return o is None or len(o) > 1                  # only one label to choose from
texts = {}
for r in R: texts.setdefault((r["context_len"], r["dataset"], r["context_window_id"]), []).append(r)
rnd = random.Random(SEED); taken = set(); turn = []
for L in (8192, 16384, 32768):
    k = rnd.choice(sorted(k for k in texts if k[0] == L and k[1] not in taken and sum(map(ok, texts[k])) >= 5)); taken.add(k[1])
    used["oolong_texts"].append([L, k[1], k[2]])
    g = sorted((r for r in texts[k] if ok(r)), key=lambda r: r["id"])
    turn.append([])
    for r in sorted(rnd.sample(g, 5), key=lambda r: r["id"]):
        turn[-1].append(dict(id=f"oolong-{r['id']}", kind="oolong", length=L, text=f"{k[0]}-{k[1]}-{k[2]}", prompt=r["context_window_text"] + "\n" + r["question"],
                        question=r["question"], answer_type=r["answer_type"].split(".")[-1], options=options(r), gold=str(ast.literal_eval(r["answer"])[0])))
out += [q for three in zip(*turn) for q in three]             # short, middle, long, short, ... so the first 3 or 5 have all lengths

# 2. Tool calls: questions from BFCL's "live multiple", because all 200 of "multiple" are kept for the main run.
# Same shape as "multiple": 2 to 4 tools of its own, one right call, the same part of the checker. English signs only, no system message
from tools import openai_tool, sent_name, words
TARGET = 15500                           # word pieces of tool list, largest count of the three models
sp = [q for q in rows("bfcl_live_multiple.json") if 2 <= len(q["function"]) <= 4 and [m["role"] for m in q["question"][0]] == ["user"] and json.dumps(q, ensure_ascii=False).isascii()]
ans = {a["id"]: a["ground_truth"] for a in rows("bfcl_answers_live_multiple.json")}
pool = {}
for f in ("multiple", "simple_python", "parallel_multiple"):
    for q in rows(f"bfcl_{f}.json"):
        for t in q["function"]: pool.setdefault(sent_name(t["name"]), t)
rnd = random.Random(SEED + 1)
for n, q in enumerate(rnd.sample(sp, N)):
    own = q["function"]; right = next(iter(ans[q["id"]][0])); names = {sent_name(t["name"]) for t in own}
    fill = [t for s, t in sorted(pool.items()) if s not in names and not words(t["name"]) & words(right)]
    rnd.shuffle(fill); tools, size = [], sum(ntok(json.dumps(openai_tool(t))) for t in own)
    for t in fill:
        c = ntok(json.dumps(openai_tool(t)))
        if size + c > TARGET: break
        tools.append(t); size += c
    pos = {0: 0, 1: len(tools) // 2, 2: len(tools)}[n % 3]
    tools[pos:pos] = own
    out.append(dict(id=f"tool-{q['id']}", kind="tool", text=q["id"], messages=q["question"][0], tools=[openai_tool(t) for t in tools],
                    function=own, gold=ans[q["id"]], position=("start", "middle", "end")[n % 3], n_tools=len(tools)))

# 3 and 4. RULER's wording (niah_multikey_3 and variable tracking), own generator, sizes by the largest count of the three models
MAXTOK = 31500
from ruler import niah, chains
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
    for i in range(N):
        prompt, gold, extra = make(rnd, size)
        out.append(dict(id=f"{kind}-t{i:02d}", kind=kind, text=f"{kind}-t{i:02d}", prompt=prompt, gold=gold, **extra))
    print(kind, "size", size)

# 5. School maths for the known collapse: 5 worked examples from the training part, 100 questions from the test part
tr, te = rows("gsm_train.jsonl"), rows("gsm_test.jsonl"); rnd = random.Random(SEED + 3)
ex = rnd.sample(tr, 5); clean = lambda a: re.sub(r"<<.*?>>", "", a)
head = "Solve the last problem in the same way as the examples. End with a line \"#### \" and the number.\n\n" + "".join(f"Question: {e['question']}\nAnswer: {clean(e['answer'])}\n\n" for e in ex)
for q in rnd.sample(te, 100):
    out.append(dict(id=f"gsm-{q['i']}", kind="gsm", text=f"gsm-{q['i']}", prompt=head + f"Question: {q['question']}\nAnswer:", gold=q["answer"].split("####")[-1].strip().replace(",", "")))

used["ids"] = [q["id"] for q in out]
assert len(set(used["ids"])) == len(out) == 160
with open("data/trial-questions.jsonl", "w", encoding="utf-8", newline="\n") as g:
    for q in out: g.write(json.dumps(q, ensure_ascii=False) + "\n")
json.dump(used, open("data/used-in-trial.json", "w"), indent=1)
for k in ("oolong", "tool", "code", "chain", "gsm"):
    n = [ntok(q["prompt"]) if "prompt" in q else ntok(json.dumps(q["tools"]) + str(q["messages"])) for q in out if q["kind"] == k]
    print(k, len(n), "word pieces, largest count of the three:", min(n), "to", max(n))
print(hashlib.sha256(open("data/trial-questions.jsonl", "rb").read()).hexdigest())
