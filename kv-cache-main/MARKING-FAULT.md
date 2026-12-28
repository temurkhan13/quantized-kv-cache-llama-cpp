> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# A fault in the marking of chains, found 27 December 2026

Found by session A while reading Qwen3 8B's 30 answers by hand, with the cache size hidden. My own marks were saved in out/hand-qwen3-read.json before the key was opened. No squeezed score of Gemma or Qwen 3.6 had been seen by then.

**What is wrong.** mark.py's rule for chains also accepts the last line that names all five, if no wrong name comes after it. Meant for remarks after a list. But a line that only explains the way ("A = B = C = D = E") also names all five. If the model's final answer then lists only 2, 3 or 4 names, it is still marked right.

**How often.** Found 2 in the 30 read by hand. Then all of Qwen3 8B's chains were searched by program and each case found was read: 5 with 8 bit, 1 with 4 bit, 2 not squeezed, 2 in the noise test. All ten are wrong answers marked right. The opposite, a right answer marked wrong, was searched for too: none found.

**What it changes for Qwen3 8B** (out/both.py)

| | Rule as fixed | Rule repaired |
|---|---|---|
| Not squeezed | 408 of 560 | 406 |
| 8 bit | 403, -0.9 points, -3.3 to +1.5, SAFE TO 5 POINTS | 398, -1.4 points, -3.7 to +0.9, SAFE TO 5 POINTS |
| 4 bit | 394, -2.5 points, -6.6 to +1.6, NOT CLEAR | 393, -2.3 points, -6.4 to +1.8, NOT CLEAR |
| Section 4, block 1 | 9 of 32, chains go on | 8 of 32, chains go on |

Both verdicts and section 4 stay the same.

**The repair I propose.** A line that names all five counts only if no name at all comes after it, or exactly the five again. The rest of the marking stays. Every answer where the two rules differ is read by hand with the size hidden.

**What the rules say.** RULES.md section 7: repair if more than 4 of 90 are marked wrongly. After the first 30 it is 2, so the limit is not reached yet. The decision is the coordinating session's. Until then mark.py stays as it is and nothing is changed in a frozen file.

# The repair, 27 December 2026

**The coordinating session's decision, 14:37 UTC: repair it now.** In the coordinating session's words: "the limit 'more than 4 of 90' counts hand-read answers and isn't reached, so this is my decision and not the rule's own trigger. The fault is proven, all ten cases go the same way, and no squeezed score of Gemma or Qwen 3.6 has been seen."

**My first proposal, which the coordinating session agreed to, was not good enough.** Found while building it:

1. It would mark a right answer wrong: the full list, then "Note: the chain starts at A". The frozen test_marking.py asks for exactly that to be right.
2. It misses one case. In chain-m22, not squeezed, the final list has four names and the fifth stands only in brackets as an explanation. The old rule takes the part after the last colon and sees five.

**The rule now, in mark2.py:** as before, but a name counts only if it is given as an answer. A name that only explains another one doesn't count: in brackets, or behind "=", an arrow, "via", "through", "from" and the like. It can only turn right into wrong, never wrong into right.

| Qwen3 8B | Rule as fixed | Repaired |
|---|---|---|
| Not squeezed | 408 of 560 | 405 |
| 8 bit | 403, -0.9 points, -3.3 to +1.5, SAFE TO 5 POINTS | 398, -1.2 points, -3.5 to +1.0, SAFE TO 5 POINTS |
| 4 bit | 394, -2.5 points, -6.6 to +1.6, NOT CLEAR | 393, -2.1 points, -6.2 to +1.9, NOT CLEAR |
| Section 4, block 1 | 9 of 32 | 8 of 32, chains go on |

11 answers differ: the ten from above and chain-m22. They are in out/differ-qwen3.md, sizes only in out/differ-qwen3-key.json.

**Files:** mark2.py (the rule), repaired.py (results with both rules, reading lists), test_mark2.py and testapp.py (test at Modal without a card). No frozen file is changed. **Not tested yet:** the test runs between Gemma's last block and Qwen 3.6, because only one machine may run at a time.

**Added after session B's check, 14:40 UTC: the program picks, the hand decides.** For all three models, all sizes, not squeezed and noise test too, with the size hidden, these chain answers are read:

- every answer where the two rules differ;
- every answer both rules call right, but whose end isn't clean (the check's own rule for "clean", in mark2.doubtful);
- every answer marked wrong, though some ending names exactly the five.

**What counts when reading, fixed before any squeezed Gemma answer was read:** the last place where the model says what its answer is. Names in remarks or explanations don't count. Right only if exactly the five are given there. Cut off answers stay wrong, as before.

The hand's word is the main result. The marks by the rule as fixed and by the repaired program alone are shown beside it. For Qwen3 8B 26 answers are read: out/doubt-qwen3.md. The older lists hand2-qwen3 and differ-qwen3 are no longer used.

# The end, 28 December 2026

The pick was widened twice before it was closed (RULES-EXTRA.md, point 6), so more answers were read than the 26 named above: 47 for Qwen3 8B, 9 for Gemma, 1 for Qwen 3.6. The two readers differed on none. Against the rule as fixed, 11, 1 and 0 answers went from right to wrong, none the other way. All six verdicts stay the same. The test has run and passed. Results: [RESULTS.md](RESULTS.md).
