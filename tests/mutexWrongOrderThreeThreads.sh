#!/usr/bin/env bash

expected="LOG: deadlock found
NOTICE: the target program keeps running
Failed"

bash $(dirname "$(readlink -f "$0")")/_template.sh $(basename "$0") "${expected}" "cpp"
