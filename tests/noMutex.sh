#!/usr/bin/env bash

expected="LOG: the program exited with code 0
Passed"

bash $(dirname "$(readlink -f "$0")")/_template.sh $(basename "$0") "${expected}" "cpp"
