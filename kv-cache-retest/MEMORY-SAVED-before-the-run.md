# When is squeezing the cache worth it?

27 December 2026. For llama.cpp build b13368, one user at a time, and exactly the model files of our study. [M] measured by us, [C] calculated.

## The short answer

- **Older models built like Qwen3 8B: yes, it can decide whether a long text fits.** On an 8 GB card the longest text goes from about 11,000 word pieces to about 38,000 at 4 bit [C].
- **Gemma 4 26B: hardly ever, for one user.** On a 24 GB card the full 262,144 already fit unsqueezed [C].
- **Qwen 3.6 35B: only for very long texts on a 24 GB card.** Unsqueezed it reaches about 160,000 to 166,000. At 8 bit the full 262,144 fit, but with only about 290 to 510 MiB to spare, which a screen can use up. At 4 bit about 1,600 to 1,800 MiB are left [C].

**The figures for 262,144 are open until the retest has measured them.** The working space probably grows with the length. The source of llama.cpp has one table that alone needs 256 MiB there, against 36 MiB at 36,864.

These are sums with 530 MiB for the driver and nothing for the screen or other programs. A screen on the same card takes some of it away. With several users at once, each needs a cache of its own, and the saving counts that many times.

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

Everything the card holds: model, cache, fixed state, working space, driver. The working space grows by 20 to 96 MiB when the cache is squeezed, so a little of the saving is lost.

| Model | Places for text | Card, unsqueezed | Saved at 8 bit | Saved at 4 bit | 4 bit, share |
|---|---|---|---|---|---|
| Qwen3 8B | 8,192 | 7,744 | 444 | 732 | 9% |
| | 32,768 | 11,200 | 2,064 | 3,216 | 29% |
| | **36,864 [M]** | **11,748** | not measured | **3,624** | **31%** |
| | 40,960, its maximum | 12,352 | 2,604 | 4,044 | 33% |
| Gemma 4 26B | 8,192 | 17,318 | 135 | 250 | 1% |
| | 32,768 | 17,798 | 360 | 595 | 3% |
| | **36,864 [M]** | **17,875** | **380** | **634** | **4%** |
| | 131,072 | 19,718 | 1,260 | 1,975 | 10% |
| | 262,144, its maximum | 22,278 | 2,460 | 3,815 | 17% |
| Qwen 3.6 35B | 8,192 | 21,484 | 55 | 95 | 0.4% |
| | 32,768 | 21,964 | 280 | 440 | 2% |
| | **36,864 [M]** | **22,051** | **312** | **492** | **2%** |
| | 131,072 | 23,884 | 1,180 | 1,820 | 8% |
| | 262,144, its maximum | 26,444 | 2,380 | 3,660 | 14% |

All figures in MiB. Rows without [M] are calculated. The sums hit the measured rows within 30 MiB. The working space at other lengths is taken as the same as at 36,864, which is probably too low for the longest texts: up to about 220 MiB more at 262,144 [C]. That changes the size of the whole, hardly the saving. The retest measures 8,192 and 262,144 on the two larger models and corrects these rows.

Qwen3 8B can't be used at 131,072: its maximum is 40,960.

## How the sum goes

Layers that keep the whole text × width × 2 (two kinds of numbers) × places × bytes. Bytes for one number: 2 unsqueezed, 1.0625 at 8 bit, 0.5625 at 4 bit. The width is heads × size: 8 × 128 for Qwen3 8B, 2 × 512 for Gemma, 2 × 256 for Qwen 3.6.
