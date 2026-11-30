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

## 3. App installieren

Auf dem Pi im Terminal oder per SSH (`ssh BENUTZER@HOSTNAME`):

```bash
sudo apt update
sudo apt install -y git
git clone --depth 1 https://github.com/ossilampe/Werkstatt.git
cd Werkstatt/Mikroskop
bash install.sh --autostart
```

- `install.sh` **ohne** `sudo` starten. Nur für fehlende Pakete fragt es nach dem Passwort.
- Ohne `--autostart` startet die App nicht automatisch. Das lässt sich in der App unter **Menü → System** umschalten.
- Die App liegt danach in `~/mikroskop`, auf dem Desktop gibt es das Symbol **Mikroskop**.

Neu starten:

```bash
sudo reboot
```

## 4. Alte Mikroskop-Software abschalten

Die Kamera kann nur **ein** Programm gleichzeitig nutzen. Auf einer frisch geschriebenen Karte ist hier nichts zu tun. Sonst findest du die alte Software meist hier:

```bash
ls ~/.config/autostart/
crontab -l
systemctl list-units --type=service | grep -iE "micro|cam"
```

## 5. SMB-Menü freigeben

Einhängen darf unter Linux nur der Administrator. Einmalig freigeben:

```bash
cd ~/mikroskop
sudo bash smb-menue-einrichten.sh
```

Danach darf dein Benutzer **ohne Passwort** nur `/usr/local/sbin/mikroskop-smb` mit `set`, `remove` und `status` starten. Rückgängig:

```bash
sudo rm /etc/sudoers.d/mikroskop-smb /usr/local/sbin/mikroskop-smb
```

Dann am Display **Menü → SMB**:

1. Server (z. B. `192.168.1.10`), Freigabe (z. B. `Mikroskop` oder `Freigabe/Unterordner`), Benutzer und Passwort eingeben
2. **Verbinden**, links muss grün **Verbunden** stehen
3. **Zurück** und ein Foto machen: „Gespeichert ✓“

Das Passwort liegt nur für root lesbar in `/etc/smb-mikroskop`. **Trennen** löscht es. Scheitert das Verbinden, wird die vorherige Verbindung wiederhergestellt.

Am besten legst du auf dem NAS einen eigenen Benutzer an, der nur auf diese Freigabe schreiben darf.

## 6. Lautsprecher (optional)

Ohne Verstärker kommt der Ton aus der 3,5-mm-Buchse. Mit MAX98357A:

```bash
cd ~/mikroskop
sudo bash lautsprecher-einrichten.sh
sudo reboot
```

Das schaltet die 3,5-mm-Buchse ab. Die alte `config.txt` wird als `config.txt.vor-lautsprecher` gesichert. Lautstärke und Ansagen stellst du unter **Menü → Ton** ein.

## 7. Bild einstellen

1. **Licht** einschalten und scharfstellen
2. **Menü → Bild**: Belichtung Auto, Korrektur 0
3. Weißes Papier unter das Objektiv legen, **WB** auf Auto, kurz warten, dann bis **Fixiert** weiterschalten
4. Sind die Fotos am PC zu dunkel: **Foto heller** erhöhen

Rauscht das Bild oder ruckelt es, fehlt Licht: Die Automatik belichtet dann lange und verstärkt stark.

## Aktualisieren

```bash
cd ~/Werkstatt && git pull
cd Mikroskop && bash install.sh
```

Deine Einstellungen in `~/.config/mikroskop.json` bleiben erhalten. Hat sich `mikroskop-smb` geändert, Schritt 5 wiederholen.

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
| „Erst freigeben“ im SMB-Menü | Schritt 5 ausführen |
| Kein Ton | Lautstärke unter Menü → Ton, Standardausgang mit `wpctl status` prüfen |
