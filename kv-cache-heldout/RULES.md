> Edited copy: names of sessions, computer paths or account details were changed. The SHA256 of the original is in MANIFEST.tsv.

# Held Out Lab's test on our card: rules, fixed before the first answer

27 December 2026, session A. **It runs last, after the main run, and only on the author's yes.** [C] calculated, [G] a guess.

## Why

Held Out Lab tested the same Gemma 4 26B file in October: 66 of 96 right without squeezing, 63 at 8 bit, "not resolved" by their rule. That was on a Mac with an older llama.cpp. They did not measure 4 bit on Gemma. We ask the same questions on an L40S, and add 4 bit.

## What is the same as theirs

- **The 96 questions, their order and the seed of each.** Four documents for each of three lengths: about 4,300, 17,800 and 54,500 word pieces. 8 questions on each document.
- **Their settings:** 65,536 places, temperature 1.0, top_p 0.95, top_k 64, min_p 0.05, thinking off, up to 8,192 for an answer. A document is read once, its other 7 questions reuse it.
- **The same model file,** checked by its checksum.
- **Their marking, their ranges and their rule.** Four programs from their page are in heldoutlab/, unchanged (MIT licence, the questions CC BY 4.0). Their own saved answers give their own published result with our summary, to the last figure.

## What is different

- The card, and llama.cpp build b13368 instead of b10964.
- We add 4 bit.
- Four settings of ours that don't touch the answers: no copy of older documents in the machine's memory, no automatic fitting, loading without a file map, a longer start log.

## What counts

1. **Their rule, for 8 bit and for 4 bit:** "not free" if the loss at any length is 10 points or more and its 95% range leaves out zero. "No loss found" if it is at most 5 at every length and at most 3 together. Otherwise "not resolved".
2. **A length where the unsqueezed cache gets under 25% right** is left out of the verdict, as in theirs. They had 31% at the longest.
3. **Their noise step:** 32 questions of the middle length again, not squeezed, with another seed.
4. **It is not part of our six main results.** 96 questions are few. In their test the range at 8 bit was minus 3 to plus 8 points.
5. **A reply that llama.cpp can't read** is wrong, as in theirs, and the number is shown.
6. **No claim that our score proves theirs right or wrong.** With temperature 1.0, another card and another version give other answers. We show both side by side.

## What this can show

Made-up runs of their rule by session B [C], if 15% of the answers change by chance [G]. In their own test it was 7%.

| What is true | "Not free" | "No loss found" | "Not resolved" |
|---|---|---|---|
| No loss | 9% | 43% | 48% |
| 5 points lost at every length | 34% | 11% | 55% |
| 10 points lost at every length | 69% | 1% | 30% |
| 10 points lost, only at the longest | 38% | 12% | 50% |

- **"Not free" can come by chance,** up to about 1 time in 10 for each size, and we look at two sizes.
- **"No loss found" is no proof** that nothing is lost. A real loss of 5 points gets it about 1 time in 10.
- **"Not resolved" is often the most likely result,** also when nothing is lost.
- The ranges rest on 4 texts for each length. That is very few, so they may be too narrow.
- **If this test and our main run disagree about Gemma, the main run counts.** It has 560 questions.
- **If the longest texts fall under 25%** (about 1 time in 6, if their 31% is also our true rate), this sentence goes next to the verdict: "This says nothing about the longest texts, where a loss is most likely."

## Checks

- The number of word pieces read has to be the same as theirs for all 96 questions. If not, the chat form has changed between the versions. Then we say so, and it is no longer a repeat.
- Each of the three sizes should read 12 whole documents. More means that the reuse doesn't work, and the run gets slower and dearer.
- The server's own standard settings are saved at every start, because the two versions may differ where nobody sets a value.
- Thinking in an answer: stop. Wrong card, wrong cache type, wrong checksum: the program stops by itself.
- Lost by our own fault: asked again before a verdict, if there is money for it.

## Money and time

- About 40 minutes and 1.60 dollars [C from their answer lengths and our speeds, a guess for the longest texts]. **At most 2.50,** by the time limit.
- **Order:** not squeezed, 4 bit, 8 bit, noise. If the time runs out, the part that nobody has measured is there. A size with missing answers gets no verdict, and the article says that the time ran out.
- Together with the main run at most 20 dollars. If the main run leaves less than 2.50, stop and ask the coordinating session.

## What the article has to say

Their name and link, the licence of the questions, that they were first, and that ours is a repeat with 4 bit added.
