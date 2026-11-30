<p align="center"><img src="mikroskop-ossilampe.png" width="220" alt="ossilampe Mikroskop"></p>

# Digitales Mikroskop

Raspberry Pi 4 + HQ-Kamera + offizielles 7″-Touchdisplay mit eigener Python-App: Live-Bild, Zoom bis 8×, Bild-Einstellungen und Fotos direkt auf eine SMB-Freigabe. Bedient wird per Touch, dazu optional Drehgeber, Taster, LED-Licht und Sprachansagen.

| Gesamtbild (1×) | Maximaler Zoom (8×) |
|---|---|
| ![Hauptansicht](docs/bilder/01_haupt.png) | ![Maximaler Zoom](docs/bilder/01_haupt_8x.png) |

*Beide Bilder zeigen dieselbe Stelle: die Pins der HDMI-Buchse auf einer Raspberry-Pi-Platine, noch ohne LED-Licht aufgenommen.*

## Installation

Auf dem Raspberry Pi im Terminal, ohne `sudo`:

```bash
curl -fsSL https://raw.githubusercontent.com/ossilampe/Werkstatt/main/Mikroskop/install.sh | bash
```

**➡ [Ausführliche Anleitung](ANLEITUNG.md)** · [manuelle Installation](ANLEITUNG.md#manuell) · [Verdrahtung](#verdrahtung) · [Alle Menüs](#bedienung)

## Stand

| Teil | Stand |
|---|---|
| Live-Bild, Zoom, Foto, Menüs, Vollbild, Autostart | läuft auf Raspberry Pi 4 (2 GB), Raspberry Pi OS Trixie 64-bit mit Desktop |
| Fotos auf SMB-Freigabe, SMB-Menü | läuft |
| Drehgeber, Taster, LED-Licht | Software fertig, nur mit simulierten Pins getestet |
| Sprachansagen | Software fertig, Verstärker noch nicht angeschlossen |
| Gehäuse (STL) und Fotos vom Gerät | folgen, siehe [gehaeuse](gehaeuse) und [bilder](bilder) |

## Teile

| Teil | Hinweis |
|---|---|
| Raspberry Pi 4 | 2 GB reichen |
| Raspberry Pi HQ-Kamera | IMX477, mit Mikroskop-Objektiv |
| Raspberry Pi 7″ Touch Display | 800 × 480, am DSI-Anschluss |
| Netzteil USB-C 5,1 V / 3 A | schwächere Netzteile führen zu Unterspannung |
| Drehgeber *(optional)* | Zoom |
| 3 Taster, Schließer *(optional)* | Foto, 1:1, Licht |
| 2 LEDs weiß, 20 mA, 2 × 100 Ω, BC337, 1 kΩ *(optional)* | Licht |
| MAX98357A + Lautsprecher 4–8 Ω, 3 W *(optional)* | Sprachansagen |

## Bedienung

### Hauptansicht

| Bedienung | Funktion |
|---|---|
| Zoom + / Zoom − | Faktor 1,25 pro Druck, gedrückt halten = weiter |
| 1:1 | zurück zum Gesamtbild |
| Licht | LEDs ein/aus, gelb = an |
| Menü | Bild, Ton, SMB, System |
| Foto | speichert den Ausschnitt als JPEG (2028 × 1520) |
| Beenden | schließt die App |
| Wischen | verschiebt den gezoomten Ausschnitt |
| Bild antippen | blendet die Leiste aus, **Steuerung** holt sie zurück |

| Licht an | Gezoomt | Vollbild ohne Leiste |
|---|---|---|
| ![Licht](docs/bilder/02_licht.png) | ![Zoom](docs/bilder/03_zoom.png) | ![Vollbild](docs/bilder/04_vollbild.png) |

Im Vollbild sind oben und unten je etwa 10 % nicht zu sehen, das gespeicherte Foto enthält sie trotzdem.

### Menü

![Menü](docs/bilder/05_menue.png)

### Menü → Bild

| Belichtung automatisch | Belichtung manuell |
|---|---|
| ![Bild automatisch](docs/bilder/06_bild_auto.png) | ![Bild manuell](docs/bilder/07_bild_manuell.png) |

- **Helligkeit, Kontrast, Sättigung** (0 = Schwarzweiß), **Schärfe**
- **Belichtung Auto** mit Korrektur ±4 EV oder **Manuell** mit Zeit (0,1–500 ms) und Verstärkung
- **WB** schaltet weiter: Auto → Tageslicht → Bewölkt → Innen → Leuchtstoff → Kunstlicht → Glühlampe → **Fixiert** (friert die aktuellen Farben ein)
- **Foto heller** hellt nur das gespeicherte Foto auf, 1,00 = unverändert
- **Standard** setzt die Bildwerte zurück

### Menü → Ton

![Ton](docs/bilder/08_ton.png)

Lautstärke, Probeansage und welche Ansagen gesprochen werden: Start, Zoom, Foto, Menü.

### Menü → SMB

| Eingabe | Passwort anzeigen | Sonderzeichen |
|---|---|---|
| ![SMB](docs/bilder/09_smb.png) | ![Passwort](docs/bilder/09_smb_passwort.png) | ![Sonderzeichen](docs/bilder/09_smb_zeichen.png) |

Server, Freigabe, Benutzer und Passwort mit Bildschirmtastatur. Die Freigabe dafür macht das [Installationsskript](ANLEITUNG.md#3-alles-auf-einmal-installieren). Ist der Server nicht erreichbar, bleiben Fotos auf dem Pi und werden beim nächsten Foto nachgeladen.

*(Die Daten in den Bildern sind Beispiele.)*

### Menü → System

| System | GitHub |
|---|---|
| ![System](docs/bilder/10_system.png) | ![GitHub](docs/bilder/11_github.png) |

Autostart ein/aus, Version der App und QR-Code zu dieser Seite.

### Tastatur

`+` `-` Zoom, `0` 1:1, Leertaste Foto, `L` Licht, `B` Bild-Einstellungen, Pfeiltasten verschieben, `Esc` beenden.

## Verdrahtung

![Schaltplan](docs/schaltplan.png)

| Teil | GPIO (BCM) | Pin |
|---|---|---|
| Drehgeber A / B / GND | 17 / 27 / – | 11 / 13 / 9 |
| Taster Foto | 22 | 15, GND 9 |
| Taster 1:1 | 23 | 16, GND 14 |
| Taster Licht | 24 | 18, GND 14 |
| LEDs über 1 kΩ und BC337 | 13 | 33, 5 V Pin 4, GND 39 |
| MAX98357A BCLK / LRC / DIN | 18 / 19 / 21 | 12 / 35 / 40, VIN 4, GND 34 |
| Display 5 V / GND | – | 2 / 6 |

- **Pi vor dem Verdrahten stromlos machen.**
- Taster brauchen keine Widerstände, die Pull-ups sind intern.
- Drehgeber-Module mit **+** nur an **3,3 V** (Pin 1) anschließen, nie an 5 V.
- LEDs nie direkt an einen GPIO-Pin anschließen.
- Das Licht wird bewusst nicht gedimmt, PWM gibt oft Streifen im Kamerabild.

## Dateien

| Datei | Inhalt |
|---|---|
| `install.sh` | installiert und aktualisiert alles auf einmal |
| `mikroskop.py`, `smb_dialog.py` | die App (Picamera2, PyQt5, gpiozero) |
| `mikroskop-smb`, `smb-menue-einrichten.sh` | Root-Helfer für das SMB-Menü und dessen Freigabe |
| `lautsprecher-einrichten.sh` | schaltet den MAX98357A ein |
| `sound/` | Sprachansagen (WAV) |
| `docs/` | Schaltplan (SVG/PNG, `quelle/make_svgs.py` erzeugt ihn) und Bildschirmfotos |
| `gehaeuse/`, `bilder/` | Druckdateien und Fotos, folgen |

## Datenblätter

- [HQ-Kamera](https://www.raspberrypi.com/products/raspberry-pi-high-quality-camera/)
- [7″ Touch Display](https://www.raspberrypi.com/products/raspberry-pi-touch-display/)
- [GPIO-Belegung](https://pinout.xyz/)
