#!/usr/bin/env bash

expected="LOG: program terminated with SIGABRT
Passed"

bash $(dirname "$(readlink -f "$0")")/_template.sh $(basename "$0") "${expected}" "cpp"
