# Trial results, 27 December 2026

Four jobs at Modal, 03:07:56 to 03:53:20 UTC. All four ended by themselves at the first try. Nothing is left running. Every figure is measured unless it says "calculated" or "guess". The full output is in `out/summary-after-qwen3.txt`, the times in RUNLOG.md.

**No score here says whether squeezing loses right answers.** 5 questions of each kind at each squeezed size are far too few.

## Against the rules

| Rule | Result | Verdict |
|---|---|---|
| Set-up: Qwen2.5 7B unsqueezed, 70 of 100 or more | 88 | go |
| Our test can see damage: the same model at 4 bit, under 20 of 100 | 0 (49 looping, 49 cut off) | go |
| The same at 8 bit (nobody had tested it) | 91 | no rule |
| The same question twice gives the same text | 20 of 20 | go |
| Finding one code | Gemma 15 of 15, Qwen 3.6 15 of 15 | **change: too easy** |
| Following a chain | 9 and 11 of 15 | go, but 4 and 3 were cut off |
| Tool calls | 12 and 10 of 15 | go |
| Counting | 1 and 0 of 15, 14 and 15 cut off | **change: our limit is too short** |
| Hours for the main run as planned, 9 or less | 6.92 (calculated) | go |
| Money, 25 dollars or less | 1.57 + 16.33 = 17.90 (calculated) | go |
| Lost answers, thinking, reused cache | 0, 0, 0 | go |

Qwen3 8B (3 questions of each kind): code 3, tools 2, chain 0, counting 0. All 3 chains were cut off.

## What I read by hand

The 13 unsqueezed chain answers marked wrong, the 9 unsqueezed tool calls marked wrong, the 3 counting answers that came to an end, and the end of 29 cut-off counting answers.

- **Counting:** the models label every line before they count. The texts have 150 lines or more, and 512 word pieces are enough for about 10 to 50. That happens unsqueezed too, so it is our limit and not the squeezing.
- **Chains:** 10 of the 13 were cut off. Several already had the right names. The other 3 stopped too early in the chain, a real mistake.
- **Tool calls:** the marking follows BFCL. It is strict: "Paris, France" is wrong where BFCL wants "Paris". It is equally strict at all cache sizes.
- **The questions with "before or after a date":** all were cut off, so the trial can't show whether they are marked right. That has to be tested before the main run.

## Speed and memory

| Model | Reads a second, unsqueezed | Writes a second, unsqueezed / 8 bit / 4 bit (chain task) | Card memory, unsqueezed / 8 bit / 4 bit |
|---|---|---|---|
| Gemma 4 26B | 8,800 to 9,300 | 115 / 100 / 101 | 17,875 / 17,495 / 17,241 MiB |
| Qwen 3.6 | 8,100 to 8,500 | 145 / 143 / 142 | 22,051 / 21,739 / 21,559 MiB |
| Qwen3 8B | 5,900 to 7,500 | 62 / not in the trial / 67 | 11,748 / not in the trial / 8,124 MiB |

**Worth knowing:** on the two newer models, 4 bit saves only 634 and 492 MiB of the whole at 36,864 places, about 4% and 2%. On Qwen3 8B it saves 3,624 MiB, 31%.

## Prices for the changes (calculated from the measured speeds, 2.36 dollars an hour)

| Main run | Hours | Dollars |
|---|---|---|
| As planned, limit 512 | 6.92 | 16.34 |
| Limit 1,024 for counting and chains. Counting would still be cut off | 9.42 | 22.24 |
| Limit 4,096 for counting. Still too short for the long texts | 20.97 | 49.49 |
| **Counting asks for the result only, chains get 1,024, code asks for 4 codes at once** | **5.75** | **13.56** |
| The same without counting | 4.67 | 11.03 |

The 20 word pieces for a short counting answer and the 250 for four codes are guesses.
