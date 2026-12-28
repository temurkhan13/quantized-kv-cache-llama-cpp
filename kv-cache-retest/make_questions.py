"""Makes the retest's questions. Fixed seeds, same output every time.
Usage: py -3 make_questions.py <folder with tok_*.json>. Reads the trial's folder, writes only here.
Counting: new questions about the trial's three texts and two more texts. The main run gives up those two texts."""
import ast, collections, hashlib, json, random, re, sys
from tokenizers import Tokenizer
from ruler import niah_many
OLD = "../kv-cache-compression/"; SEED = 20261229; MAXTOK = 31500
TOK = {k: Tokenizer.from_file(f"{sys.argv[1]}/tok_{k}.json") for k in ("gemma", "qwen36", "qwen3")}
ntok = lambda s: max(len(t.encode(s, add_special_tokens=False).ids) for t in TOK.values())
rows = lambda f: [json.loads(l) for l in open(OLD + f, encoding="utf-8")]
trial = rows("data/trial-questions.jsonl"); used = json.load(open(OLD + "data/used-in-trial.json")); out = []

# 1. The chain questions that one of the two models did not finish at 512. Asked again with room for 1,024
CUT = ["chain-t00", "chain-t01", "chain-t02", "chain-t04", "chain-t05", "chain-t09"]
out += [{**q, "max_tokens": 1024} for q in trial if q["id"] in CUT]

# 2. Counting, with one more line: only the result. 12 questions a text, or all that are left
LINE = "\nReply with that one line only. Do not write a list, your working or anything else."
def options(r):
    m = re.search(r"one of the labels: (.*?)\.?$", r["question"].strip()); return [x.strip() for x in m.group(1).rstrip(".").split(",")] if m else None
def ok(r):
    if len(ast.literal_eval(r["answer"])) != 1: return False
    o = options(r); return o is None or len(o) > 1
def guess(q):
    """How often plain guessing is right: one of the named labels, one of two named users, more or less common. 0 where nothing is named."""
    if q["answer_type"] == "LABEL": return 1 / len(q["options"])
    if q["answer_type"] == "COMPARISON": return 0.5
    return 0.5 if re.search(r"User \d+ or User \d+", q["question"]) else 0.0
texts = {}
for r in rows("sources/oolong_8_16_32k.jsonl"): texts.setdefault((int(r["context_len"]), r["dataset"], str(r["context_window_id"])), []).append(r)
mine = [(int(L), d, str(w)) for L, d, w in used["oolong_texts"]]; asked = {q["id"] for q in trial}; rnd = random.Random(SEED); more = []
for L in (8192, 16384):
    more.append(rnd.choice(sorted(k for k in texts if k[0] == L and k not in mine and k[1] not in {m[1] for m in mine + more} and sum(map(ok, texts[k])) >= 12)))
for k in mine + more:
    g = sorted((r for r in texts[k] if ok(r) and f"oolong-{r['id']}" not in asked), key=lambda r: r["id"])
    for r in sorted(rnd.sample(g, min(12, len(g))), key=lambda r: r["id"]):
        q = dict(id=f"oolong-{r['id']}", kind="oolong", length=k[0], text=f"{k[0]}-{k[1]}-{k[2]}", prompt=r["context_window_text"] + "\n" + r["question"] + LINE, question=r["question"],
                 answer_type=r["answer_type"].split(".")[-1], options=options(r), gold=str(ast.literal_eval(r["answer"])[0]), max_tokens=128)
        q["guess"] = round(guess(q), 4); out.append(q)

# 3. Codes: 4, 8 and 16 at once, 15 questions each
rnd = random.Random("retest codes, a7f3c1")           # words, not the next number: the first version drew the main run's codes
for k, room in ((4, 512), (8, 1024), (16, 2048)):
    lo, hi = 10, 6000
    while lo < hi:
        m = (lo + hi + 1) // 2
        if ntok(niah_many(random.Random(1), m, k)[0]) <= MAXTOK: lo = m
        else: hi = m - 1
    for i in range(15):
        p, gold, extra = niah_many(rnd, int(lo * 0.995), k); out.append(dict(id=f"code{k}-r{i:02d}", kind=f"code{k}", text=f"code{k}-r{i:02d}", prompt=p, gold=gold, max_tokens=room, **extra))

UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
elsewhere = {c for f in ("trial", "main", "smoke") for q in rows(f"data/{f}-questions.jsonl") for c in re.findall(UUID, json.dumps(q))}; seen = set()
for q in out:
    if q["kind"].startswith("code"):
        c = set(re.findall(UUID, q["prompt"])); assert not c & (elsewhere | seen), "a code is used twice"; seen |= c
print("codes in these questions", len(seen), "| in the trial, main run and smoke", len(elsewhere), "| shared 0")
ids = [q["id"] for q in out]; assert len(set(ids)) == len(ids)
with open("data/retest-questions.jsonl", "w", encoding="utf-8", newline="\n") as g:
    for q in out: g.write(json.dumps(q, ensure_ascii=False) + "\n")
json.dump({"texts_the_main_run_gives_up": more, "ids": ids}, open("data/used-in-retest.json", "w"), indent=1)
for k in ("chain", "oolong", "code4", "code8", "code16"):
    n = [ntok(q["prompt"]) for q in out if q["kind"] == k]; print(k, len(n), "word pieces, largest count of the three:", min(n), "to", max(n), "together", sum(n))
c = [q for q in out if q["kind"] == "oolong"]; G = sum(q["guess"] for q in c)
print("counting by text", dict(collections.Counter(q["text"] for q in c))); print("by answer", dict(collections.Counter(q["answer_type"] for q in c)), "open ones", sum(q["guess"] == 0 for q in c), "before or after a date", sum("before" in q["question"] for q in c))
print("right by guessing", round(G, 1), "of", len(c)); print("the best single answer for more or less common", collections.Counter(re.search("more common|less common|same frequency", q["gold"]).group(0) for q in c if q["answer_type"] == "COMPARISON"))
print(hashlib.sha256(open("data/retest-questions.jsonl", "rb").read()).hexdigest())
