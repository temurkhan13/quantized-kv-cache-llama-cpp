"""Four short questions for the check without a graphics card. Not from the trial or the main sets' chosen questions: written by us."""
import json
T = lambda n, d, p: {"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": p, "required": list(p)}}}
tools = [T("weather_get", "Current weather in a city.", {"city": {"type": "string", "description": "Name of the city"}}),
         T("math_add", "Adds two whole numbers.", {"a": {"type": "integer", "description": "First number"}, "b": {"type": "integer", "description": "Second number"}})]
own = [{"name": "weather.get", "parameters": {"type": "dict", "properties": {"city": {"type": "string"}}, "required": ["city"]}},
       {"name": "math.add", "parameters": {"type": "dict", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}}, "required": ["a", "b"]}}]
Q = [dict(id="gsm-s1", kind="gsm", prompt="Tom has 3 apples and buys 4 more. How many apples has Tom? End with a line \"#### \" and the number.", gold="7"),
     dict(id="gsm-s2", kind="gsm", prompt="A box holds 6 eggs. How many eggs are in 5 boxes? End with a line \"#### \" and the number.", gold="30"),
     dict(id="tool-s1", kind="smalltool", messages=[{"role": "user", "content": "What is the weather in Paris?"}], tools=tools, function=[own[0]], gold=[{"weather.get": {"city": ["Paris"]}}]),
     dict(id="tool-s2", kind="smalltool", messages=[{"role": "user", "content": "Use the tool to add 12 and 30."}], tools=tools, function=[own[1]], gold=[{"math.add": {"a": [12], "b": [30]}}])]
# the same tool questions, cut off in the middle of the call: what does the server send then?
Q += [dict(Q[k], id=f"cut-{Q[k]['id']}-{n}", kind="cuttool", max_tokens=n) for k in (2, 3) for n in (4, 8, 12, 16)]
open("data/smoke-questions.jsonl", "w", encoding="utf-8", newline="\n").write("\n".join(map(json.dumps, Q)) + "\n")
