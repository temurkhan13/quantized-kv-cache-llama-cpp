"""Median reading and writing speed by model, cache size and kind. Reads the newest saved answers. Runs nothing."""
import json,glob,statistics as st,collections
R=[json.loads(l) for l in open(sorted(glob.glob("out/answers-*.jsonl"))[-1],encoding="utf-8")]
print(collections.Counter((r["key"].split("|")[0].rsplit("-",1)[0],r["key"].split("|")[1]) for r in R))
D=collections.defaultdict(list); P=collections.defaultdict(list)
for r in R:
    v=r["value"]; m,s,q=r["key"].split("|")[:3]; m=m.rsplit("-",1)[0]
    if v.get("finish")=="error" or not v.get("write_ms"): continue
    c=(m,"chain" if "chain" in q else "tool",s)
    if v["wrote"]>=30: D[c].append(1000*v["wrote"]/v["write_ms"])
    if v["read"]>5000: P[c].append((1000*v["read"]/v["read_ms"],v["read"]))
for c in sorted(D): print(c,len(D[c]),"writes a second",round(st.median(D[c])),"| reads a second",round(st.median(x[0] for x in P[c])) if P[c] else None,"| word pieces read",(round(st.median(x[1] for x in P[c])),min(x[1] for x in P[c]),max(x[1] for x in P[c])) if P[c] else None)
