#!/bin/bash
# llama_tuned.sh - Qwen4 on llama.cpp b13707 with -b/-ub 2048: 4 agent tasks + repeats of treasure/expense. Prod restored by trap.
# Same files, sampling, reasoning (high) and 45 min limit as round2.sh PHASE B2; differences: build b13707, batch 2048.
E=~/model-eval; L=$E/llama_tuned.log; TO=2700
T=~/hermes-runner/llm/bench/test_serve.sh
S=~/.local/share/strata/Strata-data/models/qwen4-35b-a3b
BIN=~/hermes-runner/llm/bin/b13707/x-llama-b13707-bin-ubuntu-cuda-13.5-x64/llama-b13707
log() { echo "=== $(date +%H:%M:%S) $*" >> $L; }
run() { [ -d $E/$1 ] || $E/prep.sh $1 >/dev/null; log "$1 $2 start"; $E/run_task.sh $1 $2 qwen4-35b-a3b 8099 high $TO >/dev/null 2>&1 < /dev/null; log "$1 $2 end: $(tail -1 $E/$1/$2/run.log)"; }
trap 'log "restoring prod"; ssh macs4 "$T stop" < /dev/null >> $L 2>&1; log TUNED_DONE' EXIT
ssh macs4 "LLAMA_BIN_DIR=$BIN $T start-llama -m $S/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf --ple $S/Qwen4-35B-A3B-UD-Q6_K_XL-00002-of-00002.gguf --alias qwen4-35b-a3b -c 131072 -np 1 -fa on -ctk q8_0 -ctv q8_0 -t 8 --no-mmproj --jinja -b 2048 -ub 2048 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.01 --presence-penalty 1.5" < /dev/null 2>&1 | tail -1 >> $L
ssh macs4 'for p in $(nvidia-smi --query-compute-apps=pid --format=csv,noheader); do readlink /proc/$p/exe; tr "\0" " " < /proc/$p/cmdline | grep -oE "\-ub [0-9]+"; done' < /dev/null >> $L
for t in treasure expense sheet pagoda; do run qwen4-llama-tuned $t; done
for t in treasure expense; do run qwen4-llama-tuned-r2 $t; done
