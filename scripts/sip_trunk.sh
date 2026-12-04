#!/bin/bash

set -o pipefail
export LC_ALL=C

case "$1" in
    dhaka) TRUNK="trunk-dhaka" ;;
    sylhet) TRUNK="trunk-sylhet" ;;
    *) exit 1 ;;
esac

OUTPUT=$(/usr/sbin/asterisk -rx "pjsip show contacts") || exit 1

echo "$OUTPUT" | awk -v trunk="$TRUNK" '
BEGIN {status=2}
$1=="Contact:" && index($2,trunk "/")==1 {
    if ($4=="Avail") status=1
    else if ($4=="Unavail") status=0
}
END {print status}'
