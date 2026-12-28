> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Steps

`export PYTHONUTF8=1; M=modal; P=python`

1. Only after the main run has ended and the coordinating session has passed on the author's yes. `sha256sum -c HASHES.txt --quiet`, `$M app list` shows nothing running, `$M billing summary` written into RUNLOG.md. The main run and 2.50 more have to stay under 20 dollars.
2. `$M run --detach kvapp.py::heldout > out/run-heldout-1.txt 2>&1`, in the background, with an own wake job after 3,720 seconds.
3. App list, billing, `$P fetch.py`, `py -3 summary.py --billed <new cost only>`.
4. Look first at "same number of word pieces read as theirs", "whole texts read" and "Lost by our own fault".
5. A second attempt (`--attempt 2`) only if answers are missing and both limits still hold.
6. Read by hand: every answer without an answer line, and every one that was cut off.

| Limit | Seconds | Dollars |
|---|---|---|
| Last question | 3,530 | |
| The job's own limit | 3,600 | 2.36 |
| Hard end | 3,660 | 2.40 |
| Modal's own limit | 3,720 | 2.44 |

One machine, no second try by itself, nothing kept warm, no large files stored. To stop: `$M app list`, then `$M app stop -y <its id>`.
