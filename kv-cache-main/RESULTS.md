> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Does squeezing the memory cache lose right answers?

28 December 2026, session A. All runs were on 27 December. [M] measured by us, [C] calculated, [G] a guess. Rules: [RULES.md](RULES.md), fixed before the first answer, and [RULES-EXTRA.md](RULES-EXTRA.md), which names every later change.

## The short answer

In llama.cpp, a model keeps numbers for every word piece it has read. That is the memory cache. It can be squeezed from 16 bit to 8 or 4 bit.

- **8 bit:** for all three models we can rule out a loss of 5 points or more on our kind of questions.
- **4 bit:** the same for Gemma 4 26B and Qwen 3.6 35B. For Qwen3 8B we can't, so it is not clear.
- **It saves a lot only on Qwen3 8B:** at 4 bit up to a third of the card's memory. The two newer models need so little cache that 4 bit saves 2 to 3% at 32,000 word pieces and 12 to 13% at their maximum.
- **A second, smaller test raises a concern about Gemma at 4 bit.** By Held Out Lab's rule, 4 bit is "not free" there, because of one text length. It rests on 4 questions, but it belongs next to our result.

So 4 bit saves most on the one model where our result is not clear.

## Main result

560 questions for each model and size: 430 tool calls and 130 chains. 0 answers lost.

| Model | Not squeezed | 8 bit | 4 bit |
|---|---|---|---|
| Qwen3 8B | 405 right | 398 | 393 |
| | | -1.2 points (-3.5 to +1.0) | -2.1 points (-6.2 to +1.9) |
| | | **safe to 5 points** | **not clear** |
| Gemma 4 26B | 484 right | 492 | 487 |
| | | +1.4 points (-1.2 to +4.1) | +0.5 points (-2.1 to +3.1) |
| | | **safe to 5 points** | **safe to 5 points** |
| Qwen 3.6 35B | 493 right | 498 | 503 |
| | | +0.9 points (-1.2 to +2.9) | +1.8 points (-0.7 to +4.3) |
| | | **safe to 5 points** | **safe to 5 points** |

In brackets: the range, 95% for all six results together.

- **"Safe to 5 points"** means that the whole range is above minus 5. A smaller loss is still possible.
- **"Not clear"** means that the range reaches below minus 5, so 560 questions are too few to decide. By our made-up runs this verdict comes about 2 times out of 10 even if nothing is lost [C].
- **The gains are not proof that squeezing helps.** Zero is inside all six ranges.

**What we expected and got wrong:** we wrote down before the run that Gemma would lose 5 points or more at 4 bit. It didn't. We also expected that no model would lose that much at 8 bit, and that was right.

## Each kind apart

No verdicts here, the rules give them only for the total. The ranges are 95% for each one, not for all six together.

| Model | Kind | Not squeezed | 8 bit | 4 bit |
|---|---|---|---|---|
| Qwen3 8B | tool calls, of 430 | 365 | 364 (-1.2 to +0.8) | 357 (-4.2 to +0.5) |
| | chains, of 130 | 40 | 34 (-11.1 to +2.0) | 36 (-13.7 to +7.7) |
| Gemma 4 26B | tool calls | 382 | 381 (-1.0 to +0.6) | 380 (-1.7 to +0.8) |
| | chains | 102 | 111 (-1.4 to +15.0) | 107 (-3.6 to +11.2) |
| Qwen 3.6 35B | tool calls | 370 | 377 (0.0 to +3.2) | 376 (-0.6 to +3.4) |
| | chains | 123 | 121 (-5.7 to +2.7) | 127 (-1.6 to +7.7) |

- **Tool calls:** about 14,000 word pieces of text for Gemma, 15,500 for the two others. All ranges stay within 5 points.
- **Chains:** about 31,000 word pieces. A value is passed from name to name, and the model has to find all five names. 130 questions can only show very large losses (about 10 points). For the chains of Qwen3 8B we can't rule out a loss of 11 points at 8 bit and 14 at 4 bit.
- Tool calls are three quarters of the total, so they carry most of the verdict.

## Between the models, an extra

A gap is named only if its own 95% range leaves out zero. Squeezing changed Qwen3 8B's score for the worse compared with:

- Gemma at 8 bit: 2.7 points (0.1 to 5.3)
- Qwen 3.6 at 8 bit: 2.1 points (0.1 to 4.2)
- Qwen 3.6 at 4 bit: 3.9 points (0.4 to 7.4)

Part of this comes from the small gains of the two others, which can be chance. We looked at six gaps, each with its own 95%, and two of these three only just leave out zero, so one of them can be chance too. The gap to Gemma at 4 bit and both gaps between Gemma and Qwen 3.6 are not clear.

## The ordinary noise

100 questions for each model were asked again without squeezing, only with another batch size. That alone moved the score by -4, +1 and +2 questions (Qwen3 8B, Gemma, Qwen 3.6). So single questions change without any squeezing.

