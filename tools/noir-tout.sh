#!/bin/bash
# tools/noir-tout.sh SITES.txt DOSSIER [options de noir.py] : trois parts à la fois, puis DOSSIER/tout.tsv
# 12 pages en même temps au plus : à 32, la Livebox sature et une page sur trois rate
set -u
ici=$(cd "$(dirname "$0")" && pwd)
sites=$1 dossier=$2
shift 2
mkdir -p "$dossier"
total=$(grep -c ^http "$sites")
for i in 0 1 2; do
  timeout 290 uv run -q --no-project --with playwright --with pillow --with numpy \
    "$ici/noir.py" "$sites" "$dossier/$i.tsv" --part "$i/3" --pages 4 --photos "$dossier/photos" "$@" 2>"$dossier/$i.err" &
done
while [ -n "$(jobs -rp)" ]; do
  sleep 3
  [ -n "${CALCUL_AVANCEMENT:-}" ] && echo "$(cat "$dossier"/[0-2].tsv 2>/dev/null | wc -l) $total ~150 sites regardés" >"$CALCUL_AVANCEMENT"
done
cat "$dossier"/[0-2].tsv >"$dossier/tout.tsv"
wc -l <"$dossier/tout.tsv"
