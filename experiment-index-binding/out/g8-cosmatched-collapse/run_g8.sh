#!/bin/sh
# Task B. G7 dose ladder + --cosine-ref A_letter. Alphas copied verbatim from each
# G7 cell's provenance.config.alphas. Strictly sequential, one GPU job at a time.
set -e
cd "[redacted for release]/experiment-index-binding"
PY="[redacted for release]/[redacted for release]/[redacted for release]/Scripts/python.exe"
export HF_HUB_DISABLE_SYMLINKS=1
export HF_HUB_OFFLINE=1
O=out/g8-cosmatched-collapse
M=Qwen/Qwen2.5-VL-3B-Instruct

run () { # $1 outname $2 inject $3 layer $4 alphas
  echo "=== START $1 $(date -u +%FT%TZ) ==="
  "$PY" run_contrastive.py --set out/sets/distinct-60 --outdir "$O/$1" \
    --model "$M" --canvas 448 --layers "$3" --inject "$2" --cosine-ref A_letter \
    --alphas="$4" > "$O/$1.log" 2>&1
  echo "=== DONE $1 $(date -u +%FT%TZ) ==="
}

run A_identity-L27 A_identity 27 "-1.16124,-0.967698,-0.774159,-0.645132,-0.516106,-0.412885,-0.335469,-0.270956,0,0.270956,0.335469,0.412885,0.516106,0.645132,0.774159,0.967698,1.16124"
run A_identity-L29 A_identity 29 "-1.20309,-1.00258,-0.802063,-0.668386,-0.534709,-0.427767,-0.347561,-0.280722,0,0.280722,0.347561,0.427767,0.534709,0.668386,0.802063,1.00258,1.20309"
run A_identity-L31 A_identity 31 "-0.916898,-0.764081,-0.611265,-0.509388,-0.40751,-0.326008,-0.264882,-0.213943,0,0.213943,0.264882,0.326008,0.40751,0.509388,0.611265,0.764081,0.916898"
run B1-L27 B1 27 "-1.28374,-1.06979,-0.855829,-0.71319,-0.570552,-0.456442,-0.370859,-0.29954,0,0.29954,0.370859,0.456442,0.570552,0.71319,0.855829,1.06979,1.28374"
run B1-L29 B1 29 "-1.31074,-1.09228,-0.873825,-0.728188,-0.58255,-0.46604,-0.378658,-0.305839,0,0.305839,0.378658,0.46604,0.58255,0.728188,0.873825,1.09228,1.31074"
run B1-L31 B1 31 "-0.98296,-0.819133,-0.655307,-0.546089,-0.436871,-0.349497,-0.283966,-0.229357,0,0.229357,0.283966,0.349497,0.436871,0.546089,0.655307,0.819133,0.98296"
echo "ALL SIX DONE"
touch "$O/BATTERY_COMPLETE"
