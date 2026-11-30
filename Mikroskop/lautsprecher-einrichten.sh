#!/bin/bash
# Schaltet den I2S-Verstärker MAX98357A für die Ansagen ein.
# Aufruf auf dem Pi:  sudo bash lautsprecher-einrichten.sh
set -e
[ "$(id -u)" = 0 ] || { echo "Bitte mit sudo starten: sudo bash $0"; exit 1; }
C=/boot/firmware/config.txt
if grep -q '^dtoverlay=max98357a' "$C"; then
  echo "Schon eingerichtet."
  exit 0
fi
cp "$C" "$C.vor-lautsprecher"
# Kopfhörerbuchse aus, damit der Verstärker der Standardausgang wird
sed -i 's/^dtparam=audio=on/dtparam=audio=off/' "$C"
printf '\n[all]\n# Mikroskop: Lautsprecher (BCLK GPIO18, LRC GPIO19, DIN GPIO21)\ndtoverlay=max98357a,no-sdmode\n' >> "$C"
echo "Fertig. Jetzt neu starten: sudo reboot"
echo "Rückgängig: sudo cp $C.vor-lautsprecher $C"
