#!/bin/bash
# Installiert die Mikroskop-App komplett. Erneut aufrufen = aktualisieren.
#
#   curl -fsSL https://raw.githubusercontent.com/ossilampe/Werkstatt/main/Mikroskop/install.sh | bash
#
# oder im heruntergeladenen Ordner:  bash install.sh
#
# Optionen (ohne Optionen wird gefragt):
#   --autostart     App beim Einschalten starten
#   --smb           SMB-Menü freigeben (braucht sudo)
#   --lautsprecher  Verstärker MAX98357A einschalten (braucht sudo)
#   --alles         alle drei
#   --keine-fragen  nichts fragen, nur die angegebenen Optionen
set -eu

ARCHIV="https://codeload.github.com/ossilampe/Werkstatt/tar.gz/refs/heads/main"
ZIEL="$HOME/mikroskop"
TMP=""

aufraeumen() { [ -z "$TMP" ] || rm -rf "$TMP"; }

frage() {  # $1 = Text, $2 = Vorgabe j oder n
  local a=""
  if [ "$2" = j ]; then printf '%s [J/n] ' "$1" > /dev/tty; else printf '%s [j/N] ' "$1" > /dev/tty; fi
  read -r a < /dev/tty || a=""
  case "${a:-$2}" in [JjYy]*) return 0 ;; *) return 1 ;; esac
}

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

