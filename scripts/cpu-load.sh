#!/bin/bash
# Artificial CPU load for robustness tests: start N busy loops, print their PIDs, stop them with: kill <pids>
# Usage: cpu-load.sh <n> <seconds>
n=${1:-3}; secs=${2:-600}
# children must not keep stdout open, or $(cpu-load.sh ...) never returns (that hung a test once)
for i in $(seq "$n"); do timeout "$secs" sh -c 'while :; do :; done' >/dev/null 2>&1 </dev/null & echo $!; done
