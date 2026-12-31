# What a smaller KV cache in llama.cpp saves, and what it costs

A test by Temur Khan, December 2026. I ran Qwen3 8B, Gemma 4 26B and Qwen 3.6 35B with the KV cache at 16, 8 and 4 bits, and measured the VRAM and the right answers on 560 questions.

[Read the write-up](https://temhan.dev/posts/quantized-kv-cache-llama-cpp/) · [Browse the results on Hugging Face](https://huggingface.co/datasets/temurkhan13/quantized-kv-cache-llama-cpp)

**Qwen3 8B saves the most VRAM. At 4 bits, 560 questions couldn't settle if it loses right answers.**

![Total VRAM saved, and the change in accuracy in percentage points](chart.png)

| Model | Total VRAM saved with 32,768 tokens of context, 8 / 4 bits | Right of 560 at 16 / 8 / 4 bits | Loss of 5 points or more at 8 bits | At 4 bits |
|---|---|---|---|---|
| Qwen3 8B | 19% / 29% | 405 / 398 / 393 | ruled out | **not clear** |
| Gemma 4 26B | 2% / 3% | 484 / 492 / 487 | ruled out | ruled out |
| Qwen 3.6 35B | 1% / 2% | 493 / 498 / 503 | ruled out | ruled out |

A point is a percentage point, one right answer in 100 questions.

## Read this before you quote it

- **"Ruled out" does not mean free.** A loss smaller than 5 points is still possible.
- **"Not clear" does not mean broken.** The likely range for Qwen3 8B at 4 bits goes from 6.2 points lost to 1.9 won, so 560 questions are too few to decide.
- **I couldn't tell if the higher scores were more than chance.** Gemma and Qwen 3.6 got more answers right with a smaller cache, but zero is inside every range.
- **The 130 chain questions alone can only show very large losses.** The other 430 are tool calls, and they carry most of the result.
- **A second, smaller test calls 4 bits "not free" on Gemma.** It uses [Held Out Lab](https://heldoutlab.substack.com/p/i-tested-the-q8_0-kv-cache-is-free)'s 96 questions and their rule. The verdict rests on 4 questions at one text length, and over all 96 questions the result is open. Their rule says "not free" by chance up to about 1 time in 10 for each cache size, if 15% of the answers change by chance.
- **The texts had about 14,000 to 31,000 tokens.** The second test on Gemma goes up to about 54,500. Nothing here covers longer ones.
- **One set-up:** one type of card (NVIDIA L40S), llama.cpp b13368, one user at a time, thinking off, temperature 0, and one file per model, each quantized itself. The second test on Gemma ran at temperature 1.0, as Held Out Lab did.
- **Don't carry this over to other models.** Qwen2.5 7B fell from 88 to 0 right answers of 100 at 4 bits.
- **I repaired the marking after I had seen the scores of the first model.** All six verdicts are the same with and without the repair.
- **Claude did the work, not a person.** I ran this study with Claude Code. One session wrote the scripts and ran the tests, a second checked them, and a third made decisions on the way.

`CHANGES.md` lists every place where the work left its rules.

## Start here

| File | What it is |
|---|---|
| `kv-cache-main/RESULTS.md` | The main results, with every limit |
| `kv-cache-main/RULES.md`, `RULES-EXTRA.md` | The rules, fixed before the first answer, and what was added later |
| `kv-cache-main/MARKING-FAULT.md` | The fault in the marking, and its repair |
| `kv-cache-heldout/RULES.md`, `out/results-heldout.txt` | Held Out Lab's test on my card |
| `kv-cache-compression/`, `kv-cache-retest/` | The first and the second trial, before the main run |
| `CHANGES.md` | What changed or went wrong |
| `NOT-HERE.md` | What is missing, and why |
| `CREDITS.md` | Where the questions come from, and the licences |

Some words in these files need explaining:

- "Squeezed" is quantized, "memory cache" is the KV cache, and "word pieces" are tokens.
- `f16`, `q8` and `q4` are the cache at 16, 8 and 4 bits. `noise` is 16 bits again, with another batch size.
- "Safe to 5 points" is what the write-up calls "loss of 5 points or more ruled out".
- `qwen3` is Qwen3 8B, `gemma` is Gemma 4 26B, `qwen36` is Qwen 3.6 35B. `control` is Qwen2.5 7B, in the first trial only.
- "Retest" is the second trial. `smoke` is a check with a tiny model, without a graphics card.
- "Session A" wrote the scripts and ran the tests, "session B" checked them. "The coordinating session" is the third one. All three are Claude. "The author" is me.

## The data

| File | What it holds |
|---|---|
| `kv-cache-main/data/main-questions.jsonl` | The 560 questions with their full texts, and 30 more (`code16`) that were never asked |
| `kv-cache-main/out/answers-20261227-182925.jsonl` | Every answer of the main run |
| `kv-cache-main/out/doubt-*` | The 57 unclear answers, with the marks of both readers and the key |
| `kv-cache-main/out/notes-20261227-182925.jsonl` | The start logs of llama.cpp. Most memory figures come from here. Those of Gemma and Qwen 3.6 at 8,192 and 262,144 tokens come from the notes in `kv-cache-retest/out/` |
| `kv-cache-heldout/data/`, `out/` | The same for the second test on Gemma |
| `trial_marks.csv` | The marks of every question in both trials |

## Check it yourself

```
python reproduce.py
```

This marks the saved answers again and compares the results with the saved ones. I ran it with Python 3.12. Nothing has to be installed, and no model runs. The workflow in `.github/workflows` does the same on GitHub's own machine.

To ask a model again, look at `RUNBOOK.md` in each folder. The scripts run on [Modal](https://modal.com) with an L40S. The exact model files and their checksums are in `models.json`, and `kvapp.py` names the llama.cpp build.

`MANIFEST.tsv` lists every file with its SHA256. Files marked "edited copy" had names of sessions, computer paths or account details changed, and each says so in its first line. `HASHES.txt` in each folder was written before the run. For an edited file, compare it with the last column of `MANIFEST.tsv`.

## Licence

My text, scripts and results are CC BY 4.0. The borrowed questions and programs keep their own licences. See `CREDITS.md`.

Found a mistake? Please open an issue.