main() {
  local autostart=0 smb=0 ton=0 fragen=1 neustart=0 quelle="" p
  while [ $# -gt 0 ]; do
    case "$1" in
      --autostart) autostart=1 ;;
      --smb) smb=1 ;;
      --lautsprecher) ton=1 ;;
      --alles) autostart=1; smb=1; ton=1 ;;
      --keine-fragen) fragen=0 ;;
      *) echo "Unbekannte Option: $1"; exit 1 ;;
    esac
    shift
  done
  if [ "$(id -u)" = 0 ]; then
    echo "Bitte ohne sudo starten. Das Skript fragt selbst nach dem Passwort, wenn nötig."
    exit 1
  fi
  if ! command -v apt-get >/dev/null; then
    echo "Das Skript ist für Raspberry Pi OS gedacht."
    exit 1
  fi
  # Ohne Terminal kann nichts gefragt werden
  { : < /dev/tty; } 2>/dev/null || fragen=0

  echo "=== Digitales Mikroskop: Installation ==="

  # Fragen zuerst, danach läuft alles durch
  if [ $fragen = 1 ]; then
    echo
    [ $autostart = 1 ] || { frage "App beim Einschalten automatisch starten?" j && autostart=1; } || true
    if [ $smb = 0 ] && [ ! -e /usr/local/sbin/mikroskop-smb ]; then
      echo "SMB-Menü: erlaubt der App, ohne Passwort genau eine Netzwerkfreigabe einzuhängen."
      frage "SMB-Menü freigeben?" j && smb=1 || true
    fi
    if [ $ton = 0 ] && ! grep -qs '^dtoverlay=max98357a' /boot/firmware/config.txt; then
      frage "Verstärker MAX98357A angeschlossen und einschalten?" n && ton=1 || true
    fi
  fi

  echo
  echo "[1/4] Pakete"
  local fehlt=()
  for p in python3-picamera2 python3-pyqt5 python3-opengl python3-gpiozero python3-lgpio python3-pil pipewire-bin cifs-utils curl; do
    dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q "install ok installed" || fehlt+=("$p")
  done
  if [ ${#fehlt[@]} -gt 0 ]; then
    echo "Wird installiert: ${fehlt[*]}"
    sudo apt-get update < /dev/null
    sudo apt-get install -y "${fehlt[@]}" < /dev/null
  else
    echo "Alles vorhanden."
  fi

  echo "[2/4] Dateien"
  if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "$(dirname "${BASH_SOURCE[0]}")/mikroskop.py" ]; then
    quelle=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
  else
    TMP=$(mktemp -d)
    trap aufraeumen EXIT
    echo "Lade von GitHub ..."
    curl -fsSL "$ARCHIV" -o "$TMP/a.tgz"
    tar -xzf "$TMP/a.tgz" -C "$TMP" --wildcards '*/Mikroskop/*'
    quelle=$(echo "$TMP"/*/Mikroskop)
  fi
  [ -f "$quelle/mikroskop.py" ] || { echo "Dateien nicht gefunden: $quelle"; exit 1; }
  mkdir -p "$ZIEL/sound"
  if [ "$quelle" != "$(readlink -f "$ZIEL")" ]; then
    for p in mikroskop.py smb_dialog.py mikroskop-smb smb-menue-einrichten.sh lautsprecher-einrichten.sh mikroskop-icon.png github-qr.png; do
      cp "$quelle/$p" "$ZIEL/"
    done
    cp "$quelle"/sound/*.wav "$ZIEL/sound/"
  fi
  chmod +x "$ZIEL/mikroskop.py" "$ZIEL/mikroskop-smb" "$ZIEL"/*.sh
  echo "App liegt in $ZIEL"

  echo "[3/4] Startmenü, Desktop, Autostart"
  mkdir -p "$HOME/.local/share/applications"
  eintrag > "$HOME/.local/share/applications/mikroskop.desktop"
  local desk
  desk=$(xdg-user-dir DESKTOP 2>/dev/null || true)
  if [ -z "$desk" ] || [ "$desk" = "$HOME" ] || [ ! -d "$desk" ]; then desk="$HOME/Desktop"; fi
  if [ -d "$desk" ]; then
    eintrag > "$desk/Mikroskop.desktop"
    chmod +x "$desk/Mikroskop.desktop"
  fi
  if [ $autostart = 1 ]; then
    mkdir -p "$HOME/.config/autostart"
    { eintrag; echo "X-GNOME-Autostart-enabled=true"; } > "$HOME/.config/autostart/mikroskop.desktop"
    echo "Autostart eingeschaltet"
  fi

  echo "[4/4] Zusatzfunktionen"
  # Hat sich der SMB-Helfer geändert, wird die installierte Fassung erneuert
  if [ -e /usr/local/sbin/mikroskop-smb ] && ! cmp -s "$ZIEL/mikroskop-smb" /usr/local/sbin/mikroskop-smb; then
    if [ $fragen = 1 ] && frage "SMB-Helfer aktualisieren?" j; then smb=1; fi
  fi
  if [ $smb = 1 ]; then
    sudo bash "$ZIEL/smb-menue-einrichten.sh" < /dev/null || echo "WARNUNG: SMB-Menü nicht freigegeben"
  fi
  if [ $ton = 1 ]; then
    if sudo bash "$ZIEL/lautsprecher-einrichten.sh" < /dev/null; then neustart=1; else echo "WARNUNG: Lautsprecher nicht eingerichtet"; fi
  fi
  [ $smb = 1 ] || [ $ton = 1 ] || echo "Keine gewählt."

  echo
  if command -v rpicam-hello >/dev/null && rpicam-hello --list-cameras 2>&1 | grep -q '^0 :'; then
    echo "Kamera: erkannt"
  else
    echo "Kamera: NICHT erkannt oder gerade in Benutzung, bitte Flachband prüfen"
  fi
  echo "Fertig. Start mit dem Symbol \"Mikroskop\" auf dem Desktop."
  [ $smb = 1 ] && echo "Netzwerkfreigabe: in der App unter Menü > SMB eintragen."
  [ $neustart = 1 ] && echo "Für den Lautsprecher ist ein Neustart nötig: sudo reboot"
  if [ $fragen = 1 ] && { [ $autostart = 1 ] || [ $neustart = 1 ]; } && frage "Jetzt neu starten?" n; then
    sudo reboot
  fi
  return 0
}

main "$@"
