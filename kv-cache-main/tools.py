"""BFCL's tool descriptions in the form a llama.cpp server reads."""
import re
TYPES = {"dict": "object", "float": "number", "tuple": "array", "any": "string", "bool": "boolean", "list": "array"}   # as in BFCL's GORILLA_TO_OPENAPI
GENERAL = {"calculate", "find", "search", "create", "retrieve", "fetch", "check", "info", "information", "details", "data", "list", "function", "function_name", "with", "from", "generate", "estimate", "analyze", "compute"}
sent_name = lambda n: n.replace(".", "_")
words = lambda n: {w.lower().rstrip("s") for w in re.findall(r"[A-Z]?[a-z]+|[A-Z]+", n) if len(w) >= 4} - GENERAL
def conv(s):
    if isinstance(s, dict):
        o = {}
        for k, v in s.items():
            if k == "type" and isinstance(v, str): o[k] = TYPES.get(v, v)
            elif k == "optional": continue
            elif k == "properties": o[k] = {p: conv(d) for p, d in v.items()}
            else: o[k] = conv(v)
        return o
    return [conv(x) for x in s] if isinstance(s, list) else s
def openai_tool(t):
    return {"type": "function", "function": {"name": sent_name(t["name"]), "description": t["description"], "parameters": conv(t["parameters"])}}
