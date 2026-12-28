"""Marks one saved answer. No AI judge. Returns (right: bool, state: str).
state: ok, run error, cut off, empty, looping, no final answer, wrong form"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
from bfcl_eval.constants.enums import Language
from bfcl_eval.eval_checker.ast_eval.ast_checker import ast_checker

def looping(t):
    """The same piece of 1 to 60 signs at least 8 times in a row at the end, 80 signs or more together."""
    return bool(re.search(r"(.{1,60}?)\1{7,}\s*$", t[-600:], re.S) and len(re.search(r"(.{1,60}?)\1{7,}\s*$", t[-600:], re.S).group(0).strip()) >= 80)
squash = lambda s: re.sub(r"\s+", " ", re.sub(r"[*`\[\]]", "", s)).strip().strip("'\".").strip().lower()

def last_after(text, word):
    m = list(re.finditer(rf"{word}\s*:\s*(.*)", re.sub(r"[*`]", "", text), re.I))
    return squash(m[-1].group(1)) if m else None

def oolong(q, t):
    word = {"LABEL": "label", "COMPARISON": "answer", "USER": "user"}[q["answer_type"]]
    a = last_after(t, word)
    if a is None: a = squash(t) if len(t.strip()) <= 120 else None
    if a is None: return False, "no final answer"
    if q["answer_type"] == "LABEL": return a == squash(q["gold"]), "ok" if a in map(squash, q["options"]) else "wrong form"
    if q["answer_type"] == "USER":
        a = re.sub(r"^(user\s*(id)?\s*:?\s*)", "", a); return a == q["gold"], "ok" if re.fullmatch(r"\d+", a) else "wrong form"
    m = re.search(r"in the form 'Answer: (.*?) is \[X\] (.*?)',", q["question"]); one = squash(m.group(1)); two = squash(m.group(2))
    f = re.search(r"\b(more common|less common|same frequency)\b", a)
    if not f or len(set(re.findall(r"more common|less common|same frequency", a))) != 1: return False, "wrong form"
    said = f.group(1); before = a[:f.start()]; after = a[f.end():]
    if two.startswith("before "):                                  # "more common after the date" is the opposite of "more common before it"
        day = two[7:]; turn = {"more common": "less common", "less common": "more common"}
        if before.strip() and not re.search(rf"(?<!\w){re.escape(one)}(?!\w)", before): return False, "wrong form"
        # the side behind "than" or "compared to" is the other side. It is taken out first, then we look for the side the claim is about
        THAN = r"\b(?:than|compared (?:to|with)|relative to|versus|vs\.?)\s[^,;]{0,40}?\b(before|after)\b"
        other = re.search(THAN, a); cut = lambda s: re.sub(THAN, " ", s); side = lambda s: (re.search(r"\b(before|after)\b", s) or [None])[0]
        about = side(cut(after)) or side(cut(before)) or ({"before": "after", "after": "before"}[other.group(1)] if other else "before")
        if about == "after": said = turn.get(said, said)
        return said in q["gold"], "ok"
    # turned round on purpose or by accident ("B is less common than A"): the same claim, so it is turned back
    # word borders, because one label can sit inside the other ("incorrect", "correct")
    has = lambda x, s: re.search(rf"(?<!\w){re.escape(x)}(?!\w)", s) is not None
    if has(two, before) and has(one, after) and not has(one, before): said = {"more common": "less common", "less common": "more common"}.get(said, said)
    elif before.strip() and not has(one, before): return False, "wrong form"
    return said in q["gold"], "ok"

UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
def code(q, t):
    found = set(re.findall(UUID, t.lower())) - {q["key"]}
    return found == {q["gold"][0]}, "ok" if found else "no final answer"
def codes(q, t):
    """All codes that were asked for, and no other. The names from the question may be repeated."""
    found = set(re.findall(UUID, t.lower())) - set(q["keys"])
    return found == set(q["gold"]), "ok" if found else "no final answer"
def chain(q, t):
    # Right if one of these names exactly the five: the whole answer, the part after the last colon, or the last line that lists
    # three names or more (or its part after its last colon) when no wrong name comes after it. So remarks after the list do no harm.
    names = set(q["names"]); f = lambda s: {w for w in re.findall(r"\b[A-Z]{5}\b", s) if w in names}
    gold = set(q["gold"]); tail = f(t.rsplit(":", 1)[-1]); L = t.split("\n"); listed = False
    for i in range(len(L) - 1, -1, -1):
        part = max(f(L[i].rsplit(":", 1)[-1]), f(L[i]), key=lambda s: (s == gold, len(s)))
        if len(part) >= 3: listed = part == gold and not f("\n".join(L[i + 1:])) - gold; break
    return f(t) == gold or tail == gold or listed, "ok" if f(t) else "no final answer"
def gsm(q, t):
    t = t.split("\nQuestion:")[0]                                  # a model that runs on and makes up the next problem
    m = re.findall(r"####\s*\$?\s*(-?[\d,]*\.?\d+)", t) or re.findall(r"-?\d[\d,]*\.?\d*", t)
    if not m: return False, "no final answer"
    try: return abs(float(m[-1].replace(",", "")) - float(q["gold"])) < 1e-6, "ok"
    except ValueError: return False, "wrong form"
def tool(q, calls):
    if not calls: return False, "no final answer"
    try: out = [{c["function"]["name"]: json.loads(c["function"]["arguments"] or "{}")} for c in calls]
    except (ValueError, KeyError, TypeError): return False, "wrong form"
    if any(not isinstance(v, dict) for o in out for v in o.values()): return False, "wrong form"
    try: return bool(ast_checker(q["function"], out, q["gold"], Language.PYTHON, "multiple", "kvstudy")["valid"]), "ok"
    except Exception as e: return False, "checker error " + type(e).__name__      # listed one by one in the summary, never hidden

def mark(q, a):
    """a: a saved answer with text, tool_calls, finish"""
    t = a.get("text") or ""; calls = a.get("tool_calls") or []
    if a.get("finish") == "error": return False, "run error"        # our fault, not the model's: no verdict until it is asked again
    if a.get("finish") == "unparsed": return False, "wrong form"    # a tool call so badly formed that llama.cpp gives error 500
    if not t.strip() and not calls: return False, "empty"
    if looping(t): return False, "looping"
    if a.get("finish") == "length": return False, "cut off"
    return tool(q, calls) if q["kind"] in ("tool", "smalltool", "cuttool") else {"oolong": oolong, "code": code, "code4": codes, "code8": codes, "code16": codes, "chain": chain, "gsm": gsm}[q["kind"]](q, t)
