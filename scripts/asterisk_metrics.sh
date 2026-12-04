#!/bin/bash

set -o pipefail
export LC_ALL=C

OUTPUT=$(/usr/sbin/asterisk -rx "core show channels") || exit 1

case "$1" in
    active_calls)
        echo "$OUTPUT" | awk '/^[0-9]+ active calls?$/ {print $1}'
        ;;
    active_channels)
        echo "$OUTPUT" | awk '/^[0-9]+ active channels?$/ {print $1}'
        ;;
    calls_processed)
        echo "$OUTPUT" | awk '/^[0-9]+ calls? processed$/ {print $1}'
        ;;
    *)
        echo "Invalid metric" >&2
        exit 1
        ;;
esac
