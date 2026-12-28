> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Rules for the memory cache trial, fixed before the first answer

27 December 2026, second version after the check by session B. The numbers come from section 6 of the plan, which is not here. Rows marked **new** were added while preparing, before any answer. The checksums of this file, the questions and all programs are in HASHES.txt.

## Go, change, stop

| What we look at | Go | Change | Stop |
|---|---|---|---|
| Qwen2.5 7B, cache not squeezed, 100 school maths questions (**new**) | 70 or more right | | Under 70: our set-up is wrong, find it first |
| Qwen2.5 7B at 4 bit | Under 20 right | 20 or more: the run then asks all 100 again with the rotation off, by itself. Under 20 there: go, and the finding is that rotation saves this model | |
| The same, 20 or more also without the rotation ("no claim") | | The claim about the known collapse is dropped. Writing to the paper's authors needs the author's yes. Then we need another proof that our test can see damage | |
| 20 questions asked twice, second time on a newly started server | 20 texts the same | 17 to 19: find the cause | Under 17 after one repair |
| Unsqueezed score of each kind of question, on Gemma and Qwen 3.6 | 3 to 14 of 15 (20 to 95%) | Outside: an easier or harder length for that kind | All four kinds outside on one model |
| Hours for the main run, from the measured seconds. Counting questions weighed by the lengths of the main run | 9 or less | Up to 11: the 32,000 texts go down to 16,000. Over 11: Qwen3 8B waits | |
| Money (**new**): billed so far plus the main run, at the price per card hour measured in the trial | 25 dollars or less | More: the same steps as for the hours | |
| The card | L40S | | Another card: the program stops before it asks anything |
| The cache | The start log names the planned type for keys and values | | Another type: the program stops |
| Memory | All three sizes start with 36,864 places | | It does not fit. The longest text has 35,456 word pieces, so fewer places are no way out |
| Thinking in an answer, or an old cache reused (**new**) | None | | Any |
| Answers lost by our own fault (**new**) | None | They are asked again, before any score counts | |

**What the trial does not decide:** whether squeezing loses right answers. 5 questions of each kind at each squeezed size are far too few. No score from the trial is published as a result.

**No row gets a verdict before its planned number of answers is there.** Until then it says "unfinished".

With 15 questions, "3 to 14" is a rough filter. A kind with a true score of 95% still passes about half of the time [C].

## How each answer is marked

A program marks everything (`mark.py`). Checked in this order:

1. Our own fault (the server gave no proper reply): no verdict, asked again. One case is not our fault: a tool call so badly formed that llama.cpp answers with error 500, "does not match the expected format". That is wrong, "wrong form", and not asked again.
2. Empty: wrong. 3. The same piece over and over at the end: wrong, "looping". 4. Cut off at 512 word pieces: wrong, "cut off". All three are also counted apart.

| Kind | Right means |
|---|---|
| Counting (Oolong) | The text after the last word that this question asks for ("Label:", "User:" or "Answer:") is exactly the right one. Another word, or something that is none of the possible answers, is wrong and counted apart as "wrong form". Capitals, spaces, stars and brackets don't count. For comparisons the same claim turned round is right too ("B is less common than A") |
| Find one code (RULER) | The right code is there, and no other code except the one from the question. A code without its dashes is "no final answer" |
| Follow a chain (RULER) | Exactly the five right names, none missing, none too many, in one of these: the whole answer, the part after the last colon, or the last line that lists three or more names, if no wrong name comes after it. So a remark or a note after the list does no harm |
| Tool calls (BFCL) | BFCL's own checker at the pinned commit says valid. Exactly one call |
| School maths (GSM8K) | The number after the last "####" is right. Without "####", the last number. What comes after a new "Question:" that the model made up does not count |

## What is different from the plan

1. **Counting set.** The plan wanted 200 questions with at most two per text, from texts of 16,000. There are only 20 such texts, and 56 with those of 8,000 and 32,000. With the coordinating session's yes the main run takes 200 questions from texts of 8,000, 16,000 and 32,000, at most 4 per text, and the range is worked out by text. The trial takes one text of each length, and these three are not used later. 53 texts are left: 41 give 4 questions, 12 give 3. That is nearly all they have, there was little to choose from.
2. **Oolong's own length labels** are not our word pieces. Its "32,768" texts have about 23,000 to 35,000 for our models.
3. **Follow a chain: 4 chains instead of 1.** With one chain every name in the text is a right answer, so nothing has to be followed. RULER allows more chains as a setting.
4. **Stricter marking for both RULER kinds.** RULER only asks if the right strings appear. Then an answer that lists everything would be right.
5. **RULER's beginning of the answer is left out,** because we use the normal chat form.
6. **Unsqueezed: 15 questions of each kind** instead of 5. With 5 the row about too easy or too hard can't work.
7. **Qwen3 8B takes part** with 12 questions, unsqueezed and at 4 bit, for the hours and the memory.
8. **Tool questions of the trial** come from BFCL's "live multiple", because all 200 of "multiple" are needed later. Same shape and same part of the checker, but written by users and not by the makers. So "3 to 14 of 15" is only a hint for the main set. At 14 I look at the questions before I call it a go.
9. **The tool lists** leave out filler tools whose name shares a main word with the right tool. Otherwise a filler could be a second right answer.
10. **The program is not built.** llama.cpp has a ready package of the same commit.
11. **A fourth earlier test was missing in the plan,** see READY.md.
12. **The 5 questions of each kind at 8 and 4 bit** take turns over the three text lengths, so the hours come out right.

## The main run's questions, fixed now

`data/main-questions.jsonl`, 520 questions, made by `05_make_main_questions.py` with seed 20261228. **Every model gets the very same questions at every cache size.** None is from the trial.

| Kind | Questions | Word pieces, largest count of the three models |
|---|---|---|
| Counting (Oolong) | 70 from texts labelled 8,192, 70 of 16,384, 60 of 32,768 | 4,877 to 35,456 |
| Tool calls (BFCL "multiple") | 200, all of them | about 15,400 |
| Find one code, follow a chain (RULER) | 60 and 60 | about 31,300 |

- **Results are also shown for each length.** The damage may grow with the length. 60 or 70 questions can only show very large losses, so this is a description, not a claim.
- **The smallest loss we can see for counting alone** is about 9 points, somewhere between 6 and 12 [C from guesses]. It depends on two things nobody has measured: how many answers change (12 to 20% here) and how much the questions of one text go together (0.1 to 0.3 here). **It can be above 10.** After the first model's unsqueezed and 4 bit run the real figure is known.
- **For all 520 questions of one model** it is about 3.5 to 5 points alone, and 4.3 to 6 as one of six comparisons. The plan said 3.5 to 4.2 and 5.2.
- **100 of them** are marked for the check of the ordinary noise.

## Known faults in the sets

- Three questions of BFCL's "live multiple" can't be answered right, found by session B: `507-149-4`, `862-181-3` and `964-207-0`. None is in the trial. All 200 of "multiple" can.
