#!/bin/bash
# tools/noir-essai.sh NOM URL… : quelques pages avec Stylus téléphone, sur le PC fixe ; résultats et planche dans NOM/
set -u
ici=$(cd "$(dirname "$0")" && pwd)
nom=$1
shift
mkdir -p "$nom"
n=0
for u in "$@"; do
  echo "$u" >"$nom/$n.txt"
  timeout 50 uv run -q --no-project --with playwright --with pillow --with numpy \
    "$ici/noir.py" "$nom/$n.txt" "$nom/$n.tsv" --pages 1 --attente "${ATTENTE:-7000}" ${FORCE:+--force} --photos "$nom" 2>"$nom/$n.err" &
  n=$((n + 1))
done
wait
cut -c1-220 "$nom"/*.tsv
montage -label "%t" "$nom"/*.jpg -tile 7x -geometry 270x524+4+4 -background "#444" "$nom.planche.jpg"
