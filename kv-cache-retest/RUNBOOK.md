> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Steps for the retest

`M=modal; P=python; export PYTHONUTF8=1`

1. `sha256sum -c HASHES.txt --quiet`, `$M app list` (nothing runs), `$M billing summary`. Write all of it into RUNLOG.md.
2. **First the check without a card:** `$M run --detach kvapp.py::smoke > out/run-smoke-1.txt`. It runs both test files and a tiny model through the same lines. Go on only if both tests say "0 marked wrong" and "0 failed", and the memory lines are there. About 1 to 2 cents.
3. `$M run --detach kvapp.py::trial --job gemma > out/run-gemma-1.txt`, in the background, with an own wake job after 960 seconds.
4. App list, billing, `$P fetch.py`, `py -3 summary.py --billed <new cost only>`. If the check and Gemma together cost over 0.50 dollars: stop and tell the coordinating session, because the second job can cost up to 0.47.
5. The same with `--job qwen36`.
6. Read by hand: all counting answers marked "wrong form", all answers about a date, and every wrong answer with codes.
7. Report to the coordinating session: the rows of RULES.md, the cost, the numbers for the main run.

| Limit | Gemma | Qwen 3.6 |
|---|---|---|
| Last question | 60 seconds before the job's limit | the same |
| Job's own limit | 780 seconds | 660 seconds |
| Hard end | one minute later | the same |
| Modal's own limit | 900 seconds | 900 seconds |

**Cost** at 2.36 dollars an hour: about 0.65 to 0.90 [G]. Both limits together: 0.94 [C]. With the extra minute each, which only counts if a job hangs: 1.02 [C]. That is why step 4 looks at the bill first. With it, all together stays under 1 dollar.

No Volume, no key, no web address, no large files stored, nothing kept warm. To stop a machine: `$M app list`, then `$M app stop -y <its id>`.
