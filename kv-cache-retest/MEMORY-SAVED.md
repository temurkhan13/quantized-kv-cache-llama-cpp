# When is squeezing the cache worth it?

27 December 2026, corrected after the retest. For llama.cpp build b13368, one user at a time, and exactly the model files of our study. [M] measured by us, [C] calculated.

## The short answer

- **Models built like Qwen3 8B: yes, it can decide whether a long text fits.** On an 8 GB card the longest text goes from about 11,000 word pieces to about 21,000 at 8 bit and about 38,000 at 4 bit [C].
- **Gemma 4 26B: hardly ever, for one user.** Unsqueezed, its maximum of 262,144 needs 22,463 MiB [M]. A 24 GB card has 24,576.
- **Qwen 3.6 35B: only for very long texts on a 24 GB card.** Unsqueezed it reaches about 160,000, at 8 bit about 250,000 [C]. Its maximum of 262,144 needs 24,705 MiB at 8 bit, which is 129 too many, and 23,425 at 4 bit, which fits [M].

These lengths leave nothing for a screen or other programs on the same card. With several users at once, each needs a cache of its own, and the saving in the cache counts that many times.

**Corrected:** before the retest this page said that Qwen 3.6 reaches its maximum at 8 bit on 24 GB. It doesn't, by a little. The working space was the reason, see below.

## Why it differs so much

The cache keeps numbers for every word piece, but only in the layers that look back at the whole text.

| Model | Layers | Layers that keep the whole text | What the others do | Cache for 1,000 word pieces, unsqueezed |
|---|---|---|---|---|
| Qwen3 8B | 36 | all 36 | | 141 MiB |
| Gemma 4 26B | 30 | 5 | 25 look back only 1,024 word pieces. Their part stays at 300 MiB, however long the text is | 20 MiB |
| Qwen 3.6 35B | 40 | 10 | 30 keep one small fixed state, 63 MiB together. It is not squeezed | 20 MiB |

So the two newer models need about a seventh of the cache, although they are bigger. Most of the saving is already in how they are built.

Where this comes from: `config.json` of [Qwen3 8B](https://huggingface.co/Qwen/Qwen3-8B/blob/main/config.json), [Qwen 3.6](https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/config.json) and [Gemma 4](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json), and the start logs of our trial, which show the same layers and sizes.

## What it saves on the card

Everything the card holds: model, cache, fixed state, working space, driver.

| Model | Places for text | Card, unsqueezed | Saved at 8 bit | Saved at 4 bit | 4 bit, share |
|---|---|---|---|---|---|
| Qwen3 8B | 8,192 | 7,692 | 556 | 844 | 11% |
| | 32,768 | 11,172 | 2,080 | 3,232 | 29% |
| | **36,864 [M]** | **11,748** | not measured | **3,624** | **31%** |
| | 40,960, its maximum | 12,332 | 2,588 | 4,028 | 33% |
| Gemma 4 26B | **8,192 [M]** | **17,253** | **198** | **312** | **2%** |
| | 32,768 | 17,758 | 365 | 600 | 3% |
| | **36,864 [M]** | **17,875** | **380** | **634** | **4%** |
| | 131,072 | 19,774 | 881 | 1,596 | 8% |
| | **262,144, its maximum [M]** | **22,463** | **1,564** | **2,918** | **13%** |
| Qwen 3.6 35B | **8,192 [M]** | **21,433** | **70** | **110** | **0.5%** |
| | 32,768 | 21,937 | 288 | 448 | 2% |
| | **36,864 [M]** | **22,051** | **312** | **492** | **2%** |
| | 131,072 | 23,953 | 996 | 1,636 | 7% |
| | **262,144, its maximum [M]** | **26,641** | **1,936** | **3,216** | **12%** |

All figures in MiB. Rows without [M] are calculated. The same sum gives the measured starts at 8,192 and 262,144 within 7 MiB. The rows for 36,864 were read after the questions, which adds about 34 MiB.

Qwen3 8B can't be used at 131,072: its maximum is 40,960.

## Squeezing needs working space too

The program needs room to work, and that room grows with the length. It grows faster when the cache is squeezed [M]:

| Working space, MiB | 8,192 | 36,864 | 262,144 |
|---|---|---|---|
| Gemma, unsqueezed | 153 | 181 | 401 |
| Gemma, 8 bit or 4 bit | 153 | 261 | 1,361 |
| Qwen 3.6, unsqueezed | 120 | 148 | 368 |
| Qwen 3.6, 8 bit or 4 bit | 120 | 168 | 828 |

So at 262,144 Gemma's cache shrinks by 2,541 MiB at 8 bit, but the card only gets 1,564 back. Whoever counts only the cache promises too much. For Qwen3 8B we have one length only, so its growth is taken from Gemma, a guess that changes its rows by a few MiB.

## How the sum goes

Layers that keep the whole text × width × 2 (two kinds of numbers) × places × bytes. Bytes for one number: 2 unsqueezed, 1.0625 at 8 bit, 0.5625 at 4 bit. The width is heads × size: 8 × 128 for Qwen3 8B, 2 × 512 for Gemma, 2 × 256 for Qwen 3.6.
