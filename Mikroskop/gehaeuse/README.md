# Montageanleitung

![Mikroskop von vorn](bilder/mikroskop_front.jpg)

Das Gestell ist aus 20-mm-Nutprofil, alle anderen Teile sind gedruckt. Gebaut wurde fast alles aus Teilen, die gerade herumlagen. Die Maße sind daher nicht kritisch, nimm, was du hast.

## Gedruckte Teile

| Bild | Datei | Größe (mm) | Anzahl | Wofür |
|---|---|---|---|---|
| ![](bilder/render_Display_Gehaeuse.png) | `Display_Gehaeuse.stl` | 195 × 113 × 44 | 1 | Gehäuse für 7″-Display, Raspberry Pi, Schalter, Hohlbuchse und Step-down-Wandler |
| ![](bilder/render_Display_Rahmen_optional.png) | `Display_Rahmen_optional.stl` | 199 × 117 × 12 | 1 | Rahmen über dem Displayglas, **optional** (nur nötig, wenn das Glas am Rand beschädigt ist) |
| ![](bilder/render_Schwenkarm_1.png) | `Schwenkarm_1.stl` | 45 × 45 × 31 | 1 | Gelenk am Display-Gehäuse |
| ![](bilder/render_Schwenkarm_2.png) | `Schwenkarm_2.stl` | 54 × 54 × 30 | 1 | Gelenk am senkrechten Profil |
| ![](bilder/render_Objektivhalter.png) | `Objektivhalter.stl` | 63 × 147 × 25 | 1 | Arm mit Klemmring für Kamera und Objektiv |
| ![](bilder/render_Objektivhalter_Montageplatte.png) | `Objektivhalter_Montageplatte.stl` | 54 × 54 × 5 | 1 | verbindet den Arm mit dem Profil |
| ![](bilder/render_LED_Ring_Halter.png) | `LED_Ring_Halter.stl` | 86 × 86 × 46 | 1 | hält den 60-mm-LED-Ring um das Objektiv |
| ![](bilder/render_Profilwinkel_20mm.png) | `Profilwinkel_20mm.stl` | 25 × 25 × 20 | nach Bedarf | Eckverbinder für das Gestell |
| ![](bilder/render_Fernbedienung_Gehaeuse.png) | `Fernbedienung_Gehaeuse.stl` | 35 × 110 × 30 | 1 | Gehäuse für 3 Taster und den Drehgeber |
| ![](bilder/render_Fernbedienung_Drehknopf.png) | `Fernbedienung_Drehknopf.stl` | Ø 23 × 22 | 1 | Rändelrad auf dem Drehgeber |
| ![](bilder/render_Tastenkappe.png) | `Tastenkappe.stl` | 11 × 11 × 5 | 3 | Kappen für die Taster |
| ![](bilder/render_Fernbedienung_Boden_Profilhalter.png) | `Fernbedienung_Boden_Profilhalter.stl` | 41 × 116 × 25 | 1 | Boden, mit dem die Fernbedienung am Profil sitzt |
| ![](bilder/render_Fernbedienung_Boden_flach.png) | `Fernbedienung_Boden_flach.stl`, `Fernbedienung_Deckel_2.stl` | 35 × 110 × 5 | 1 | flacher Boden statt Profilhalter, wenn die Fernbedienung lose auf dem Tisch liegen soll |
| ![](bilder/render_Bohrschablone_LED_Ring.png) | `Bohrschablone_LED_Ring.stl` | 25 × 15 × 2 | 1 | Bohrhilfe beim LED-Ring-Halter |
| | `Kamera_Abdeckung` | | 1 | Deckel über der Kamera-Platine (braun auf den Fotos), bisher nur als Fusion-Datei |

