#!/bin/bash
# Gets the public sources at their fixed versions into the folder $1. About 100 MB, no model. Then:
#   <a Python with pyarrow> 01_export_parquet.py $1     (writes the lines into sources/)
#   py -3 02_make_trial_questions.py $1/tok             (needs the "tokenizers" package, writes data/)
set -e; mkdir -p "$1/pq" "$1/tok"; H=https://huggingface.co; G="curl -sfL --retry 5"
O=$H/datasets/oolongbench/oolong-synth/resolve/81d2f8d9349f6ff329d695f9be494051e9f05cb9/data
for i in 00 01 02 03 04 07 08 09 10 11 15 16 17 20 21 23 24 25 28 29; do $G $O/test-000$i-of-00041.parquet -o $1/pq/test-000$i-of-00041.parquet; done
for i in 0 1 2 3; do $G $O/validation-0000$i-of-00009.parquet -o $1/pq/validation-0000$i-of-00009.parquet; done
for s in train test; do $G $H/datasets/openai/gsm8k/resolve/740312add88f781978c0658806c59bc2815b9866/main/$s-00000-of-00001.parquet -o $1/gsm_$s.parquet; done
$G $H/unsloth/gemma-4-26B-A4B-it/resolve/60941ad6341d0b7af91277ff25c4175f08b56819/tokenizer.json -o $1/tok/tok_gemma.json
$G $H/Qwen/Qwen3.6-35B-A3B/resolve/345d467b117d1fd5eda9b879a5988de9ae5f47a7/tokenizer.json -o $1/tok/tok_qwen36.json
$G $H/Qwen/Qwen3-8B/resolve/b968826d9c46dd6066d109eabc6255188de91218/tokenizer.json -o $1/tok/tok_qwen3.json
B=https://raw.githubusercontent.com/ShishirPatil/gorilla/6ea57973c7a6097fd7c5915698c54c17c5b1b6c8/berkeley-function-call-leaderboard/bfcl_eval/data
for f in multiple live_multiple simple_python parallel_multiple; do $G $B/BFCL_v4_$f.json -o sources/bfcl_$f.json; done
for f in multiple live_multiple; do $G $B/possible_answer/BFCL_v4_$f.json -o sources/bfcl_answers_$f.json; done
