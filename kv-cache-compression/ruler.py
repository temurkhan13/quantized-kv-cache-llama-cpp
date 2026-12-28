"""Texts in the wording of NVIDIA's RULER (Apache 2.0, commit db43f92ff634bbce1c33d1fb15858aec4bba509a).
Two changes: the answer beginnings are left out, because we use the chat form, and variable tracking has 4 chains of 5 names
instead of 1. With one chain every name in the text is a right answer, so nothing has to be followed."""
import random, string, uuid
CHAINS, HOPS = 4, 4
def niah(r, n):
    u = lambda: str(uuid.UUID(int=r.getrandbits(128), version=4))
    line = "One of the special magic uuids for {} is: {}."
    key, val = u(), u()
    s = [line.format(u(), u()) for _ in range(n)]; at = r.randrange(n + 1); s.insert(at, line.format(key, val))
    p = ("A special magic uuid is hidden within the following text. Make sure to memorize it. I will quiz you about the uuid afterwards.\n"
         + "\n".join(s) + f"\nWhat is the special magic uuid for {key} mentioned in the provided text?")
    return p, [val], {"key": key, "depth": round(at / (n + 1), 3)}
def chains(r, n):
    noise = "The grass is green. The sky is blue. The sun is yellow. Here we go. There and back again."
    names = []
    while len(names) < CHAINS * (HOPS + 1):
        v = "".join(r.choices(string.ascii_uppercase, k=5))
        if v not in names: names.append(v)
    vals = [str(v) for v in r.sample(range(10000, 99999), CHAINS)]
    s = [noise] * n; groups = [names[i * (HOPS + 1):(i + 1) * (HOPS + 1)] for i in range(CHAINS)]
    for g, v in zip(groups, vals):
        c = [f"VAR {g[0]} = {v}"] + [f"VAR {g[j + 1]} = VAR {g[j]}" for j in range(HOPS)]
        for j, p in enumerate(sorted(r.sample(range(len(s)), len(c)))): s.insert(p + j, c[j])
    p = ("Memorize and track the chain(s) of variable assignment hidden in the following text.\n\n" + "\n".join(s)
         + f"\nQuestion: Find all variables that are assigned the value {vals[0]} in the text above.")
    return p, groups[0], {"names": names}
