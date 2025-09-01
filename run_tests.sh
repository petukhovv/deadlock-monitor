#!/usr/bin/env bash

for file in $(find ./tests -type f)
do
    filename=$(basename -- "$file")
    if [[ ${filename:0:1} == "_" ]]; then continue; else echo "[ $(bash "$file") ] ${filename}"; fi
done