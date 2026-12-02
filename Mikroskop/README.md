<p align="center"><img src="mikroskop-ossilampe.png" width="220" alt="ossilampe Mikroskop"></p>

# Digitales Mikroskop

Raspberry Pi 4 oder 3B + HQ-Kamera + offizielles 7″-Touchdisplay mit eigener Python-App: Live-Bild, Zoom bis 8×, Bild-Einstellungen und Fotos direkt auf eine SMB-Freigabe. Bedient wird per Touch oder mit einer kleinen Fernbedienung (Drehregler + 3 Tasten), dazu LED-Ring und Sprachansagen.

| Das Mikroskop | Live-Bild |
|---|---|
| ![Mikroskop](gehaeuse/bilder/mikroskop_front.jpg) | ![Hauptansicht](docs/bilder/01_haupt.png)<br>![Maximaler Zoom](docs/bilder/01_haupt_8x.png) |

*Unter dem Objektiv liegt ein Raspberry Pi 4. Oben 1×, unten 8× Zoom.*

**[MakerWorld: Druckdateien und Anleitung](https://makerworld.com/de/models/3732583-microscope-raspberry-pi-hq-camera-7-touchscreen)** · **[Video (30 s)](docs/video/mikroskop_30s.mp4)** · [Video mit allen Menüs](docs/video/mikroskop_demo.mp4) · **[Montageanleitung](gehaeuse/README.md)**

### Zoomstufen (echte Fotos)

| 1× | 2× | 4× | 8× |
|---|---|---|---|
| ![1x](docs/bilder/foto_1x.jpg) | ![2x](docs/bilder/foto_2x.jpg) | ![4x](docs/bilder/foto_4x.jpg) | ![8x](docs/bilder/foto_8x.jpg) |

Fotos haben 2028 × 1520 Pixel. Der Zoom ist digital, ab etwa 4× wird das Bild weicher.

## Installation

Auf dem Raspberry Pi im Terminal, ohne `sudo`:

```bash
curl -fsSL https://raw.githubusercontent.com/ossilampe/Werkstatt/main/Mikroskop/install.sh | bash
```

**➡ [Ausführliche Anleitung](ANLEITUNG.md)** · [manuelle Installation](ANLEITUNG.md#manuell) · [Verdrahtung](#verdrahtung) · [Alle Menüs](#bedienung)

## Stand

| Teil | Stand |
|---|---|
| Live-Bild, Zoom, Foto, Menüs, Vollbild, Autostart | läuft auf Raspberry Pi 4 (2 GB) und 3B (1 GB), Raspberry Pi OS Trixie 64-bit mit Desktop |
| Fotos auf SMB-Freigabe, SMB-Menü | läuft |
| Drehgeber, Taster, LED-Ring | aufgebaut und getestet (Pi 3B) |
| Sprachansagen | läuft über Klinke und Verstärker 8002A |
| Gestell, Gehäuse, Fernbedienung | gedruckt und aufgebaut, STL und Fusion-Dateien in [gehaeuse](gehaeuse) |

## Teile

| Teil | Hinweis |
|---|---|
| Raspberry Pi 4 oder 3B | Pi 4: 2 GB reichen. Der 3B zeigt das Live-Bild in 800 × 600, Fotos in voller Größe |
| Raspberry Pi HQ-Kamera | IMX477, mit Mikroskop-Objektiv |
| Raspberry Pi 7″ Touch Display | 800 × 480, am DSI-Anschluss |
| Steckernetzteil 12–24 V, Hohlbuchse, Schalter | im Aufbau 18 V |
| 2 Step-down-Wandler | 5,1 V (mind. 3 A) für Pi und Display, 12 V für den LED-Ring. Mit 12-V-Netzteil reicht einer |
| Drehgeber KY-040 *(optional)* | Zoom |
| 3 Taster, Schließer *(optional)* | Foto, 1:1, Licht |
| LED-Ring 60 mm 12 V, MOSFET IRLZ44N, 100 Ω, 100 kΩ *(optional)* | Licht |
| Verstärker 8002A + Lautsprecher 8 Ω, 2 W *(optional)* | Sprachansagen über die Klinke |
| 20-mm-Nutprofil, Schrauben M3/M4, gedruckte Teile | siehe [Montageanleitung](gehaeuse/README.md) |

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

| Zoom 2×, Licht an | Zoom 4× | Vollbild ohne Leiste |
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
| Drehgeber KY-040 + / GND / CLK / DT | – / – / 17 / 27 | 1 (3,3 V) / 9 / 11 / 13 |
| Taster Foto | 10 | 19, GND 25 |
| Taster 1:1 | 23 | 16, GND 14 |
| Taster Licht | 24 | 18, GND 14 |
| LED-Ring über IRLZ44N (Gate über 100 Ω, 100 kΩ nach GND) | 13 | 33, Source an GND 39 |
| Verstärker 8002A VCC / GND, Eingang an der Klinke | – | 4 / 34 |
| Display 5 V / GND | – | 2 / 6 |

- **Pi vor dem Verdrahten stromlos machen.**
- Taster brauchen keine Widerstände, die Pull-ups sind intern.
- Drehgeber-Module mit **+** nur an **3,3 V** (Pin 1) anschließen, nie an 5 V.
- **GND** vom 12-V-Kreis und vom Pi verbinden, sonst schaltet der MOSFET nicht.
- Die Lautsprecher-Ausgänge des 8002A nie an GND legen.
- Das Licht wird bewusst nicht gedimmt, PWM gibt oft Streifen im Kamerabild.
- Statt 8002A geht auch ein digitaler Verstärker MAX98357A, siehe [Anleitung](ANLEITUNG.md#manuell).

## Dateien

| Datei | Inhalt |
|---|---|
| `install.sh` | installiert und aktualisiert alles auf einmal |
| `mikroskop.py`, `smb_dialog.py` | die App (Picamera2, PyQt5, gpiozero) |
| `mikroskop-smb`, `smb-menue-einrichten.sh` | Root-Helfer für das SMB-Menü und dessen Freigabe |
| `lautsprecher-einrichten.sh` | schaltet den MAX98357A ein (nur bei diesem Verstärker) |
| `sound/` | Sprachansagen (WAV) |
| `docs/` | Schaltplan (SVG/PNG, `quelle/make_svgs.py` erzeugt ihn), Bildschirmfotos, Fotos, Video |
| `gehaeuse/` | Montageanleitung, STL, Fusion-360-Dateien, Fotos vom Aufbau |
| `makerworld/` | Beschreibung, Bilder und PDF-Anleitung für MakerWorld |

## Datenblätter

- [HQ-Kamera](https://www.raspberrypi.com/products/raspberry-pi-high-quality-camera/)
- [7″ Touch Display](https://www.raspberrypi.com/products/raspberry-pi-touch-display/)
- [GPIO-Belegung](https://pinout.xyz/)