## Can the test see damage at all?

Yes, a large one. In the trial we squeezed Qwen2.5 7B, a model we expected to fail there. It went from 88 of 100 right to 0 at 4 bit, and had 91 at 8 bit [M]. Those were questions of the trial and not the 560 here.

## Held Out Lab's test on Gemma

[Held Out Lab](https://heldoutlab.substack.com/p/i-tested-the-q8_0-kv-cache-is-free) tested the same Gemma file at 8 bit in October, on a Mac. They were first. Ours is a repeat, with 4 bit added. Their questions are under CC BY 4.0, their programs under MIT. We asked their 96 questions on our card, with their settings, marking and rule, and added 4 bit.

| Gemma, right of 96 | Not squeezed | 8 bit | 4 bit |
|---|---|---|---|
| Ours | 70 | 67 | 68 |
| Theirs, measured by them, link above | 66 | 63 | not measured |
| Ours, by their rule | | **not resolved** | **not free** |
| Theirs, by their rule | | not resolved | |

Ours by length, right without squeezing / 8 bit / 4 bit: 4,300 word pieces 100 / 97 / 100%, 17,800 word pieces 81 / 75 / 69%, 54,500 word pieces 38 / 38 / 44%.

All 96 questions together, by their way of counting: 3.1 points lost at 8 bit (from 1.0 won to 8.3 lost), 2.1 points lost at 4 bit (from 5.2 won to 9.4 lost). Their rule was written for 8 bit. We used it for 4 bit too, and that was fixed before the run.

**Why 4 bit is "not free":** at 17,800 word pieces it lost 4 of 32 questions and won none, 12.5 points. Their rule says "not free" from 10 points if the range leaves out zero. Two sessions read the four, they are real mistakes. One session read all 10 answers that were cut off (3, 3 and 4). None reaches an answer, so wrong is right.

**Why it is weak evidence.** The chance of 1 in 10 and the warning that the ranges may be too narrow were written down before the run. We saw the other points only after the result:

- The four texts of this length each lost exactly one question. That makes the range one single point (12.5 to 12.5), which looks much surer than it is.
- The same 32 questions without squeezing, with another seed, lost 3 and won 1.
- The rule gives "not free" by chance up to about 1 time in 10 for each size [C].
- At the longest texts 4 bit won 7 questions and lost 5.

**Which one counts:** the rules fixed before the run say that the main run counts if the two disagree about Gemma. So its verdict stays. But these questions are of another kind: the answers are longer, chance plays a part in writing them, and the texts go up to 54,500 word pieces. Our 560 questions don't cover that. Whoever uses 4 bit for such work should test it on their own texts.

## Memory saved

The whole card, in MiB [M].

| Model | Places for text | Not squeezed | Saved at 8 bit | Saved at 4 bit | 4 bit, share |
|---|---|---|---|---|---|
| Qwen3 8B | 8,192 | 7,677 | 526 | 814 | 11% |
| | 32,768 | 11,157 | 2,074 | 3,226 | 29% |
| | 40,960, its maximum | 12,317 | 2,582 | 4,022 | 33% |
| Gemma 4 26B | 8,192 | 17,253 | 198 | 312 | 2% |
| | 32,768 | 17,759 | 360 | 594 | 3% |
| | 131,072 | 19,777 | 876 | 1,590 | 8% |
| | 262,144, its maximum | 22,463 | 1,564 | 2,918 | 13% |
| Qwen 3.6 35B | 8,192 | 21,433 | 70 | 110 | 0.5% |
| | 32,768 | 21,936 | 284 | 444 | 2% |
| | 131,072 | 23,952 | 992 | 1,632 | 7% |
| | 262,144, its maximum | 26,641 | 1,936 | 3,216 | 12% |

**Why it differs so much:** Qwen3 8B keeps the whole text in all 36 layers. Gemma does that in 5 of 30, Qwen 3.6 in 10 of 40. They need about a seventh of the cache for each word piece, although they are bigger.

**When is squeezing worth it, for one user:**

- **Qwen3 8B: often.** On an 8 GB card the longest text goes from about 11,000 word pieces to about 21,000 at 8 bit and 38,000 at 4 bit [C]. Our result supports 8 bit. For 4 bit it is not clear.
- **Gemma: hardly ever.** By the measured memory (22,463 MiB), its longest text would fit on a 24 GB card (24,576 MiB) without squeezing [C].
- **Qwen 3.6: only for very long texts on a 24 GB card.** By the measured memory, its maximum would fit only at 4 bit (23,425 MiB). At 8 bit it is 129 MiB too much (24,705) [C]. Our questions for it were at most 31,000 word pieces long, so our result says nothing about 4 bit at 262,144.

The rest, with the sums and the working space: [MEMORY-SAVED.md](../kv-cache-retest/MEMORY-SAVED.md). Some of its rows were calculated before this run and differ by up to 30 MiB. The measured ones here count. With several users at once the saving counts for each of them.

## Speed

Word pieces written in a second, not squeezed / 8 bit / 4 bit [M]. Each is the median over the answers with at least 30 word pieces, without the time for reading:

| Model | Tool calls | Chains |
|---|---|---|
| Qwen3 8B | 78 / 80 / 80 | 62 / 67 / 68 |
| Gemma 4 26B | 125 / 118 / 118 | 116 / 100 / 102 |
| Qwen 3.6 35B | 152 / 151 / 150 | 143 / 141 / 140 |

Squeezed, Gemma writes 5 to 6% slower on the tool calls and 12 to 13% slower on the longer chains, counted from the speeds before rounding. In our run of Held Out Lab's longest texts it went from 106 to 83, 21 to 22% slower. Qwen3 8B gets a little faster, Qwen 3.6 stays about the same.

Reading was 1 to 6% slower in the main run, and 7 to 8% slower at Held Out Lab's longest texts.

The whole request is another measure: the mean over all questions, reading included. Qwen3 8B took 2.67 / 2.76 / 2.73 seconds for a tool call and 15.44 / 15.03 / 14.43 for a chain. So its tool calls took a little longer, although it wrote a little faster. It was one run.

## The marking, and what we changed

**We found and repaired a fault in the marking after seeing the scores of the first model, Qwen3 8B.** The program counted some chains as right although the final answer gave only 2, 3 or 4 of the 5 names, because a line that explains the way names all five. From the main run, no squeezed score of the two other models had been seen. The first trial's were known, 5 questions of each kind. The repair is the same for all models and sizes, and all six verdicts are the same with and without it.

The program marks, and unclear answers are read by two sessions, each for itself, from lists without the size. Session A had already seen the size for at least 42 of the 47 answers from Qwen3 8B. Both are Claude sessions, not people.

| Model | Answers read | The two readers differed | Changed against the old rule |
|---|---|---|---|
| Qwen3 8B | 47 | 0 | 11 from right to wrong, 0 the other way |
| Gemma 4 26B | 9 | 0 | 1 from right to wrong, 0 the other way |
| Qwen 3.6 35B | 1 | 0 | 0 |

The repaired program alone gave the same mark on all 57.

| Right of 560, not squeezed / 8 bit / 4 bit | Hand and program, the main result | Repaired program alone | Old rule |
|---|---|---|---|
| Qwen3 8B | 405 / 398 / 393 | 405 / 398 / 393 | 408 / 403 / 394 |
| Gemma 4 26B | 484 / 492 / 487 | 484 / 492 / 487 | 485 / 492 / 487 |
| Qwen 3.6 35B | 493 / 498 / 503 | 493 / 498 / 503 | 493 / 498 / 503 |

**Read as a check too, by one session:** 30 pairs of answers for each model whose mark differs between two sizes. For Qwen3 8B this is how the fault was found, 2 wrong marks. For Gemma and Qwen 3.6 the program was right on all 60 pairs (113 different answers, some are in two pairs).

**Known limits:**

1. The program alone counts an answer as right if it explains the way with all five names and then lists only four, one per line. Such answers are always read by hand, so the main result is not touched.
2. An answer isn't picked for reading if it gives a short list under "Final Answer:" and then all five as a clean list under another heading, or takes the list back in a line without names. We have not seen one, but we did not read all answers.

## Other limits

- One type of card (NVIDIA L40S), one version of llama.cpp (b13368), one file for each model, and each file is itself squeezed: 6 bit for Qwen3 8B, 4 bit for the two others.
- One user at a time, thinking off, the most likely word piece each time. Only Held Out Lab's test lets chance play a part.
- Gemma and Qwen 3.6 were tested far below their maximum length: about 14,000 to 31,000 word pieces, and Gemma up to 54,500 in Held Out Lab's test.
- Qwen 3.6 got 95% of the chains right without squeezing. Little room is left there to show a gain. A small loss could go unseen too, because 130 questions are few.
- Counting questions and codes were dropped before the main run. Counting was too hard and codes too easy, no code question was wrong. The codes were the coordinating session's decision, because two answers were missing and the rule there said "unfinished".
- Qwen3 8B had 8 of its first 32 chains right without squeezing. The rule asked for 7, so its chains stayed in the total.
- Some tool calls have strict right answers, for example a date without a year has to be in 2023. That is equal at all sizes.

## Cost

Main run 14.85 dollars, Held Out Lab 1.49, together 16.34 of the 20 allowed.

## Files

Main run: out/results-final.txt (62a04d4662412d6b), made by repaired.py. Speeds: out/speed.txt. Held Out Lab: ../kv-cache-heldout/out/results-heldout.txt (bbe004c980d58ac2). Trial: ../kv-cache-compression/RESULTS-TRIAL.md.