Alle Druckdateien gibt es auch auf [MakerWorld](https://makerworld.com/de/models/3732583-microscope-raspberry-pi-hq-camera-7-touchscreen). Die Fusion-360-Dateien liegen in [fusion](fusion). Für das Display-Gehäuse gibt es zusätzlich das Bambu-Studio-Projekt `Display_Gehaeuse.3mf`.

**Druck:** PLA oder PETG, 0,2 mm Schichthöhe, 3 Wände, 15–20 % Füllung. Display-Gehäuse und Objektivhalter brauchen Stützen.

## Weitere Teile

| Teil | Anzahl | Hinweis |
|---|---|---|
| 20-mm-Nutprofil | nach Bedarf | Fuß in U-Form und eine senkrechte Säule |
| Schraube M4 × 10 | 1 | Klemmschraube am Objektivhalter |
| Schraube M3 × 20 | 12 | |
| Schraube M3 × 10 | 8 | |
| Hohlbuchse und passender Stecker | 1 | für das Steckernetzteil |
| Steckernetzteil 12–24 V | 1 | im Aufbau 18 V. Mit **12 V** entfällt der zweite Step-down-Wandler |
| Step-down-Wandler | 2 | einer auf **5,1 V** für Pi und Display, einer auf **12 V** für den LED-Ring |
| kleiner Wippschalter | 1 | Ein/Aus |
| LED-Ring 60 mm, 12 V | 1 | |
| MOSFET IRLZ44N, 100 Ω, 100 kΩ | je 1 | schaltet den LED-Ring |
| Drehgeber KY-040 | 1 | |
| Kurzhubtaster | 3 | Foto, 1:1, Licht |
| Verstärker 8002A, Lautsprecher 8 Ω / 2 W, Klinkenstecker 3,5 mm | je 1 | Sprachansagen |
| Kabel, Kabelbinder, Geflechtschlauch | | |

Raspberry Pi, HQ-Kamera, Objektiv und Display stehen in der [Teileliste](../README.md#teile).

## Zusammenbau

### 1. Gestell

![Gestell von oben](bilder/mikroskop_oben.jpg)

1. Zwei Profile als Füße, ein Querprofil dazwischen: ergibt ein U.
2. Die senkrechte Säule hinten auf das Querprofil setzen.
3. Alle Ecken mit den gedruckten **Profilwinkeln** verschrauben.

### 2. Objektivhalter und LED-Ring

![Objektivhalter von der Seite](bilder/objektivhalter_seite.jpg)

1. **Montageplatte** an die Säule schrauben, den **Objektivhalter** daran befestigen.
2. Objektiv mit Kamera von oben in den Klemmring stecken und mit der **M4 × 10** festklemmen. Die Höhe stellt die Schärfe grob ein, fein geht es am Objektiv.
3. **LED-Ring** in den **LED-Ring-Halter** setzen, Kabel durch die gebohrten Löcher führen (Bohrschablone) und den Halter von unten auf das Objektiv schieben.
4. **Kamera-Abdeckung** über die Kamera-Platine setzen und verschrauben.

![LED-Ring](bilder/led_ring.jpg)

### 3. Display-Gehäuse

![Rückseite mit Schwenkarm und Hohlbuchse](bilder/rueckseite_schwenkarm.jpg)

1. Raspberry Pi hinten auf das Display schrauben, Flachbänder für Kamera (CSI) und Display (DSI) stecken.
2. **Hohlbuchse** und **Wippschalter** ins Gehäuse einbauen.
3. Beide **Step-down-Wandler** einbauen und **vor dem Anschließen** einstellen: 5,1 V und 12 V am Ausgang messen.
4. Verstärker 8002A und Lautsprecher einbauen, Klinkenstecker in die Audiobuchse des Pi.
5. Display ins Gehäuse setzen. Wer will, setzt den **Rahmen** auf.
6. **Schwenkarm 1** hinten ans Gehäuse, **Schwenkarm 2** oben an die Säule, beide mit einer Schraube als Achse verbinden. So lässt sich das Display neigen.

### 4. Fernbedienung

![Fernbedienung](bilder/fernbedienung.jpg)

1. Drei Taster und den Drehgeber ins **Fernbedienung-Gehäuse** einsetzen, Tastenkappen aufstecken.
2. **Drehknopf** auf die Achse des Drehgebers stecken.
3. Kabel anlöten, Boden aufschrauben. Mit dem **Boden mit Profilhalter** klemmt die Fernbedienung seitlich am Fuß-Profil.

Tastenbelegung von links: **Foto**, **1:1**, **Licht**. Der Drehgeber zoomt.

### 5. Verdrahtung

Alles nach dem [Schaltplan](../docs/schaltplan.png) anschließen. Die Kabel von Kamera, LED-Ring und Fernbedienung laufen in einem Geflechtschlauch die Säule hoch und am Profil entlang, mit Kabelbindern befestigt.

Wichtig:

- **GND** vom 12-V-Kreis und vom Pi verbinden.
- Drehgeber an **3,3 V**, nie an 5 V.
- Die Lautsprecher-Ausgänge des 8002A nie an GND legen.

### 6. Software

Pi einschalten und im Terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/ossilampe/Werkstatt/main/Mikroskop/install.sh | bash
```

Mehr dazu in der [Installationsanleitung](../ANLEITUNG.md).
