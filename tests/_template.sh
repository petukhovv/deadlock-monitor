#!/usr/bin/env bash

SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"

filename="$1"
expected="$2"
lang="$3"
mode="$4"
tail_size=$(echo "${expected}" | wc -l)
test_name="${filename%.*}"

if [[ "$mode" == "attach-to" ]]; then
  output_name="${test_name}_attach.out"
else
  output_name="${test_name}.out"
fi

gcc ${SCRIPT_DIR}/../samples/${test_name}.${lang} -lstdc++ -lpthread -lm -o ${SCRIPT_DIR}/${output_name}

if [[ "$mode" == "attach-to" ]]; then
  ${SCRIPT_DIR}/${output_name} &
  program_pid=$!
  sleep 2s
  actual_full=$(python ${SCRIPT_DIR}/../deadlock_monitor.py attach-to ${program_pid} verbose)
  if ps -p $program_pid > /dev/null
  then
    kill -9 $program_pid
  fi
  wait $! 2>/dev/null
else
  actual_full=$(python ${SCRIPT_DIR}/../deadlock_monitor.py run-with ${SCRIPT_DIR}/${output_name} verbose)
fi
actual=$(echo "${actual_full}" | tail -${tail_size})
rm ${SCRIPT_DIR}/${output_name}

[ "$expected" = "$actual" ] && echo "SUCCESS" || echo "FAILURE

ACTUAL RESULT:

===================================
${actual_full}
==================================="