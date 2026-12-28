"""Looks for tool questions that can't be fair: a right answer that the tool's own form forbids, or a second tool that does the same job.
Reads only. Usage: py -3 check_questions.py"""
import json, re
from tools import sent_name
def fits(v, p):
    """Does the value fit the form? '' means 'may be left out'."""
    if v == "" : return True
    t = str(p.get("type", "")).lower(); ok = {"string": str, "integer": int, "float": (int, float), "number": (int, float), "boolean": bool, "bool": bool, "array": list, "list": list, "tuple": list, "dict": dict, "object": dict}.get(t, object)
    if isinstance(v, bool) and t not in ("boolean", "bool", "any", ""): return False
    if not isinstance(v, ok): return False
    e = p.get("enum"); return e is None or (v in e if not isinstance(v, list) else all(x in e for x in v))
three = lambda n: {w.lower().rstrip("s") for w in re.findall(r"[A-Z]?[a-z]+|[A-Z]{2,}(?![a-z])|[A-Z]+", n) if len(w) >= 3} - {"calculate", "find", "search", "create", "retrieve", "fetch", "check", "info", "information", "detail", "data", "list", "function", "function_name", "with", "from", "generate", "estimate", "analyze", "compute", "get", "math", "for", "and", "the", "geometry", "event", "set", "add", "new"}
text = lambda s: {w for w in re.findall(r"[a-z]{4,}", s.lower())} - {"this", "that", "with", "from", "given", "based", "using", "provided", "specific", "specified", "which", "their", "function", "returns", "return"}
def form_faults(q):
    """Right answers that the tool's own form forbids."""
    (name, args), = q["gold"][0].items(); P = next(f for f in q["function"] if f["name"] == name)["parameters"]["properties"]
    return [(q["id"], k, v, {a: P.get(k, {}).get(a) for a in ("type", "enum")}) for k, v in args.items() if not any(k in P and fits(x, P[k]) for x in v)]
def twins(q):
    """Filler tools with a word of 3 letters or more in common with the right tool, or with nearly the same description. Many are harmless: to be read by hand."""
    name = next(iter(q["gold"][0])); own = next(f for f in q["function"] if f["name"] == name); mine = {sent_name(f["name"]) for f in q["function"]}; d = text(own["description"])
    for t in q["tools"]:
        f = t["function"]; e = text(f["description"]); alike = len(d & e) / max(1, len(d | e)); same = three(name) & three(f["name"]) - {"api", "top", "run", "law"}
        if f["name"] not in mine and (same or alike >= 0.45): yield q["id"], name, f["name"], round(alike, 2), sorted(same)
if __name__ == "__main__":
    Q = [q for q in map(json.loads, open("data/main-questions.jsonl", encoding="utf-8")) if q["kind"] == "tool"]
    a = [x for q in Q for x in form_faults(q)]; print("the form forbids the right answer:", len(a)); [print("  ", x) for x in a]
    b = [x for q in Q for x in twins(q)]; print("filler tools that look like the right one, to be read by hand:", len(b)); [print("  ", x) for x in b]
