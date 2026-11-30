#!/bin/bash
# Gibt der Mikroskop-App frei, die SMB-Freigabe selbst einzuhängen.
# Aufruf auf dem Pi (einmalig):  sudo bash smb-menue-einrichten.sh
# Freigegeben wird nur /usr/local/sbin/mikroskop-smb mit set, remove, status.
set -e
[ "$(id -u)" = 0 ] || { echo "Bitte mit sudo starten: sudo bash $0"; exit 1; }
U=${SUDO_USER:?Bitte per sudo als normaler Benutzer starten}
[[ "$U" =~ ^[a-z_][a-z0-9_-]*$ && "$U" != root ]] || { echo "Benutzer $U nicht unterstützt"; exit 1; }
cd "$(dirname "$0")"
dpkg -s cifs-utils >/dev/null 2>&1 || apt-get install -y cifs-utils
install -o root -g root -m 755 mikroskop-smb /usr/local/sbin/mikroskop-smb
T=$(mktemp)
trap 'rm -f "$T"' EXIT
P=/usr/local/sbin/mikroskop-smb
echo "$U ALL=(root) NOPASSWD: $P set, $P remove, $P status" > "$T"
visudo -cf "$T" >/dev/null
install -o root -g root -m 440 "$T" /etc/sudoers.d/mikroskop-smb
echo "OK: Das SMB-Menü der App ist freigegeben."
echo "Rückgängig: sudo rm /etc/sudoers.d/mikroskop-smb $P"
