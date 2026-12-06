#!/usr/bin/env bash
set -euo pipefail

if (( $# > 2 )); then
    echo 'Usage: bash sim/run.sh [ms2|ms1] [all|1|2|3]' >&2
    exit 2
fi

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
version=${1:-ms2}

case "$version" in
    ms2) design="$root" ;;
    ms1) design="$root/milestones/ms1-baseline" ;;
    *) echo 'Choose ms2 or ms1.' >&2; exit 2 ;;
esac

case "${2:-all}" in
    all) cases=(1 2 3) ;;
    1|2|3) cases=("$2") ;;
    *) echo 'Choose all, 1, 2, or 3.' >&2; exit 2 ;;
esac

if ! command -v iverilog >/dev/null || ! command -v vvp >/dev/null; then
    echo 'Install Icarus Verilog (iverilog and vvp) and run again.' >&2
    exit 1
fi

top=tb_flash_attention_top
for test_case in "${cases[@]}"; do
    run_dir="$root/build/$version/tc$test_case"
    mkdir -p -- "$run_dir"

    prefix="fa_tc${test_case}"
    for kind in Q K V O_flash; do
        cp -- "$root/sim/vectors/${prefix}_${kind}.txt" "$run_dir/"
    done

    iverilog -g2012 -s "$top" -o "$run_dir/$top.vvp" \
        "-P$top.Q_FILE=\"./${prefix}_Q.txt\"" \
        "-P$top.K_FILE=\"./${prefix}_K.txt\"" \
        "-P$top.V_FILE=\"./${prefix}_V.txt\"" \
        "-P$top.O_FILE=\"./${prefix}_O_flash.txt\"" \
        "$design"/rtl/*.sv "$design/sim/$top.v"

    printf '%s TC%s\n' "$version" "$test_case"
    if ! (cd -- "$run_dir" && vvp "./$top.vvp") > "$run_dir/simulation.log" 2>&1; then
        tail -n 16 "$run_dir/simulation.log" >&2
        exit 1
    fi
    awk '/^PASS  / { print; passed = 1 } /Total \(start->done\)/ { print } END { exit !passed }' \
        "$run_dir/simulation.log"
done
