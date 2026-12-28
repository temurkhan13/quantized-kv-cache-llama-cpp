# Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.
"""Makes the main run's 560 questions, the very same for every model and every cache size. Fixed before the first answer.
430 tool calls (all 200 of BFCL's "multiple", 230 of "live multiple") and 130 chains. None was asked in the trial or the retest.
Usage: py -3 make_questions.py <folder with tok_*.json>. Reads the trial's and the retest's folders, writes only here."""
import collections, hashlib, json, random, sys
from tokenizers import Tokenizer
from ruler import chains, niah_many
from tools import openai_tool, sent_name, words
OLD, RE = "../kv-cache-compression/", "../kv-cache-retest/"; TOOLS, MAXTOK, PLACES, BLOCKS = 15500, 31500, 36864, 4
TOK = {k: Tokenizer.from_file(f"{sys.argv[1]}/tok_{k}.json") for k in ("gemma", "qwen36", "qwen3")}
ntok = lambda s: max(len(t.encode(s, add_special_tokens=False).ids) for t in TOK.values())
rows = lambda f: [json.loads(l) for l in open(f, encoding="utf-8")]
size = lambda q: ntok(q["prompt"]) if "prompt" in q else ntok(json.dumps(q["tools"]) + str(q["messages"]))
earlier = rows(OLD + "data/trial-questions.jsonl") + rows(RE + "data/retest-questions.jsonl"); first = rows(OLD + "data/main-questions.jsonl")
own_set = lambda q: "+".join(sorted(sent_name(t["name"]) for t in q["function"]))

# 1. The 200 tool calls and 60 chains of the first list, unchanged. That list was fixed before the trial
out = [{k: v for k, v in q.items() if k != "noise"} for q in first if q["kind"] in ("tool", "chain")]
for q in out: q["source"] = "multiple" if q["kind"] == "tool" else "first list"

# 2. 230 tool calls of "live multiple", at most 2 with the same tools of their own (one set has 3). Same rule for the filler tools as before
BAD = ("507-149-4", "862-181-3", "964-207-0")                              # can't be answered right, found by session B
said = {q["messages"][0]["content"].strip().lower() for q in earlier + out if q["kind"] == "tool"}
sp = [q for q in rows(OLD + "sources/bfcl_live_multiple.json") if 2 <= len(q["function"]) <= 4 and [m["role"] for m in q["question"][0]] == ["user"]
      and json.dumps(q, ensure_ascii=False).isascii() and not any(b in q["id"] for b in BAD) and f"tool-{q['id']}" not in {e["id"] for e in earlier}]
ans = {a["id"]: a["ground_truth"] for a in rows(OLD + "sources/bfcl_answers_live_multiple.json")}; pool = {}
for f in ("multiple", "simple_python", "parallel_multiple"):
    for q in rows(OLD + f"sources/bfcl_{f}.json"):
        for t in q["function"]: pool.setdefault(sent_name(t["name"]), t)
rnd = random.Random("main run, live tool calls"); rnd.shuffle(sp); per, live = collections.Counter(), []
for most in (2, 3):                                                         # with 2 there are only 229, so one set gives 3
    for q in sp:
        s = q["question"][0][0]["content"].strip().lower()
        if len(live) < 230 and per[own_set(q)] < most and s not in said: per[own_set(q)] += 1; said.add(s); live.append(q)
