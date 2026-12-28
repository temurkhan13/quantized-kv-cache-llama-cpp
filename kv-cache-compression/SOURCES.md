# Where the questions come from

| Set | Version | Licence | File here |
|---|---|---|---|
| Oolong-synth | `oolongbench/oolong-synth`, revision `81d2f8d9349f6ff329d695f9be494051e9f05cb9`, the 24 small files, lengths 8,192, 16,384 and 32,768, answer types label, comparison and user | MIT | `sources/oolong_8_16_32k.jsonl`, 1,023 rows from 56 texts |
| BFCL | `ShishirPatil/gorilla`, commit `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8` | Apache 2.0 | `sources/bfcl_*.json`, and the checker unchanged in `vendor/`, with small stand-ins for the parts it only needs for other languages |
| RULER | `NVIDIA/RULER`, commit `db43f92ff634bbce1c33d1fb15858aec4bba509a` | Apache 2.0 | Wording in `ruler.py`, own generator |
| GSM8K | `openai/gsm8k`, revision `740312add88f781978c0658806c59bc2815b9866` | MIT | `sources/gsm_*.jsonl` |
| Tokenizers, to measure lengths | `unsloth/gemma-4-26B-A4B-it` at `60941ad6341d0b7af91277ff25c4175f08b56819`, `Qwen/Qwen3.6-35B-A3B` at `345d467b117d1fd5eda9b879a5988de9ae5f47a7`, `Qwen/Qwen3-8B` at `b968826d9c46dd6066d109eabc6255188de91218` | | not kept here |

`00_fetch_sources.sh` gets everything again at these versions, `01` and `02` make the same questions from it. Of the 56 Oolong texts one question is missing, because it sits in a file of 371 MB.
