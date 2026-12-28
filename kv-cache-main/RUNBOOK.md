> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Steps for the main run

`export PYTHONUTF8=1; M=modal; P=python`

**Before:** The author's yes. `sha256sum -c HASHES.txt --quiet`. `$M app list` shows nothing running. `$M billing summary` is the start figure, written into RUNLOG.md.

**For each block,** in this order: qwen3-1 to qwen3-4, gemma-1 to gemma-4, qwen36-1 to qwen36-4.

1. `$M run --detach kvapp.py::block --job qwen3-1 > out/run-qwen3-1.txt 2>&1`, in the background, with an own wake job at its hard end.
2. When it has ended: `$M app list`, `$M billing summary`, `$P fetch.py`, `py -3 summary.py --start <first figure> --billed <now>`.
3. Look at: the block's own end note says "finished", the lines under Faults, the lines under Money. The next block only if it says "MAY START".
4. "time limit" or lost answers: the same command with `--attempt 2`. At most one second attempt for a block, then ask the coordinating session.
5. **After qwen3-1:** read the line "Section 4" first. If it says no more chains, the next blocks are qwen3-2-tools, qwen3-3-tools, qwen3-4-tools.
6. After each model: `summary.py --hand`, read the list, then open the key file.

| Block | Expected | Own limit | Hard end | Dollars at the hard end |
|---|---|---|---|---|
| Qwen3 8B | 55 minutes | 4,200 s | 4,260 s | 2.79 |
| Qwen3 8B, tool calls only | 18 minutes | 1,500 s | 1,560 s | 1.02 |
| Gemma, Qwen 3.6 | 26 minutes | 2,200 s | 2,260 s | 1.48 |

Modal's own limit is 4,800 seconds. One machine at a time, no second try by itself, nothing kept warm, no large files stored.

**To stop a machine:** `$M app list`, then `$M app stop -y <its id>`.

**The answers** stay in a small store at Modal for 7 days and are copied here after every block.
