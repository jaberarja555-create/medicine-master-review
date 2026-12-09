#!/bin/bash
# Copy the built Medicine book (docs/) into SMRA, which serves it at https://studentmasterreview.com/books/medicine/
# (ishrah/functions/books/[[path]].js LOCAL; owner, 9 Dec 2026). Usage: tools/to_smra.sh <obstetrics repo checkout on the SMRA branch>
set -e
SRC=$(cd "$(dirname "$0")/.." && pwd)/docs; DST="${1:?SMRA checkout}"/ishrah/bk/medicine
rm -rf "$DST"; mkdir -p "$DST"; cp -r "$SRC"/. "$DST"/
echo "copied $(find "$DST" -type f | wc -l) files ($(du -sh "$DST" | cut -f1)) to $DST"
