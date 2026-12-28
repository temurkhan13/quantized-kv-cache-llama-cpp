# Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.
"""The repaired rule for chains, 27 December 2026. mark.py stays as it is, this file only makes its rule for chains stricter. Reason and decision: MARKING-FAULT.md and RULES-EXTRA.md.
Old: right if the whole answer, the part after the last colon, or the last line with three names or more names exactly the five.
New: the same, but a name counts there only if it is given as an answer. A name that only explains another one doesn't: in brackets, or behind =, an arrow, via, through, from and the like.
It can only turn right into wrong, never wrong into right."""
import re
import mark as M
old = M.chain; W = r"\b[A-Z]{5}\b"
EXPLAINS = re.compile(r"=|→|->|⇒|\b(?:via|through|from|gets?|because|since|references|value of|same as|same value as|traces?|starts? at)\b", re.I)
def answered(part, names):
    """The names a piece of text gives as its answer: line by line, without brackets, up to the first sign of an explanation that follows a name."""
    out = set()
    for l in part.split("\n"):
        while re.search(r"\([^()]*\)", l): l = re.sub(r"\([^()]*\)", " ", l)
        l = l.split("(")[0] if re.search(W, l.split("(")[0]) else l
        one = next((m for m in re.finditer(W, l) if m.group() in names), None)
        if one: cut = EXPLAINS.search(l, one.end()); out |= {w for w in re.findall(W, l[:cut.start()] if cut else l) if w in names}
    return out
def way(q, t):
    """How an answer that the old rule takes for right gives its names: 'colon', 'line', 'whole', or 'explained' if the five are never given as the answer. None: wrong by the old rule too."""
    if not old(q, t)[0]: return None
    names, gold = set(q["names"]), set(q["gold"]); f = lambda s: {w for w in re.findall(W, s) if w in names}
    tail = t.rsplit(":", 1)[-1]
    if answered(tail, names) == gold: return "colon"
    L = t.split("\n")
    for i in range(len(L) - 1, -1, -1):
        both = (L[i].rsplit(":", 1)[-1], L[i])
        if len(max(map(f, both), key=len)) >= 3:
            if any(answered(s, names) == gold for s in both) and not f("\n".join(L[i + 1:])) - gold: return "line"
            break
    if f(t) == gold and answered(t, names) == gold:
        last = next(a for a in (answered(l, names) for l in reversed(L)) if a)
        if len(last) < 2 or last == gold: return "whole"            # names one by one. If the last line sums up fewer than five, that is the answer
    return "explained"
def chain(q, t):
    ok, state = old(q, t); return ok and way(q, t) != "explained", state
def use(new=True): M.chain = chain if new else old
SEP = re.compile(r"(?:VAR|and|\\text|[\s`*_,;|&{}$\\.-])*"); NOT = re.compile(r"\b(?:not|so|therefore|thus|hence|only|except)\b|n't\b", re.I)
CHAINHEAD = re.compile(r"^[\s#*_>-]*(?:(?:the|full|complete|assignment)\s+)*(?:chain|path|trace|order|sequence|explanation|reasoning)\b", re.I); SHORT = re.compile(r"\b(?:final|answer|conclusion)\b", re.I)
def list_line(l, names, gold):
    """Names exactly the five, and nothing but separators stands between them."""
    m = [x for x in re.finditer(W, l) if x.group() in names]
    return {x.group() for x in m} == gold and all(SEP.fullmatch(l[a.end():b.start()]) for a, b in zip(m, m[1:]))
def doubtful(q, a):
    """What has to be read by hand, after session B's three checks: 'differ' (the two rules differ), 'unclean' (both say right, but the end isn't a clean list) or
    'maybe right' (wrong by the rule, but exactly the five stand together somewhere as an ending or a list). Else None."""
    t = a.get("text") or ""
    if q["kind"] != "chain" or a.get("finish") != "stop" or not t.strip() or M.looping(t): return None
    names, gold = set(q["names"]), set(q["gold"]); f = lambda s: {w for w in re.findall(W, s) if w in names}; L = t.split("\n"); full = [l for l in L if l.strip()]
    if old(q, t)[0] != chain(q, t)[0]: return "differ"
    if not old(q, t)[0]:
        ends = [f("\n".join(L[i:])) for i in range(len(L))] + [f(p) for p in re.split(r"(?im)^.*(?:final|conclusion|summary|answer|result).*$", t)[1:]]
        five = any(all(len(f(l)) == 1 for l in full[i:i + 5]) and f("\n".join(full[i:i + 5])) == gold for i in range(len(full) - 4))
        G = [answered(l, names) for l in full]; remarks = gold in G or any(all(len(x) == 1 for x in G[i:i + 5]) and set().union(*G[i:i + 5]) == gold for i in range(len(G) - 4))
        return "maybe right" if gold in ends or five or remarks or any(list_line(l, names, gold) for l in L) else None
    N = [i for i, x in enumerate(L) if f(x)]; run = [N[-1]]
    for i in reversed(N[:-1]):
        if any(x.strip() for x in L[i + 1:run[0]]): break
        run.insert(0, i)
    if list_line(L[N[-1]], names, gold): run = [N[-1]]
    elif not (len(run) == 5 and all(len(f(L[i])) == 1 for i in run) and f("\n".join(L[i] for i in run)) == gold): return "unclean"
    above = next((L[i] for i in range(run[0] - 1, -1, -1) if L[i].strip()), "")       # a shorter answer somewhere, or the list at the end is headed as the way: read it
    short = any(SHORT.search(l) and 0 < len(f(l) & gold) < 5 for l in L)
    return "unclean" if short or any(CHAINHEAD.search(x) for x in [above] + [L[i] for i in run]) or any(NOT.search(L[i]) for i in run) else None
