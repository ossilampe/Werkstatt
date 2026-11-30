# Installationsanleitung

Getestet mit Raspberry Pi 4 (2 GB), HQ-Kamera, 7″ Touch Display und **Raspberry Pi OS Trixie, 64-bit, mit Desktop**.

## 1. Hardware anschließen

Alles **stromlos** verbinden:

- Kamera-Flachband an **CAMERA** (CSI), Display-Flachband an **DISPLAY** (DSI)
- Display mit Strom versorgen: 5 V an Pin 2, GND an Pin 6
- Netzteil USB-C, **5,1 V / 3 A**

Drehgeber, Taster, LEDs und Verstärker sind optional und können später dazu, siehe [Verdrahtung](README.md#verdrahtung).

## 2. SD-Karte schreiben

Mit dem [Raspberry Pi Imager](https://www.raspberrypi.com/software/), Karte ab 16 GB (wird gelöscht):

1. Gerät: Raspberry Pi 4
2. System: **Raspberry Pi OS (64-bit)** mit Desktop
3. Hostname, Benutzer mit Passwort, WLAN (Land **DE**) und SSH einstellen
4. Schreiben, Karte in den Pi stecken, starten und ein paar Minuten warten

## 3. Alles auf einmal installieren

Auf dem Pi im Terminal oder per SSH (`ssh BENUTZER@HOSTNAME`), **ohne** `sudo`:

```bash
curl -fsSL https://raw.githubusercontent.com/ossilampe/Werkstatt/main/Mikroskop/install.sh | bash
```

Das Skript fragt zuerst und macht dann alles selbst:

| Frage | Vorgabe |
|---|---|
| App beim Einschalten automatisch starten? | Ja |
| SMB-Menü freigeben? (Fotos auf ein NAS) | Ja |
| Verstärker MAX98357A einschalten? | Nein |
| Jetzt neu starten? | Nein |

Es installiert fehlende Pakete, lädt die App nach `~/mikroskop`, legt Symbole auf Desktop und im Startmenü an und prüft die Kamera. Das Passwort wird nur gefragt, wenn Administratorrechte nötig sind.

Ohne Fragen, zum Beispiel mit Autostart und SMB-Menü:

```bash
curl -fsSL https://raw.githubusercontent.com/ossilampe/Werkstatt/main/Mikroskop/install.sh | bash -s -- --keine-fragen --autostart --smb
```

Weitere Optionen: `--lautsprecher`, `--alles`.

## 4. SMB-Freigabe eintragen

Nur wenn du das SMB-Menü freigegeben hast. Am Display **Menü → SMB**:

1. Server (z. B. `192.168.1.10`), Freigabe (z. B. `Mikroskop` oder `Freigabe/Unterordner`), Benutzer und Passwort eingeben
2. **Verbinden**, links muss grün **Verbunden** stehen
3. **Zurück** und ein Foto machen: „Gespeichert ✓“

Das Passwort liegt nur für root lesbar in `/etc/smb-mikroskop`. **Trennen** löscht es. Scheitert das Verbinden, wird die vorherige Verbindung wiederhergestellt.

Am besten legst du auf dem NAS einen eigenen Benutzer an, der nur auf diese Freigabe schreiben darf.

## 5. Ton

Ohne Verstärker kommt der Ton aus der 3,5-mm-Buchse. Lautstärke und Ansagen stellst du unter **Menü → Ton** ein.

## 6. Bild einstellen

1. **Licht** einschalten und scharfstellen
2. **Menü → Bild**: Belichtung Auto, Korrektur 0
3. Weißes Papier unter das Objektiv legen, **WB** auf Auto, kurz warten, dann bis **Fixiert** weiterschalten
4. Sind die Fotos am PC zu dunkel: **Foto heller** erhöhen

Rauscht das Bild oder ruckelt es, fehlt Licht: Die Automatik belichtet dann lange und verstärkt stark.

## Aktualisieren

Den Befehl aus Schritt 3 noch einmal ausführen und die App neu starten. Deine Einstellungen in `~/.config/mikroskop.json` bleiben erhalten.

<a id="manuell"></a>
## Manuelle Installation (optional)

Nur nötig, wenn du das Skript aus Schritt 3 nicht verwenden willst.

<details>
<summary>Einzelschritte anzeigen</summary>

### Pakete

```bash
sudo apt update
sudo apt install -y git python3-picamera2 python3-pyqt5 python3-opengl python3-gpiozero python3-lgpio python3-pil pipewire-bin cifs-utils
```

### App

```bash
git clone --depth 1 https://github.com/ossilampe/Werkstatt.git
mkdir -p ~/mikroskop
cd Werkstatt/Mikroskop
cp -r mikroskop.py smb_dialog.py mikroskop-smb smb-menue-einrichten.sh lautsprecher-einrichten.sh mikroskop-icon.png github-qr.png sound ~/mikroskop/
python3 ~/mikroskop/mikroskop.py
```

Den Autostart schaltest du in der App unter **Menü → System** ein.

### SMB-Menü freigeben

```bash
cd ~/mikroskop
sudo bash smb-menue-einrichten.sh
```

Danach darf dein Benutzer **ohne Passwort** nur `/usr/local/sbin/mikroskop-smb` mit `set`, `remove` und `status` starten.

### Verstärker MAX98357A

```bash
cd ~/mikroskop
sudo bash lautsprecher-einrichten.sh
sudo reboot
```

Das schaltet die 3,5-mm-Buchse ab. Die bisherige `config.txt` wird als `config.txt.vor-lautsprecher` gesichert.

</details>

## Entfernen

```bash
rm -rf ~/mikroskop ~/.config/autostart/mikroskop.desktop ~/.local/share/applications/mikroskop.desktop ~/Desktop/Mikroskop.desktop
sudo rm -f /etc/sudoers.d/mikroskop-smb /usr/local/sbin/mikroskop-smb
```

Vorher unter **Menü → SMB** auf **Trennen** tippen. Fotos in `~/Bilder/Mikroskop` bleiben erhalten.

## Anpassen

Oben in `mikroskop.py`: GPIO-Pins, maximaler Zoom, JPEG-Qualität, lokale Kopie behalten (`KEEP_LOCAL_COPY`).

## Fehlersuche

| Problem | Lösung |
|---|---|
| App startet nicht | im Terminal `python3 ~/mikroskop/mikroskop.py` starten und die Meldung lesen |
| `Failed to acquire camera` | ein anderes Programm nutzt die Kamera, oder die App läuft schon |
| Kamera fehlt | `rpicam-hello --list-cameras`, Flachband prüfen |
| Blitzsymbol, Abstürze | Netzteil zu schwach, `vcgencmd get_throttled` sollte `0x0` zeigen |
| Zoom dreht falsch herum | am Drehgeber A und B tauschen |
| „Server offline – lokal gespeichert“ | Fotos liegen in `~/Bilder/Mikroskop`, Verbindung unter Menü → SMB prüfen |
| „Erst freigeben“ im SMB-Menü | Schritt 3 noch einmal ausführen und das SMB-Menü freigeben |
| Kein Ton | Lautstärke unter Menü → Ton, Standardausgang mit `wpctl status` prüfen |
