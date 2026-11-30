#!/bin/bash
# Installiert die Mikroskop-App für den angemeldeten Benutzer.
# Aufruf im Ordner Mikroskop, OHNE sudo:  bash install.sh
# Erneut aufrufen = aktualisieren. Einstellungen bleiben erhalten.
set -e
if [ "$(id -u)" = 0 ]; then
  echo "Bitte ohne sudo starten: bash install.sh"
  exit 1
fi
cd "$(dirname "$0")"
ZIEL="$HOME/mikroskop"

echo "== Pakete"
FEHLT=()
for p in python3-picamera2 python3-pyqt5 python3-opengl python3-gpiozero python3-lgpio python3-pil pipewire-bin cifs-utils; do
  dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q "install ok installed" || FEHLT+=("$p")
done
if [ ${#FEHLT[@]} -gt 0 ]; then
  echo "Wird installiert: ${FEHLT[*]}"
  sudo apt-get update
  sudo apt-get install -y "${FEHLT[@]}"
else
  echo "Alles vorhanden."
fi

echo "== App nach $ZIEL"
mkdir -p "$ZIEL/sound"
if [ "$PWD" != "$(readlink -f "$ZIEL")" ]; then
  cp mikroskop.py smb_dialog.py mikroskop-smb smb-menue-einrichten.sh \
     lautsprecher-einrichten.sh mikroskop-icon.png "$ZIEL/"
  cp sound/*.wav "$ZIEL/sound/"
fi
chmod +x "$ZIEL/mikroskop.py" "$ZIEL/mikroskop-smb" "$ZIEL"/*.sh

eintrag() {
  cat <<E
[Desktop Entry]
Type=Application
Name=Mikroskop
Comment=Digitales Mikroskop
Icon=$ZIEL/mikroskop-icon.png
Exec=python3 $ZIEL/mikroskop.py
Categories=Graphics;
StartupWMClass=mikroskop
Terminal=false
E
}

echo "== Startmenü und Desktop"
mkdir -p "$HOME/.local/share/applications"
eintrag > "$HOME/.local/share/applications/mikroskop.desktop"
DESK=$(xdg-user-dir DESKTOP 2>/dev/null || true)
[ -n "$DESK" ] && [ "$DESK" != "$HOME" ] || DESK="$HOME/Desktop"
if [ -d "$DESK" ]; then
  eintrag > "$DESK/Mikroskop.desktop"
  chmod +x "$DESK/Mikroskop.desktop"
fi

if [ "${1:-}" = "--autostart" ]; then
  mkdir -p "$HOME/.config/autostart"
  { eintrag; echo "X-GNOME-Autostart-enabled=true"; } > "$HOME/.config/autostart/mikroskop.desktop"
  echo "== Autostart eingeschaltet"
fi

echo
echo "Fertig. Start: Symbol \"Mikroskop\" auf dem Desktop"
echo "Autostart:     in der App unter Menü > System"
echo "SMB-Menü:      einmal  cd $ZIEL && sudo bash smb-menue-einrichten.sh"
echo "Lautsprecher:  einmal  cd $ZIEL && sudo bash lautsprecher-einrichten.sh"