assert len(live) == 230, len(live)
def build(q, n, rnd):
    own = q["function"]; right = next(iter(ans[q["id"]][0])); names = {sent_name(t["name"]) for t in own}
    fill = [t for s, t in sorted(pool.items()) if s not in names and not words(t["name"]) & words(right)]
    rnd.shuffle(fill); tools, total = [], sum(ntok(json.dumps(openai_tool(t))) for t in own)
    for t in fill:
        c = ntok(json.dumps(openai_tool(t)))
        if total + c > TOOLS: break
        tools.append(t); total += c
    pos = {0: 0, 1: len(tools) // 2, 2: len(tools)}[n % 3]; tools[pos:pos] = own
    return dict(id=f"tool-{q['id']}", kind="tool", source="live multiple", text=q["id"], messages=q["question"][0], tools=[openai_tool(t) for t in tools],
                    function=own, gold=ans[q["id"]], position=("start", "middle", "end")[n % 3], n_tools=len(tools))
at = len(out); out += [build(q, n, rnd) for n, q in enumerate(live)]

# 2b. Repairs after the check by session B, before any answer. Eight live questions are swapped, all others stay as they were
SWAP = {"947-197-0": "form forbids the answer", "595-158-1": "form forbids the answer", "552-153-1": "form forbids the answer", "906-186-3": "answer not in the question", "264-126-1": "answer not in the question",
        "988-219-0": "answer not in the question", "1013-242-0": "answer not in the question", "776-172-1": "answer not in the question"}
NOT_AS_NEW = ("907-186-4", "597-158-3")                                     # read by hand and not taken: the goal of the journey is not in the question, one room is asked for but not allowed
from check_questions import form_faults
where = [i for i in range(at, len(out)) if any(out[i]["text"].endswith("_" + s) for s in SWAP)]; assert len(where) == 8
for i in where: per[own_set(out[i])] -= 1
spare = [q for q in sp if q["id"] not in {x["id"] for x in live} and not any(q["id"].endswith("_" + s) for s in NOT_AS_NEW)]; new = []
for most in (2, 3):
    for q in spare:
        s = q["question"][0][0]["content"].strip().lower(); probe = dict(id=q["id"], function=q["function"], gold=ans[q["id"]])
        if len(new) < 8 and per[own_set(q)] < most and s not in said and q not in new and not any(form_faults(probe)): per[own_set(q)] += 1; said.add(s); new.append(q)
assert len(new) == 8; rnd = random.Random("main run, swapped questions")
for i, q in zip(where, new): print("swapped", out[i]["id"], "for", q["id"]); out[i] = build(q, ("start", "middle", "end").index(out[i]["position"]), rnd)
# Filler tools that do the same job as the right one. The first rule looked only at words of 4 letters or more
SAME_JOB = {"math_gcd": "gcd", "calculate_gcd": "gcd", "calculate_bmi": "bmi", "Events_3_FindEvents": "concert", "get_case_info": "lawsuit", "maps_shortest_path": "map_service", "maps_get_distance_duration": "map_service",
            # second look by session B
            "geodistance_find": "shortest_distance", "route_planner_calculate_route": "shortest_distance", "currency_conversion": "exchange_rate", "calculate_mutual_fund_balance": "future_value", "get_discoverer": "discovery_details",
            "calculate_displacement": "distance_traveled"}
thinned = {}
for q in out:
    if q["kind"] != "tool": continue
    right = sent_name(next(iter(q["gold"][0]))); word = SAME_JOB.get(right); mine = {sent_name(t["name"]) for t in q["function"]}
    if not word: continue
    gone = [t for t in q["tools"] if word in t["function"]["name"].lower() and t["function"]["name"] not in mine]
    if gone: q["tools"] = [t for t in q["tools"] if t not in gone]; q["n_tools"] = len(q["tools"]); thinned[q["id"]] = (right, [t["function"]["name"] for t in gone])
print("filler tools taken out:", *thinned.items(), sep="\n  ")

# 3. 70 new chains, and 30 questions with 16 codes, which are asked only if RULES.md, section 6 allows it
def fit(make):
    lo, hi = 10, 6000
    while lo < hi:
        m = (lo + hi + 1) // 2
        if ntok(make(random.Random(1), m)[0]) <= MAXTOK: lo = m
        else: hi = m - 1
    return int(lo * 0.995)
rnd = random.Random("main run, new chains"); n = fit(chains)
for i in range(70):
    p, gold, extra = chains(rnd, n); out.append(dict(id=f"chain-n{i:02d}", kind="chain", source="new", text=f"chain-n{i:02d}", prompt=p, gold=gold, **extra))
many = lambda r, m: niah_many(r, m, 16); rnd = random.Random("main run, sixteen codes"); n = fit(many)
codes = []
for i in range(30):
    p, gold, extra = many(rnd, n); codes.append(dict(id=f"code16-n{i:02d}", kind="code16", source="new", text=f"code16-n{i:02d}", prompt=p, gold=gold, max_tokens=2048, block=9, group=f"code16-n{i:02d}", **extra))

# 4. Blocks: each kind and each source is spread evenly over the four. 100 questions are asked once more for the ordinary noise, 77 and 23
for q in out: q["max_tokens"] = 1024 if q["kind"] == "chain" else 512; q["group"] = own_set(q) if q["kind"] == "tool" else q["id"]
rnd = random.Random("main run, order"); parts = {k: [q for q in out if q["source"] == k] for k in ("multiple", "live multiple", "first list", "new")}
for v in parts.values(): rnd.shuffle(v)
for v, n, start in zip(parts.values(), (36, 41, 11, 12), (0, 0, 0, 2)):
    for i, q in enumerate(v):
        q["block"] = (i + start) % BLOCKS + 1
        if i < n: q["noise"] = True
rnd.shuffle(out); out.sort(key=lambda q: q["block"])

# 5. What has to be true
ids = [q["id"] for q in out + codes]; assert len(out) == 560 and len(set(ids)) == 590 and not set(ids) & {q["id"] for q in earlier}
assert collections.Counter(q["kind"] for q in out) == {"tool": 430, "chain": 130} and collections.Counter(q["kind"] for q in out if q.get("noise")) == {"tool": 77, "chain": 23}
old = {q["id"]: q for q in first}
for q in out:
    if q["id"] in old: assert all(q[k] == old[q["id"]][k] for k in old[q["id"]] if k != "noise" and not (q["id"] in thinned and k in ("tools", "n_tools"))), q["id"]
assert sum(q["id"] in old for q in out) == 260
assert max(collections.Counter(q["group"] for q in out if q["source"] == "live multiple").values()) <= 3 and not any(b in i for b in BAD for i in ids)
texts = [q.get("prompt") or json.dumps([q["messages"], q["tools"]]) for q in out + codes]; assert len(set(texts)) == 590
names = lambda qs: {tuple(q["gold"]) for q in qs if q["kind"] == "chain"}; assert not names(out) & names(earlier) and len(names(out)) == 130
elsewhere = json.dumps([q for q in earlier + first if q["kind"].startswith("code")]); assert not any(v in elsewhere for q in codes for v in q["gold"] + q["keys"])
for q in out + codes: assert size(q) + q["max_tokens"] + 1500 <= PLACES, (q["id"], size(q))      # 1,500 for the chat form around it
with open("data/main-questions.jsonl", "w", encoding="utf-8", newline="\n") as g:
    for q in out + codes: g.write(json.dumps(q, ensure_ascii=False) + "\n")
for k in ("tool", "chain", "code16"):
    n = [size(q) for q in out + codes if q["kind"] == k]; print(k, len(n), "word pieces, largest count of the three:", min(n), "to", max(n), "middle", sorted(n)[len(n) // 2])
for b in range(1, BLOCKS + 1): print("block", b, dict(collections.Counter(q["kind"] for q in out if q["block"] == b)), dict(collections.Counter(q["source"] for q in out if q["block"] == b)), "noise", sum(bool(q.get("noise")) for q in out if q["block"] == b))
g = collections.Counter(q["group"] for q in out if q["kind"] == "tool"); print("tool calls:", len(g), "different sets of own tools, largest", max(g.values())); print("right tool stands", dict(collections.Counter(q["position"] for q in out if q["kind"] == "tool")))
print(hashlib.sha256(open("data/main-questions.jsonl", "rb").read()).hexdigest())
