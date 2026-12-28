> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Rules for the main run, fixed before its first answer

27 December 2026, session A. **It starts only on the author's yes.** This file replaces the rules for the main run in ../kv-cache-compression/ (RULES.md and RULES-MAIN-RUN.md). [M] measured by us, [C] calculated, [G] a guess.

## 1. The question

In llama.cpp, does squeezing the memory cache to 8 or 4 bit lose right answers and correct tool calls on long texts, for Qwen3 8B, Gemma 4 26B and Qwen 3.6 35B?

## 2. The questions

Every model gets the very same 560 questions at every cache size. None was asked in the trial or the retest.

| Kind | Questions | Length | Where from | Room for the answer |
|---|---|---|---|---|
| Tool calls | 430 | about 15,000 to 15,500 word pieces | all 200 of BFCL "multiple", 230 of "live multiple" | 512 |
| Chains | 130 | about 31,300 | 60 from the first list, 70 new ones | 1,024 |

- **Not in the study:** counting (the retest's rule) and codes (the coordinating session's decision of 27 December, because the rule there said "unfinished").
- **Live questions:** at most 2 with the same tools of their own, a few sets have 3. Thirteen that can't be answered fairly are left out: the right answer is not in the question, or the tool's own form forbids it. Eleven of them were found by session B, before the first answer.
- **Filler tools** that do the same job as the right one are taken out by name, for example "gcd" beside "math_gcd". 21 questions had one. For 12 of the 260 questions from the first list this is the only change.
- **Some right answers are strict,** for example a date without a year has to be in 2023. That is equal at all sizes.
- **Marking** is the retest's program, unchanged. A tool call is right if BFCL's own checker says so. A chain is right if exactly the five names are given.
- **100 questions, 77 and 23,** are asked once more, not squeezed, with batch size 256 instead of 512. This shows how much answers change by rounding alone: the ordinary noise.

## 3. What counts as a result

Counted question by question: right with the squeezed cache, minus right without squeezing.

| Verdict | When |
|---|---|
| **Breaks** | 5 points or more lost, the whole range under zero, and more lost than the net change in the ordinary noise |
| **Safe to 5 points** | The whole range is above minus 5 |
| **Not clear** | Anything else |
| Unfinished | An answer is missing. No verdict |

- **Six main results:** three models, 8 bit and 4 bit. Each over all 560 questions. The ranges are 95% for all six together.
- **The range:** Bonett and Price's for paired answers. If questions with the same tools go together, it gets wider. It never gets narrower.
- **What these rules can show,** if 12% of the answers change [G]. From made-up runs, checked in test_summary.py [C]:

| | 560 questions | 430 tool calls alone |
|---|---|---|
| True loss of 5 points: the whole range is under zero | 79% | 65% |
| True loss of 5 points: verdict "breaks" | 50% | 50% |
| True loss that gives "breaks" 8 times out of 10 | 6.2 points | 6.4 points |
| No loss at all: verdict "safe to 5 points" | 78% | 64% |

- **So "not clear" can come even if nothing breaks,** about 2 times out of 10 for each result. The article says this too. If the whole range is under zero but the loss is under 5 points, we say "a loss, but smaller than our mark".
- **Shown for the total and for each kind apart,** because tool calls are three quarters of it. The kinds alone get no verdict. Alone they can only show larger losses, chains only very large ones (about 10 points).
- **A kind under 20% or over 95% right** without squeezing is named: too hard, or too easy, to show a normal loss.
- **Between two models:** only an extra. A gap is named only if its own 95% range leaves out zero. No average over the models. If section 4 takes the chains from Qwen3 8B, its gaps to the two others count tool calls only, on both sides.
- **What we expect:** Gemma loses 5 points or more at 4 bit. No model loses that much at 8 bit. We were wrong about Gemma if its whole range at 4 bit is above minus 5, and wrong about 8 bit if any model breaks there.

## 4. Qwen3 8B and the chains

It got 0 of 3 chains right in the trial, all cut off at 512. Nobody has tested it with 1,024.

- After its first block we look only at the chains without squeezing, 32 of them. The program decides, before I look at any squeezed answer.
- **Fewer than 20% right (6 or fewer): too hard for this model.** That is the trial's limit. Its other chains are not asked.
- Its two main results then count its 430 tool calls alone. What that can show stands in the right column in section 3, and the article says so. The chains of block 1 are shown apart.
- Gemma and Qwen 3.6 keep all chains, whatever they score.

## 5. Order and money

1. Qwen3 8B, then Gemma, then Qwen 3.6, each in 4 blocks. Each block has all three sizes. A model is finished before the next one starts.
2. Held Out Lab's 96 questions on Gemma come last. They have rules and a program of their own.

| Limit | Dollars |
|---|---|
| Main run, expected | 16.80 [C] |
| Main run, at most | 17.50 |
| Held Out Lab, at most | 2.50 |
| **Both together** | **20.00** |

- **Before every block** the bill is read. The block starts only if this fits under 17.50: what is spent, plus this block up to its hard end, plus the other blocks of this model at their expected price. If not: stop and ask the coordinating session.
- **It ends by the evening of 31 December.** What is not done then is not in the study.

## 6. 16 codes, only if there is room

30 questions, every model, every size, at the very end. **Only if both parts and these questions together stay under 20 dollars by the bill,** counted with their hard time limits. They cost about 3.10 dollars, or 4.12 counted with their hard limits [C]. By today's sum they don't fit, unless section 4 takes the chains away.

They are a description, not in the total and without a verdict. "Too easy" without squeezing doesn't mean harmless when squeezed. If they are not asked, the article doesn't mention a result.

## 7. Faults

- **Stop at once:** another card than L40S, another cache type or batch size in the start log, a wrong checksum, thinking in an answer, a reused old cache.
- **Lost by our own fault:** asked again with a second attempt, before any verdict.
- **Refused by the server at all three sizes, twice** (its own answer 400 or 500): taken out for this model, and the number and the reason are shown. A time-out is not a refusal, it is asked again.
- **Badly formed tool calls** (error 500) are wrong. Their number is shown for each size. More than two without squeezing: first look for the cause in llama.cpp's reader.
- **By hand:** up to 30 answers for each model whose mark differs between two sizes, with the size hidden. More than 4 of 90 marked wrongly: repair the rule and mark all of them again, at all sizes.
- **Questions, marking and verdicts don't change after the first answer.** If something has to be repaired, it is written down here with the reason and the time.

## 8. What the article has to say

- All models ran on one kind of card, an NVIDIA L40S, each with exactly one file, and that file is itself squeezed to 4 or 6 bit.
- How long the texts are: about 15,000 word pieces for tool calls, about 31,000 for chains.
- Held Out Lab tested the same Gemma file at 8 bit before us. Our Gemma result at 8 bit repeats theirs. The other five lead.
- How much memory squeezing saves for each model, and when it is worth it at all.
