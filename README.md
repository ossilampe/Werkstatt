# Werkstatt

Eigene Geräte und Platinen für die Werkstatt, mit Schaltplan, Platinendaten und Firmware.

Entwickelt von [ossilampe](https://github.com/ossilampe).

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Projekt | Hardware | Wofür | Stand |
|---|---|---|---|---|
| <a href="T12-Station-2-Kolben"><img src="icons/loetkolben-2.svg" width="56" alt="T12-Station-2-Kolben"></a> | [T12-Station-2-Kolben](T12-Station-2-Kolben) | Waveshare ESP32-S3 Touch-LCD 3,5″ + 2 × fertige T12-Steuerplatine (STM32 Ver21S) mit eigener UART-Firmware | Lötstation für 2 T12-Kolben: Touch + Drehgeber, Spitzenprofile aus Home Assistant, Sprachausgabe, Lüfter, Absaugung | läuft mit beiden Kolben im 3D-Druck-Gehäuse, Absaugung folgt |
| <a href="T12-Station-1-Kolben"><img src="icons/loetkolben.svg" width="56" alt="T12-Station-1-Kolben"></a> | [T12-Station-1-Kolben](T12-Station-1-Kolben) | wie oben, 1 × T12-Steuerplatine | dieselbe Station für einen Kolben | Konfiguration fertig, Gehäuse wie 2 Kolben |
| <a href="T12-Loetstation"><img src="icons/platine.svg" width="56" alt="T12-Loetstation"></a> | [T12-Loetstation](T12-Loetstation) | Waveshare ESP32-S3 Touch-LCD 3,5″ + eigene Platine (KiCad, JLCPCB) | erster Entwurf mit eigener Platine für 2 Kolben | Platine v1.1 fertig, pausiert |
| <a href="E-Last-ZHIYU-ESP32"><img src="icons/elast.svg" width="56" alt="E-Last-ZHIYU-ESP32"></a> | [E-Last-ZHIYU-ESP32](E-Last-ZHIYU-ESP32) | Elektronische Last ZHIYU ZPB30A1 (60 W) mit freier Firmware + Waveshare ESP32-S3 Touch-LCD 3,5″ | Last per Display und Home Assistant steuern; geplant: Akkutest, Rampentest mit Protokoll | geflasht, Display zeigt Live-Daten; Befehle und Kalibrierung offen |
| <a href="Labornetzteil-XY6020L"><img src="icons/netzteil.svg" width="56" alt="Labornetzteil-XY6020L"></a> | [Labornetzteil-XY6020L](Labornetzteil-XY6020L) | 60-V/20-A-Netzteil + XY6020L (Modbus) + Waveshare ESP32-S3 Touch-LCD 3,5″ | Labornetzteil 0–60 V / 0–20 A mit Touch, Schutzgrenzen, Home Assistant | Entwurf: Konfiguration v1 geschrieben, noch nicht aufgebaut |
| <a href="Mikroskop"><img src="icons/mikroskop.svg" width="56" alt="Mikroskop"></a> | [Mikroskop](Mikroskop) | Raspberry Pi 3B/4 + HQ-Kamera + offizielles 7″-Touchdisplay, Gestell aus 20-mm-Nutprofil, Fernbedienung mit Drehregler, 12-V-LED-Ring, Verstärker 8002A | Digitales Mikroskop: Zoom bis 8×, Bild-Einstellungen, Fotos auf SMB-Freigabe, Sprachansagen, Video, Montageanleitung | aufgebaut und getestet; STL, Fusion-Dateien und PDF-Anleitung dabei |

**Zum Drucken auf MakerWorld:** [T12-Station](https://makerworld.com/de/models/3663781-t12-lotstation-esp32-s3-touch-display-2-kolben) · [Mikroskop](https://makerworld.com/de/models/3732583-microscope-raspberry-pi-hq-camera-7-touchscreen)

**Hinweis:** WLAN-Daten und Passwörter kommen per `!secret` aus der eigenen `secrets.yaml`. Eine Vorlage liegt jeweils als `secrets.yaml.example` im Projektordner.
