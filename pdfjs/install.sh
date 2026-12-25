#!/usr/bin/env bash
# Style « Stylus magique » pour le lecteur PDF.js (copie non empaquetée de l'extension « PDF Viewer »).
# Ajoute magique-pdfjs.css juste après viewer.css, avec une mise à jour automatique (timer systemd)
# qui n'accepte que les commits signés par la clé ci-dessous.
# Remplace l'ancien thème de stylus-oled (oled-pdfjs.css) s'il est installé.
# Usage : curl -fsSL https://raw.githubusercontent.com/glime32/stylus-magique/main/pdfjs/install.sh | bash
set -euo pipefail

for outil in git ssh-keygen; do
  command -v "$outil" >/dev/null || { echo "Il manque $outil." >&2; exit 1; }
done

REPO="https://github.com/glime32/stylus-magique.git"
CLE='205535516+glime32@users.noreply.github.com namespaces="git" ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAICTn+ZHpqlhkboQnYS+K3OQ9G5a7kmb8gKBB4BoR0k8f'

trouver() {
  if [ -n "${PDFJS_DIR:-}" ]; then echo "$PDFJS_DIR"; return; fi
  for d in "$HOME/pdfjs-custom" "$HOME/extensions/pdfjs" "$HOME/extensions/pdfjs-custom"; do
    if [ -f "$d/content/web/viewer.html" ]; then echo "$d"; return; fi
  done
  # sinon : une copie non empaquetée (jamais celle du Web Store, rangée dans .../Extensions/)
  local f
  f=$(find "$HOME" -maxdepth 5 -path "$HOME/.cache" -prune -o -path '*/content/web/viewer.html' -print 2>/dev/null \
      | grep -v '/Extensions/' | head -n1 || true)
  if [ -n "$f" ]; then echo "${f%/content/web/viewer.html}"; fi
}

DIR=$(trouver)
if [ -z "$DIR" ] || [ ! -f "$DIR/content/web/viewer.html" ]; then
  echo "Lecteur PDF.js introuvable."
  echo "Relance avec son dossier : curl -fsSL ... | PDFJS_DIR=/chemin/du/dossier bash"
  exit 1
fi
WEB="$DIR/content/web"
UNIT="$HOME/.config/systemd/user"

# L'ancien thème (stylus-oled) : on coupe sa mise à jour et on retire son fichier
if systemctl --user list-unit-files oled-pdfjs-maj.timer >/dev/null 2>&1; then
  systemctl --user disable --now oled-pdfjs-maj.timer 2>/dev/null || true
fi
rm -f "$UNIT/oled-pdfjs-maj.timer" "$UNIT/oled-pdfjs-maj.service" "$HOME/.local/bin/oled-pdfjs-maj" "$WEB/oled-pdfjs.css"
sed -i '/href="oled-pdfjs.css"/d' "$WEB/viewer.html"

# Dépôt : celui de ~/Projets s'il est déjà cloné, sinon un clone léger rien que pour le lecteur
export PDFJS_WEB="$WEB"
export STYLUS_DEPOT="$HOME/Projets/stylus-magique"
if [ ! -d "$STYLUS_DEPOT/.git" ]; then
  STYLUS_DEPOT="$HOME/.local/share/stylus-magique"
  [ -d "$STYLUS_DEPOT/.git" ] || git clone --quiet --depth 1 --no-checkout "$REPO" "$STYLUS_DEPOT"
fi
export SIGNATURES="$HOME/.config/magique-pdfjs/allowed_signers"
mkdir -p "$HOME/.local/bin" "$(dirname "$SIGNATURES")"
printf '%s\n' "$CLE" > "$SIGNATURES"

# Le script de mise à jour vient lui aussi d'un commit vérifié
git -C "$STYLUS_DEPOT" fetch --quiet origin main
commit=$(git -C "$STYLUS_DEPOT" rev-parse FETCH_HEAD)
if ! git -C "$STYLUS_DEPOT" -c gpg.ssh.allowedSignersFile="$SIGNATURES" verify-commit "$commit" 2>/dev/null; then
  echo "$commit n'a pas la signature attendue : rien n'est installé." >&2
  exit 1
fi
MAJ="$HOME/.local/bin/magique-pdfjs-maj"
git -C "$STYLUS_DEPOT" show "$commit:pdfjs/magique-pdfjs-maj" > "$MAJ.neuf"
chmod 755 "$MAJ.neuf"
mv -f "$MAJ.neuf" "$MAJ"
"$MAJ"

if ! grep -q 'magique-pdfjs.css' "$WEB/viewer.html"; then
  sed -i '0,/href="viewer.css"[^>]*>/s//&\n    <link rel="stylesheet" href="magique-pdfjs.css" \/>/' "$WEB/viewer.html"
fi
if ! grep -q 'magique-pdfjs.css' "$WEB/viewer.html"; then
  sed -i '0,/<\/head>/s//  <link rel="stylesheet" href="magique-pdfjs.css" \/>\n<\/head>/' "$WEB/viewer.html"
fi

# Timer systemd utilisateur : au démarrage de la session, puis toutes les heures
mkdir -p "$UNIT"
cat > "$UNIT/magique-pdfjs-maj.service" <<EOF
[Unit]
Description=Mise à jour du style Stylus magique du lecteur PDF.js
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
Environment="PDFJS_WEB=$PDFJS_WEB" "STYLUS_DEPOT=$STYLUS_DEPOT" "SIGNATURES=$SIGNATURES"
ExecStart=$MAJ
EOF

cat > "$UNIT/magique-pdfjs-maj.timer" <<EOF
[Unit]
Description=Mise à jour auto du style Stylus magique du lecteur PDF.js

[Timer]
OnStartupSec=45s
OnUnitActiveSec=1h
Persistent=true

[Install]
WantedBy=timers.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now magique-pdfjs-maj.timer

echo
echo "OK : style appliqué dans $WEB"
echo "Mise à jour auto : active (toutes les heures)."
echo "Recharge tes onglets PDF. Si rien ne change : helium://extensions, bouton recharger de PDF Viewer."
