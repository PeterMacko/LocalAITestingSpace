#!/bin/bash
# round2.sh - Opus-suggested follow-up runs. Log: ~/model-eval/round2.log
# A: Qwen4 Strata repeats on prod (no downtime)
# B: prod DOWN: Cascade-3 repeats + sheet, Qwen4 on llama.cpp (4 tasks), Inkling camera on extra days
# Prod is restored by the EXIT trap whatever happens.
E=~/model-eval; L=$E/round2.log; TO=2700
T=~/hermes-runner/llm/bench/test_serve.sh
S=~/.local/share/strata/Strata-data/models/qwen4-35b-a3b
log() { echo "=== $(date +%H:%M:%S) $*" | tee -a $L; }
run() { # MODEL TASK ID PORT REASONING
  [ -d $E/$1 ] || $E/prep.sh $1 >/dev/null
  log "$1 $2 start"; $E/run_task.sh $1 $2 "$3" $4 "$5" $TO >/dev/null 2>&1; log "$1 $2 end: $(tail -1 $E/$1/$2/run.log)"; }
restore() { log "restoring prod"; ssh macs4 "$T stop" | tee -a $L; }

log "PHASE A: Qwen4 Strata repeats (prod :8080)"
for r in r2 r3; do for t in treasure expense; do run qwen4-$r $t qwen4-35b-a3b 8080 ""; done; done

trap restore EXIT
log "PHASE B1: Cascade-3 (llama.cpp b13559, NVIDIA sampling temp 1.0 top_p 0.95 top_k 0 min_p 0)"
ssh macs4 "$T start-llama -m ~/hermes-runner/llm/models/cascade3/Patriot-Nemotron-Cascade-3-30B-A3B-IQ4_NL.gguf --alias cascade3 -c 131072 -b 2048 -ub 1024 -ngl 99 -np 1 -ot 'token_embd\.weight=CPU,blk\.\d+\.ffn_.*_exps\.weight=CPU' -lm none --moe-cache-mib 1500 --moe-cache-cpu-share 1.0 -t 8 -fa on --jinja -fit off --temp 1.0 --top-p 0.95 --top-k 0 --min-p 0" | tail -1 | tee -a $L
for r in r2 r3; do for t in treasure expense; do run cascade3-$r $t cascade3 8099 ""; done; done
run cascade3 sheet cascade3 8099 ""

log "PHASE B2: Qwen4 on llama.cpp b13559 (same GSQ IQ3_XXS + Q6_K_XL engram as Strata, sampling of qwen4-llm.service, reasoning high)"
ssh macs4 "$T start-llama -m $S/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf --ple $S/Qwen4-35B-A3B-UD-Q6_K_XL-00002-of-00002.gguf --alias qwen4-35b-a3b -c 131072 -np 1 -fa on -ctk q8_0 -ctv q8_0 -t 8 --no-mmproj --jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.01 --presence-penalty 1.5" | tail -1 | tee -a $L
for t in treasure expense sheet pagoda; do run qwen4-llama $t qwen4-35b-a3b 8099 high; done

log "PHASE B3: Inkling camera on extra days"
ssh macs4 "$T start ~/.local/share/strata/install/strata-inkling-2-mini-sq-15.json" | tail -1 | tee -a $L
export LLM_API_KEY=$(ssh macs4 'grep -oP "STRATA_API_KEY=\K.*" ~/hermes-runner/llm/strata.env' | tr -d '"')
for d in 2026-12-19 2026-12-20 2026-12-18; do
  log "inkling camera $d"; python3 $E/camera/car_compare.py ask $d inkling http://192.168.88.156:8099/v1/chat/completions inkling-2-mini-sq-15 low >> $E/camera/inkling_round2.log 2>&1; done
restore; trap - EXIT

log "PHASE C: Qwen4 camera on extra days (prod)"
for d in 2026-12-19 2026-12-20 2026-12-18; do
  log "qwen4 camera $d"; python3 $E/camera/car_compare.py ask $d qwen4 http://192.168.88.156:8080/v1/chat/completions qwen4-35b-a3b low >> $E/camera/qwen4_round2.log 2>&1; done
log "ROUND2_DONE"
