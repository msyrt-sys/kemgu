#!/bin/sh
set -eu
betik=$(realpath -- "$0")
dizin=${betik%/*}
for secenek do
    if [ "$secenek" = "--kaldir" ]; then
        exec sh "$dizin/kurucu.sh" "$@"
    fi
done
exec python3 -IB -X utf8 "$dizin/bagla.py" "$@"
