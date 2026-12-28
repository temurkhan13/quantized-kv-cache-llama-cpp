> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# What the retest showed

27 December 2026, session A. Rules: [RULES.md](RULES.md), fixed before the first answer. All figures come from `py -3 summary.py`, saved in out/summary-both.txt.

**No score here is a result about squeezing.** The cache was never squeezed for a question.

## The rules

| Rule | Gemma | Qwen 3.6 | Verdict |
|---|---|---|---|
| Counting, at least 35 of 59 for both | 26 | 38 | **Counting goes, for all models** |
| 4 codes, 3 to 14 of 15 | 15 | 15 | too easy |
| 8 codes | 15 | 15 | too easy |
| 16 codes | 15 | 13 of 13, 2 not asked | too easy for Gemma, unfinished for Qwen 3.6 |
| Chains cut off at 1,024, at most 1 of 6 | 0 | 0 | **1,024 stays** |
| Lost answers, thinking, reused cache | 0, 0, 0 | 0, 0, 0 | go |

**The two missing answers:** Qwen's job reached its time limit. The code task would stay only if at least one of the two is wrong. So far no code question of the retest was wrong, 88 of 88. **The coordinating session decided on 27 December:** no second try, the code task leaves the total. The rule alone would say "unfinished".

## Counting

- **Gemma:** 17 answers were cut off at 128. Gemma began to write out its working, although the question forbids it. Of the 42 answers it finished, 26 are right. The rule was fixed for all 59, so it counts as it is.
- **Qwen 3.6:** 2 cut off, 1 in the wrong form.
- **Before or after a date:** the marking could tell the sides apart. All answers that came to an end named "before", none turned it round.

## Same text again

All 12 chain answers begin with exactly the same text as in the trial, on another start and another machine.

## Memory

See [MEMORY-SAVED.md](MEMORY-SAVED.md). At 262,144 the working space is much larger with a squeezed cache, so the saving is smaller than calculated before.

## Cost

| | Dollars |
|---|---|
| Check without a card | 0.00 |
| Gemma | 0.42 |
| Qwen 3.6 | 0.38 |
| **Together, from Modal's list of jobs** | **0.80** |

The readings of the account's bill were taken out here.

## The main run without counting and codes (the coordinating session said yes on 27 December)

| | Before | Proposal |
|---|---|---|
| Tool calls | 200 | 430: all 200 of BFCL "multiple" and 230 of "live multiple", at most 2 for the same set of tools |
| Chains | 60 | 130, with room for 1,024 |
| Counting | 200 | 0 |
| Codes | 60 | 0 |
| **All** | 520 | **560** |
| Smallest loss we can see, all together | 5.2 points | **5.0 points** |
| Tool calls alone, chains alone | | 5.7 and 10.4 points |
| Hours, price at 2.36 an hour | 6.92, 16.34 dollars | **6.7, about 15.70 dollars** |

- **Smallest loss** is calculated from the plan's 5.2 for 520 questions. It holds if as many answers change as the plan guessed.
- **Price:** tool calls and the chains of the two larger models from measured seconds. Qwen3 8B's chains are a guess of 18 seconds each, because all of them were cut off in the trial.
- **With Held Out Lab** (at most 2.50): about 18.20 dollars.
- **The live questions** were written by users. Three of them can't be answered right and are left out. Others may be faulty too. That lowers the score at every cache size alike, so it doesn't favour one.
