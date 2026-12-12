#!/usr/bin/env bash
# Diagnostic shell implementation. Requires Bash 5 and EPOCHREALTIME.
set -u
export LC_ALL=C
if [[ $1 == loop ]]; then
    n=$2
    seed=$3
else
    mapfile -t data < "$2"
fi
for (( sample=0; sample<${!#}; sample++ )); do
    start=$EPOCHREALTIME
    if [[ $1 == loop ]]; then
        s=$seed
        checksum=0
        for (( i=0; i<n; i++ )); do
            ((s=((((s<<5)|(s>>27))^i)+0x9e3779b9)&0xffffffff, checksum^=s))
        done
        result=("$checksum")
    else
        result=()
        for (( k=0; k<128; k++ )); do result[k]=0; done
        for row in "${data[@]}"; do
            [[ $row =~ ^([0-9][0-9])$'\t'([-+])([0-9]{6})$ ]] || exit 1
            ((k=2*10#${BASH_REMATCH[1]}, v=10#${BASH_REMATCH[3]}))
            (( k<128 )) || exit 1
            [[ ${BASH_REMATCH[2]} == - ]] && ((v=-v))
            ((result[k]++, result[k+1]+=v))
        done
    fi
    end=$EPOCHREALTIME
    echo "$(( (${end/./}-${start/./}) * 1000 ))" "${result[@]}"
done
