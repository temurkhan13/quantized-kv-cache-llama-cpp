# What is not in this package

| What | Why |
|---|---|
| The texts of the counting questions, and the answers to them, from both trials | The texts come from [Oolong-synth](https://huggingface.co/datasets/oolongbench/oolong-synth), which is built from other public data sets. Some lines hold e-mail addresses that look real. Some answers repeat lines from those texts. The marks are in `trial_marks.csv`, so the 26 of 59 for Gemma can be seen there, but not marked again from this package |
| The first list of questions for the main run | It holds counting questions too, and it was never used in that form. The tool calls and chains that were kept from it are in `kv-cache-main/data/main-questions.jsonl` |
| `data/smoke-questions.jsonl` of both trials | Short questions for a check without a graphics card. One kind in them comes from Oolong-synth too |
| `sources/`, the downloaded question sets | `kv-cache-compression/00_fetch_sources.sh` gets the same versions again |
| `RUNLOG.md` and the job logs, `out/run-*.txt` | They show the account at Modal and its bill. The times of the blocks and what went wrong are in `CHANGES.md` |
| The logs of the marking tests, `out/test-marking*.txt` | The same reason. The tests themselves are here: `test_mark2.py`, `test_repaired.py`, `testapp.py` |
| `CHECKED-BY.md`, `CHECKS.md`, `READY.md` | Working notes between the Claude sessions. What they changed is in the rules and in `CHANGES.md` |
| `out/both.py` and other throwaway scripts | They were used once while looking for the marking fault, and don't run with the final `mark2.py` |
| Earlier reading lists and earlier copies of the answers | The final ones hold all of it |
| The model files | They are on Hugging Face. `models.json` has the exact versions and checksums |
| `chain.sh` | It starts one block after the other on my own computer. `RUNBOOK.md` has the same steps |

If you need one of these to check something, ask and I will say what I can share.
