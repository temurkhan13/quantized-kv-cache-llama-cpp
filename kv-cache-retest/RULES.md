> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Rules for the retest, fixed before its first answer

27 December 2026, session A. The coordinating session allows at most 1 dollar. It starts only after session B has checked these files. The reasons are in the [trial's results](../kv-cache-compression/RESULTS-TRIAL.md).

Only Gemma 4 26B and Qwen 3.6, and only with the cache not squeezed. So nothing here can tell us, or tempt us with, what squeezing does.

## 1. Counting: does it stay?

- 59 new questions on 5 texts: the trial's three texts and two more. The main run gives those two up. One line is added: "Reply with that one line only. Do not write a list, your working or anything else."
- **What guessing gets:** 22.9 of 59 on average [C]. That is one of the named labels, one of two named users, or a coin for "more or less common". 10 questions name no choices and count as 0.
- **It stays only if both models get at least 35 of 59 right.** That is guessing plus 20 points. Pure guessing gets there far less than once in 100 tries [C].
- **If one model gets fewer, counting goes for good,** for all models. No third form is tried.
- An answer longer than 128 word pieces is wrong, "cut off".

## 2. Codes: which level?

- 4 codes in one question, and 8 codes in one question, 15 questions each. Right means all codes and no other. The order doesn't matter. We don't check which code the model puts beside which name.
- 16 codes are asked only of a model that gets all 15 right at 8.
- No code here also stands in the trial or in the main run. The program that makes the questions stops if one does.
- "Good" is 3 to 14 of 15, as in the trial. "Too easy" is 15. "Too hard" is under 3.
- **We take the first level that is good for at least one model and too hard for none.** If there is none, the code task goes, and its time goes to chains and tool calls.

## 3. Chains: is 1,024 enough?

- The 6 questions that one of the two models did not finish at 512 are asked again with 1,024.
- **At most 1 of 6 cut off for each model: 1,024 stays.** More: 2,048, with the new price shown to the coordinating session.
- These 6 are never used in the main run.
- A look, no rule: does each answer begin with the same text as in the trial? That would show the same result on another start.

## 4. Marking

- **Before or after a date:** "more common after the day" now counts as "less common before the day". The side behind "than" or "compared to" is the other side, wherever the day stands. If only the other side is named, the claim is about the first one.
- Everything else is marked as in the trial.

## 5. Memory

After the 8 codes and before the 16, the program is started without any question: 8,192 and 262,144 places, each at all three sizes. A slow download can then cost us the 16 codes, but not these figures. The card is also read right before the first question. We save what it says it needs, and what the card says. This checks the sums in [MEMORY-SAVED.md](MEMORY-SAVED.md). If a measured cache size differs from the sum, the sum is wrong and gets repaired.

## 6. Stop

- The same as in the trial: another card than L40S, another cache type, a wrong checksum, thinking in an answer, or a reused cache.
- Lost by our own fault: asked again before anything counts.
- At most one second try, and only if the total stays under 1 dollar.

**No score from the retest is published as a result.**

## What follows from it for the main run

- **If counting goes,** its money goes to new tool call and chain questions, so that the smallest loss comes back to about 5 points. The numbers are fixed before the main run and shown to the coordinating session.
- **The main run gives up two counting texts,** listed in data/used-in-retest.json. 7 questions in its present list use them, so the list is made again if counting stays. That program also has to stop if a code is used twice.
- **The main run starts only on the author's yes.**
