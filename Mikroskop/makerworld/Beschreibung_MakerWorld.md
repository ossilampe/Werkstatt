# MakerWorld – Texte zum Einfügen

Veröffentlicht: https://makerworld.com/de/models/3732583-microscope-raspberry-pi-hq-camera-7-touchscreen

## Titel

Digitales Mikroskop mit Raspberry Pi, HQ-Kamera und 7″-Touch – Gestell, Gehäuse, Fernbedienung

## Kurzbeschreibung (Summary)

Digitales Werkstatt-Mikroskop: Raspberry Pi 3B/4, HQ-Kamera und offizielles 7″-Touch-Display auf einem Gestell aus 20-mm-Nutprofil. Eigene App mit Zoom bis 8×, Fotos direkt aufs NAS, LED-Ring, Fernbedienung mit Drehregler und deutschen Sprachansagen. Software und Anleitung auf GitHub.

---

## Beschreibung (Deutsch)

**Digitales Mikroskop für die Werkstatt – Raspberry Pi, HQ-Kamera, 7″-Touch**

Zum Löten von SMD-Bauteilen, Prüfen von Lötstellen oder einfach zum Anschauen: Die Raspberry-Pi-HQ-Kamera mit Mikroskop-Objektiv schaut von oben auf die Platine, das Bild kommt groß auf das 7″-Touch-Display. Das Projekt besteht fast nur aus Teilen, die bei mir herumlagen: Nutprofil-Reste, ein altes Steckernetzteil, ein LED-Ring.

**Was es kann**
- Live-Bild in Echtzeit, Zoom bis 8× per Touch oder Drehregler, Wischen verschiebt den Ausschnitt
- Foto auf Knopfdruck (2028 × 1520), direkt auf eine SMB-Freigabe (NAS). Ist das NAS aus, wird später nachgeladen
- Bild-Einstellungen: Helligkeit, Kontrast, Belichtung automatisch oder manuell, Weißabgleich
- 60-mm-LED-Ring per Taste ein/aus
- Fernbedienung am Fuß: Drehregler für den Zoom, Tasten für Foto, 1:1 und Licht
- Deutsche Sprachansagen für Zoomstufe, Foto, Licht und Menüs
- Bildschirmtastatur für die NAS-Zugangsdaten, Autostart, Vollbild per Antippen
- Installation mit **einem Befehl**

**Gedruckte Teile**
| Teil | Größe |
|---|---|
| Display-Gehäuse (Pi, Schalter, Hohlbuchse, Step-down-Wandler) | 195 × 113 × 44 mm |
| Rahmen über dem Display (optional) | 199 × 117 × 12 mm |
| Schwenkarm 1 + 2 | 45 × 45 / 54 × 54 mm |
| Objektivhalter + Montageplatte | 63 × 147 × 25 mm |
| LED-Ring-Halter | Ø 86 × 46 mm |
| Profilwinkel 20 mm | 25 × 25 × 20 mm |
| Fernbedienung: Gehäuse, Boden mit Profilhalter, Drehknopf, 3 Tastenkappen | 35 × 110 × 30 mm |

Den Rahmen über dem Display kann man sich sparen. Ich brauchte ihn nur, weil das Displayglas am Rand etwas ausgebrochen war.

**Druckhinweise**
- PLA oder PETG, 0,2 mm, Display-Gehäuse und Objektivhalter mit Stützen
- Fusion-360-Dateien liegen bei, zum Anpassen an das eigene Objektiv oder Profil

**Benötigte Teile (Auszug)**
- Raspberry Pi 3B oder 4, Raspberry Pi HQ-Kamera (IMX477) mit Mikroskop-Objektiv, offizielles 7″ Touch Display
- 20-mm-Nutprofil, Schrauben 1 × M4 × 10, 12 × M3 × 20, 8 × M3 × 10
- Steckernetzteil 12–24 V, Hohlbuchse, kleiner Wippschalter, 2 Step-down-Wandler (5,1 V und 12 V; mit 12-V-Netzteil reicht einer)
- LED-Ring 60 mm 12 V, MOSFET IRLZ44N, 100 Ω, 100 kΩ
- Drehgeber KY-040, 3 Taster, Verstärker 8002A mit Lautsprecher 8 Ω

**Software, Schaltplan und Anleitung**
Montageanleitung als PDF im Download. Software, Schaltplan, Installationsanleitung und Video auf GitHub:
https://github.com/ossilampe/Werkstatt/tree/main/Mikroskop

---

## Description (English)

**Digital workshop microscope – Raspberry Pi, HQ camera, 7″ touch display**

For SMD soldering, checking joints or just looking closer: the Raspberry Pi HQ camera with a microscope lens looks down at the board, the image shows up on the official 7″ touch display. Almost everything was built from parts I had lying around: aluminium profile leftovers, an old wall adapter, an LED ring.

**Features:** live image, zoom up to 8× by touch or rotary knob, swipe to pan, photo (2028 × 1520) straight to an SMB share (NAS) with offline queue, image settings (brightness, contrast, auto/manual exposure, white balance), 60 mm LED ring, remote with rotary knob and buttons for photo, 1:1 and light, German voice prompts, on-screen keyboard, autostart, one-command install.

**Printed parts:** display housing (Pi, switch, DC jack, buck converters), optional bezel, two-part swivel arm, lens holder with mounting plate, LED ring holder, 20 mm profile corners, remote (housing, bottom with profile clip, knob, 3 button caps).

**Printing:** PLA or PETG, 0.2 mm, supports for display housing and lens holder. Fusion 360 source files included.

**Hardware:** Raspberry Pi 3B or 4, HQ camera with microscope lens, official 7″ display, 20 mm aluminium profile, M3/M4 screws, 12–24 V wall adapter, DC jack, switch, buck converters 5.1 V and 12 V, 60 mm 12 V LED ring with IRLZ44N MOSFET, KY-040 rotary encoder, 3 push buttons, 8002A amplifier with 8 Ω speaker.

**Assembly guide** (German) as PDF in the download. Software, wiring diagram, install guide and video:
https://github.com/ossilampe/Werkstatt/tree/main/Mikroskop

---

## Tags

Mikroskop, microscope, Raspberry Pi, HQ Camera, digital microscope, SMD, soldering, Löten, Werkstatt, workshop, 2020 profile, Nutprofil, touch display

## Hochzuladende Dateien

- STL: alle Dateien aus `gehaeuse/stl/` (dazu `Kamera_Abdeckung.stl`, sobald exportiert)
- Fusion 360: alle Dateien aus `gehaeuse/fusion/`
- Anleitung: `makerworld/Mikroskop_Montageanleitung.pdf`
- Bilder (in dieser Reihenfolge): `makerworld/bilder/01_titel.jpg` (Titelbild) bis `06_schaltplan.png`, dazu Fotos aus `gehaeuse/bilder/`
- Video: `docs/video/mikroskop_30s.mp4` (29 s). Lange Fassung mit allen Menüs: `docs/video/mikroskop_demo.mp4`
