#!/bin/bash

set -o pipefail
export LC_ALL=C

OUTPUT=$(/usr/sbin/asterisk -rx "pjsip show contacts") || exit 1

if ! echo "$OUTPUT" | grep -q "Objects found:"; then
    exit 1
fi

registered() {
    echo "$OUTPUT" | awk -v ext="$1" '
    $1 == "Contact:" && index($2, ext "/") == 1 {
        found=1
    }
    END {print found+0}'
}

EXT2001=$(registered 2001)
EXT2002=$(registered 2002)

case "$1" in
    total)
        echo 2
        ;;
    registered)
        echo $((EXT2001 + EXT2002))
        ;;
    unregistered)
        echo $((2 - EXT2001 - EXT2002))
        ;;
    ext2001)
        echo "$EXT2001"
        ;;
    ext2002)
        echo "$EXT2002"
        ;;
    *)
        echo "Invalid metric" >&2
        exit 1
        ;;
esac
