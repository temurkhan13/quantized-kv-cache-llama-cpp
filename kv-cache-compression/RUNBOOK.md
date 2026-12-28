> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Runbook: memory cache trial on Modal

Nothing here has been started. **No graphics card before the coordinating session's start.** All commands run in this folder, in Git Bash.

```
export PYTHONUTF8=1
M=modal
P=python
```

## What runs

| | |
|---|---|
| Program | llama.cpp b13368, commit `7b923e60af99239b876f33c192b736623ab573cf`, the same as v1.2.0. The ready package for CUDA 13.5, both files with SHA256 in `kvapp.py` |
| Models | Repository, revision, size and SHA256 of all files in `models.json`, read from Hugging Face on 27 December and equal to the plan |
| Questions | `data/trial-questions.jsonl`, 160, made by `02_make_trial_questions.py` with seed 20261227 |
| Server settings | `-ctk X -ctv X -c 36864 -np 1 -b 2048 -ub 512 -fa on -ngl 99 --cache-ram 0 --fit off --jinja --reasoning off --no-cache-prompt --ctx-checkpoints 0 --load-mode none --seed 1`, X is `f16`, `q8_0` or `q4_0` |
| Each question | Temperature 0, seed 1, at most 512 word pieces, thinking off, one at a time |

| Job | Model | Questions | Own limit | Expected [G] |
|---|---|---|---|---|
| control | Qwen2.5 7B | 100 maths at each of three sizes, 20 again. If no collapse, 100 more | 25 min | 13 to 16 min |
| gemma | Gemma 4 26B | 60 unsqueezed, 20 at 8 bit, 20 at 4 bit | 30 min | 14 to 17 min |
| qwen36 | Qwen 3.6 35B | the same | 30 min | 15 to 18 min |
| qwen3 | Qwen3 8B | 12 unsqueezed, 12 at 4 bit | 15 min | 4 to 6 min |

## The seven things the coordinating session asked for

1. **How the model gets there without a stored volume.** The machine downloads the file from its public Hugging Face page to its own disk, in 8 pieces, and checks the SHA256. No key. The disk goes away with the machine. The app has no volume. The program package (about 0.7 GB) is part of the image, the model never is.
2. **How every answer leaves at once.** After each question the answer goes into a Modal Dict, a small store for short texts, before the next question is asked. All answers of the trial together are a few MB. Each entry goes by itself after 7 days without use. `fetch.py` copies them to `out/` on this PC. If a run breaks off, the next one asks only what is missing.
3. **The hard time limit.** Four layers. Each job asks nothing new in the last minute before its own limit. One minute after the limit a clock inside the program ends the whole machine, also in the middle of a download or a question. Both keep running if Modal interrupts the machine and starts it again. Modal ends any start after 32 minutes.
4. **Nothing stays warm.** No machine is kept ready, at most 1 runs, each machine is used one time, and an empty one goes after 2 seconds. Nothing is deployed, there is no web address, and there is no second try.
5. **The full price per hour.** L40S 1.99 + 2 processor cores 0.095 + 24 GiB memory 0.192 = **2.28 dollars**. Memory may grow to 40 GiB, then 2.40.
6. **The price of the trial.** Expected about 50 minutes, about 1.90 dollars [G]. If every job ran to its hard end, 104 minutes: 4.17 dollars at the highest memory price [C]. If our own clock failed too, Modal's limit would allow 128 minutes, 5.13 dollars. The plan has 3.91.
7. **The check without a graphics card.** See step 1.

## Steps

**0. Before the start**
```
sha256sum -c HASHES.txt
$M billing summary
$M app list
```
Then read again: the discussions of the two large models, [31213](https://github.com/ggml-org/llama.cpp/issues/31213) and [35241](https://github.com/ggml-org/llama.cpp/issues/35241). If a model file or one of these changed, stop and tell the coordinating session.

**1. The check without a graphics card.** Done on 27 December, see CHECKS.md. Again after every change of a script, because the test scripts run there and not on this PC. A new start of the same check needs a new `--attempt`
```
$M run --detach kvapp.py::smoke --job smoke --attempt 6
$P fetch.py
```
4 processor cores, 4 GiB, limit 11 minutes: up to 3 for the test scripts, up to 8 for the job. A tiny model (0.6 GB) answers 4 short questions at each size. Full price 0.22 dollars an hour, so at most 0.07 [C]. The first build of the image and all checks together showed 0.01 dollars. It shows that the image builds, the program starts and knows every setting, the cache really has the planned type, answers arrive one by one, and nothing is left running. A second start asks nothing. The job `smoke2` was used for hanging up in the middle.

**2. The trial, after the coordinating session's start.** One job after the other, never two at once. Each runs in the background here, with a wake job of its own set at the job's limit.
```
$M run --detach kvapp.py::trial --job control
$M app list; $M billing summary; $P fetch.py; py -3 summary.py --billed <the metered cost just read>
```
The reading of the bill can come some minutes late. If it has not moved, read it again after 10 minutes. Look at the control first. If this PC loses the connection, the job goes on by itself, and `fetch.py` gets the answers later. Only if no row says STOP:
```
$M run --detach kvapp.py::trial --job gemma
$M run --detach kvapp.py::trial --job qwen36
$M run --detach kvapp.py::trial --job qwen3
```
After each job: the same four commands as after the control. Before each job: used so far plus the full limit of the next job must stay under 5 dollars.

**3. If a job breaks off:** `fetch.py` first, then read the notes. A repeat needs `--attempt 2`, which sets the clock back. Never more than 2 attempts without telling the coordinating session.

Two guards in the program: if the same job is already running on another machine, a new start asks nothing and ends (it looks for a sign of life that moves). If the questions, the model or the settings were changed since the first start, it asks nothing either. Then the job needs a new name.

Modal starts a machine that crashed again by itself, even with "no second try". The kept clock ends that chain: after the limit a new start asks nothing.

**4. To stop a machine at once:** `$M app list`, then `$M app stop -y <its id>`. Only an app with the name kv-cache-study.

**5. After the trial:** all rows of `summary.py` into RESULTS-TRIAL.md, 20 answers read by hand against their marks, the corrected hours for the main run, report to the coordinating session. The main run needs its own start, and a store with a new name.

## What is saved where

| What | Where |
|---|---|
| Every answer: text, tool calls, how it ended, word pieces read and written, times | Modal Dict `kv-cache-trial`, then `out/answers-<time>.jsonl` |
| Card, program version, model checksum, start command, start log with the cache sizes, chat form, memory used | the same Dict, then `out/notes-<time>.jsonl` |
| Sources of the questions | `sources/`, plus the versions in `SOURCES.md` |

Nothing is deleted, not here and not at Modal.
