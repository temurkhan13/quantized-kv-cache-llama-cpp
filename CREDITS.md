# Where things come from, and their licences

| What | From | Licence | Changed? |
|---|---|---|---|
| 430 tool questions and their right answers, and those in the trials | [Berkeley Function Calling Leaderboard](https://github.com/ShishirPatil/gorilla) (BFCL v4), commit `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8` | Apache 2.0, `LICENSES/BFCL-Apache-2.0.txt` | Yes. The question and the right answer are BFCL's. More tools from BFCL's other questions were added to each list, and the tools are written in the form that llama.cpp's server takes |
| The checker for tool calls, in `vendor/bfcl_eval/` | The same | Apache 2.0 | `ast_checker.py` and `type_mappings.py` are unchanged. `enums.py`, `model_config.py`, `java_type_converter.py` and `js_type_converter.py` were replaced by short stand-ins for this study |
| The wording of the chain and code questions, in `ruler.py` | [NVIDIA RULER](https://github.com/NVIDIA/RULER), commit `db43f92ff634bbce1c33d1fb15858aec4bba509a` | Apache 2.0, `LICENSES/RULER-Apache-2.0.txt` | Yes. The names, values and codes were made for this study, with 4 chains in a text instead of 1, and without RULER's beginning of the answer |
| 100 school maths questions in the first trial | [GSM8K](https://huggingface.co/datasets/openai/gsm8k), revision `740312add88f781978c0658806c59bc2815b9866` | MIT, `LICENSES/GSM8K-MIT.txt` | Examples and an instruction were added around each question |
| 96 questions and their texts for the second test on Gemma, and Held Out Lab's own answers | [Held Out Lab](https://heldoutlab.substack.com/p/i-tested-the-q8_0-kv-cache-is-free) | CC BY 4.0 | The texts are unchanged, put into the form that my script sends |
| The programs in `kv-cache-heldout/heldoutlab/harness/` | The same | MIT, `LICENSES/HeldOutLab-MIT.txt` | Unchanged |
| Their pages `README.md` and `PREREG.md`, in `kv-cache-heldout/heldoutlab/` | The same | From their public repository, which names MIT for the code and CC BY 4.0 for texts and results | Unchanged |

Everything else, my scripts, texts, marks and results, is by Temur Khan under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The answers were written by the models named in `models.json`, whose files are marked Apache 2.0 on Hugging Face.
