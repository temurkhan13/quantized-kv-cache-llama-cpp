"""Writes models.json: size and SHA256 of each file at its fixed revision, read from Hugging Face. Stops if they differ from the plan."""
import json, urllib.request
F = {"qwen25": ("bartowski/Qwen2.5-7B-Instruct-GGUF", "8911e8a47f92bac19d6f5c64a2e2095bd2f7d031", "Qwen2.5-7B-Instruct-Q8_0.gguf", "9c6a6e6166444632"),
     "gemma": ("unsloth/gemma-4-26B-A4B-it-GGUF", "c099eb48e663fd284577b04978a94ffccb261841", "gemma-4-26B-A4B-it-UD-Q4_K_M.gguf", "f2c28b3dc4776931"),
     "qwen36": ("unsloth/Qwen3.6-35B-A3B-GGUF", "a483e9e6cbd595906af30beda3187c2663a1118c", "Qwen3.6-35B-A3B-UD-Q4_K_M.gguf", "ac0e2c1189e055fa"),
     "qwen3": ("unsloth/Qwen3-8B-GGUF", "a6adef130ffb23ddaf1a62fec9dced968c9bc482", "Qwen3-8B-Q6_K.gguf", "0eaec718fdeab0f4"),
     "tiny": ("Qwen/Qwen3-0.6B-GGUF", None, "Qwen3-0.6B-Q8_0.gguf", "9465e63a22add535")}
out = {}
for k, (repo, rev, file, start) in F.items():
    if rev is None: rev = json.load(urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}"))["sha"]
    t = json.load(urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}/tree/{rev}"))
    x = next(x for x in t if x["path"] == file); sha = x["lfs"]["oid"]; assert sha.startswith(start), (k, sha)
    out[k] = dict(repo=repo, revision=rev, file=file, bytes=x["size"], sha256=sha); print(k, x["size"], sha)
json.dump(out, open("models.json", "w"), indent=1)
