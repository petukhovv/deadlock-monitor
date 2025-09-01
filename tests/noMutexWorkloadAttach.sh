#!/usr/bin/env bash

expected="LOG: deadlock not found, next attempt in 5 second...
LOG: the program exited with code 0
Passed"

bash $(dirname "$(readlink -f "$0")")/_template.sh noMutexWorkload.sh "${expected}" "cpp" attach-to
