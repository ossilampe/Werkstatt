#!/usr/bin/env python3
"""
Digitales Mikroskop
Raspberry Pi 4 + Raspberry Pi HQ-Kamera + offizielles 7"-Touchdisplay

Funktionen
- Live-Bild im Vollbild mit Touch-Buttons (Zoom +/-, 1:1, Foto, Bild, Beenden)
- Verschieben des Ausschnitts durch Wischen auf dem Bild (wenn gezoomt)
- Antippen des Bildes blendet die Leiste aus, "Steuerung" holt sie zurück
- Drehgeber für den Zoom, Taster für Foto (GPIO10), 1:1 und Licht an GPIO
- Sprachansagen (Zoom, Foto gespeichert, ...), Lautstärke einstellbar
- Foto = aktueller (gezoomter) Bildausschnitt -> SMB-Freigabe
  Ist der Server nicht erreichbar, wird lokal zwischengespeichert und
  beim nächsten erfolgreichen Foto automatisch nachgeladen.
- Bild-Einstellungen: Helligkeit, Kontrast, Sättigung, Schärfe,
  Belichtungskorrektur, manuelle Belichtungszeit + Verstärkung, Weißabgleich
  (inkl. "Fixiert"). Werte werden gespeichert und beim Start geladen.

Tastatur: +  -  0 (Reset)  Leertaste (Foto)  Pfeiltasten (Verschieben)
          B (Bild-Einstellungen)  Esc (Beenden)
"""

import json
import os
import shutil
import subprocess
import threading
from datetime import datetime
from pathlib import Path

from PIL import Image
from PyQt5.QtCore import Qt, QObject, QEvent, QTimer, pyqtSignal
from PyQt5.QtGui import QIcon, QPixmap
# Raspberry Pi OS (labwc/Wayland): Qt läuft über XWayland
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")

from PyQt5.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout,
                             QPushButton, QLabel, QSizePolicy, QSlider,
                             QStackedWidget)
from smb_dialog import SmbDialog
from libcamera import controls
from picamera2 import Picamera2
from picamera2.previews.qt import QGlPicamera2

# ------------------------------------------------------------------
# Einstellungen
# ------------------------------------------------------------------
VERSION = "1.1"
VERSION_DATE = "01.12.2026"
GITHUB_TEXT = "github.com/ossilampe/Werkstatt"

SMB_DIR = Path("/mnt/mikroskop")                 # Mountpunkt der SMB-Freigabe
QUEUE_DIR = Path.home() / "Bilder" / "Mikroskop"  # lokaler Zwischenspeicher
SETTINGS_FILE = Path.home() / ".config" / "mikroskop.json"
KEEP_LOCAL_COPY = False                           # True = Bild auch lokal behalten

CAMERA_SIZE = (2028, 1520)   # HQ-Kamera Binning-Modus, 4:3 (Größe der Fotos)
PREVIEW_SIZE = (800, 600)    # Live-Bild auf dem Pi 3 und älter: eigener kleiner Bildstrom
ZOOM_STEP = 1.25             # Faktor pro Druck auf Zoom +/- am Display
ZOOM_MAX = 8.0               # maximaler Digitalzoom
TAP_LIMIT = 12               # Pixel: darunter gilt eine Berührung als Antippen
PAN_STEP = 0.15              # Verschiebung pro Pfeiltaste (Anteil des Ausschnitts)
JPEG_QUALITY = 95
PHOTO_MAX_GAIN = 2.5         # dunkle Fotos höchstens um diesen Faktor strecken

AUTOSTART_FILE = Path.home() / ".config" / "autostart" / "mikroskop.desktop"
QR_FILE = Path(__file__).resolve().parent / "github-qr.png"
ICON_FILE = Path(__file__).resolve().parent / "mikroskop-icon.png"
SOUND_DIR = Path(__file__).resolve().parent / "sound"

# GPIO-Pins (BCM-Nummern), jeweils gegen GND, interne Pull-ups
ENCODER_A = 17        # Pin 11
ENCODER_B = 27        # Pin 13  (Drehrichtung falsch: A und B tauschen)
GPIO_PINS = {
    "snapshot": 10,   # Pin 19
    "reset": 23,      # Pin 16
    "light": 24,      # Pin 18
}
LIGHT_PIN = 13        # Pin 33, schaltet die LEDs über einen Transistor

DISPLAY_W, DISPLAY_H = 800, 480
BUTTON_COL_W = 160           # Buttonleiste rechts -> Bild 640x480 (4:3)
SETTINGS_COL_W = 340         # Einstellungsleiste -> Bild schrumpft, bleibt sichtbar

# Standardwerte der Bild-Einstellungen
DEFAULTS = {
    "Brightness": 0.0,       # -1 .. 1
    "Contrast": 1.0,         # 0 .. 4
    "Saturation": 1.0,       # 0 .. 3   (0 = Schwarzweiß)
    "Sharpness": 1.0,        # 0 .. 8
    "ExposureValue": 0.0,    # -4 .. 4 EV (nur bei Auto-Belichtung)
    "AeEnable": True,        # Auto-Belichtung
    "ExposureTime": 10000,   # µs (nur manuell)
    "AnalogueGain": 1.0,     # 1 .. 16 (nur manuell)
    "Awb": "Auto",           # Weißabgleich-Modus oder "Locked"
    "ColourGains": None,     # (rot, blau) bei "Locked"
    "PhotoGamma": 1.5,       # gespeichertes Foto aufhellen (1 = unverändert wie Live-Bild)
    "Volume": 1.0,           # Lautstärke der Ansagen, 0 = aus
    "SayStart": True,        # welche Ansagen gesprochen werden
    "SayZoom": True,
    "SayPhoto": True,
    "SayMenu": True,
}
SOUND_KEYS = ("Volume", "SayStart", "SayZoom", "SayPhoto", "SayMenu")

# Weißabgleich-Modi: (Anzeige, libcamera-Name)
AWB_MODES = [
    ("Auto", "Auto"),
    ("Tageslicht", "Daylight"),
    ("Bewölkt", "Cloudy"),
    ("Innen", "Indoor"),
    ("Leuchtstoff", "Fluorescent"),
    ("Kunstlicht", "Tungsten"),
    ("Glühlampe", "Incandescent"),
    ("Fixiert", "Locked"),   # aktuelle Farbwerte einfrieren
]

# Belichtungszeit-Regler logarithmisch: 0..100 -> 100 µs .. 500 ms
EXP_MIN_US, EXP_MAX_US = 100, 500_000


def exp_from_slider(i):
    return EXP_MIN_US * (EXP_MAX_US / EXP_MIN_US) ** (i / 100)


def exp_to_slider(us):
    import math
    us = min(max(us, EXP_MIN_US), EXP_MAX_US)
    return round(100 * math.log(us / EXP_MIN_US) / math.log(EXP_MAX_US / EXP_MIN_US))


def fmt_exposure(us):
    return f"{us / 1000:.1f} ms" if us < 10_000 else f"{us / 1000:.0f} ms"


# ------------------------------------------------------------------
# Zoom-/Ausschnittsteuerung über ScalerCrop (Zoom direkt im ISP)
# ------------------------------------------------------------------
class ZoomController:
    def __init__(self, picam2):
        self.picam2 = picam2
        self.x0, self.y0, self.full_w, self.full_h = picam2.camera_properties["ScalerCropMaximum"]
        self.zoom = 1.0
        self.cx = 0.5
        self.cy = 0.5

    def visible_size(self):
        return self.full_w / self.zoom, self.full_h / self.zoom

    def _apply(self):
        w, h = self.visible_size()
        half_x = w / 2 / self.full_w
        half_y = h / 2 / self.full_h
        self.cx = min(max(self.cx, half_x), 1 - half_x)
        self.cy = min(max(self.cy, half_y), 1 - half_y)
        x = self.x0 + self.cx * self.full_w - w / 2
        y = self.y0 + self.cy * self.full_h - h / 2
        self.picam2.set_controls({"ScalerCrop": (int(x), int(y), int(w), int(h))})

    def _set(self, z):
        self.zoom = round(min(max(z, 1.0), ZOOM_MAX), 1)
        self._apply()

    def zoom_in(self):
        self._set(max(self.zoom * ZOOM_STEP, self.zoom + 0.1))

    def zoom_out(self):
        self._set(min(self.zoom / ZOOM_STEP, self.zoom - 0.1))

    def step(self, direction):
        """Eine Raste am Drehgeber: 0,1 bis 2×, 0,2 bis 4×, darüber 0,5."""
        z = self.zoom + direction * 0.01      # an den Grenzen richtungsabhängig
        self._set(self.zoom + direction * (0.1 if z < 2 else 0.2 if z < 4 else 0.5))

    def reset(self):
        self.zoom, self.cx, self.cy = 1.0, 0.5, 0.5
        self._apply()

    def pan(self, dx_frac, dy_frac):
        w, h = self.visible_size()
        self.cx += dx_frac * w / self.full_w
        self.cy += dy_frac * h / self.full_h
        self._apply()


# ------------------------------------------------------------------
# Bild-Einstellungen: Zustand, Speichern, Anwenden
# ------------------------------------------------------------------
class ImageSettings:
    def __init__(self, picam2):
        self.picam2 = picam2
        self.state = dict(DEFAULTS)
        try:
            saved = json.loads(SETTINGS_FILE.read_text())
            self.state.update({k: v for k, v in saved.items() if k in DEFAULTS})
        except Exception:
            pass

    def save(self):
        try:
            SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
            SETTINGS_FILE.write_text(json.dumps(self.state, indent=2))
        except Exception as e:
            print(f"Einstellungen nicht gespeichert: {e}")

    def reset(self):
        # Ton-Einstellungen bleiben beim Zurücksetzen der Bildwerte erhalten
        self.state = {**DEFAULTS, **{k: self.state[k] for k in SOUND_KEYS}}
        self.apply()

    def apply(self):
        s = self.state
        c = {k: float(s[k]) for k in ("Brightness", "Contrast", "Saturation",
                                      "Sharpness", "ExposureValue")}
        c["AeEnable"] = bool(s["AeEnable"])
        if s["AeEnable"]:
            # Auto: bis 10 fps herunter, wenn es dunkel ist
            c["FrameDurationLimits"] = (25_000, 100_000)
        else:
            exp = int(s["ExposureTime"])
            c["ExposureTime"] = exp
            c["AnalogueGain"] = float(s["AnalogueGain"])
            # Bildrate muss lange Belichtungen zulassen
            c["FrameDurationLimits"] = (25_000, max(25_000, exp + 2_000))
        if s["Awb"] == "Locked" and s["ColourGains"]:
            c["AwbEnable"] = False
            c["ColourGains"] = tuple(float(g) for g in s["ColourGains"])
        else:
            if s["Awb"] == "Locked":
                s["Awb"] = "Auto"
            c["AwbEnable"] = True
            c["AwbMode"] = getattr(controls.AwbModeEnum, s["Awb"])
        self.picam2.set_controls(c)


# ------------------------------------------------------------------
# Touchfreundlicher Schieberegler
# ------------------------------------------------------------------
SLIDER_STYLE = """
QSlider::groove:horizontal { height: 8px; background: #555; border-radius: 4px; }
QSlider::sub-page:horizontal { background: #4a90d9; border-radius: 4px; }
QSlider::handle:horizontal { background: white; width: 28px; height: 28px;
                             margin: -10px 0; border-radius: 14px; }
QSlider::handle:horizontal:disabled { background: #666; }
"""


class SliderRow(QWidget):
    """Zeile: Name | Regler | Wert. Intern 0..steps, umgerechnet über to_val/from_val."""
    changed = pyqtSignal(float)

    def __init__(self, title, steps, to_val, from_val, fmt):
        super().__init__()
        self.to_val, self.from_val, self.fmt = to_val, from_val, fmt
        self.name = QLabel(title)
        self.name.setFixedWidth(100)
        self.value = QLabel()
        self.value.setFixedWidth(62)
        self.value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, steps)
        self.slider.setStyleSheet(SLIDER_STYLE)
        self.slider.setMinimumHeight(36)
        self.slider.valueChanged.connect(self._on_change)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.name)
        row.addWidget(self.slider, 1)
        row.addWidget(self.value)

    def _on_change(self, i):
        v = self.to_val(i)
        self.value.setText(self.fmt(v))
        self.changed.emit(v)

    def set_value(self, v):
        self.slider.blockSignals(True)
        self.slider.setValue(self.from_val(v))
        self.slider.blockSignals(False)
        self.value.setText(self.fmt(v))

    def setEnabled(self, on):
        super().setEnabled(on)
        color = "white" if on else "#777"
        self.name.setStyleSheet(f"color: {color};")
        self.value.setStyleSheet(f"color: {color};")


def linear_row(title, lo, hi, step, fmt="{:.2f}"):
    steps = round((hi - lo) / step)
    return SliderRow(title, steps,
                     to_val=lambda i: lo + i * step,
                     from_val=lambda v: round((v - lo) / step),
                     fmt=lambda v: fmt.format(v))


class Speaker:
    """Spielt Ansagen aus SOUND_DIR; eine neue Ansage löst die laufende ab."""

    def __init__(self, settings):
        self.settings = settings
        self.proc = None

    @staticmethod
    def category(name):
        if name.startswith("zoom_"):
            return "SayZoom"
        return {"bereit": "SayStart", "gespeichert": "SayPhoto", "lokal": "SayPhoto",
                "fehler": "SayPhoto"}.get(name, "SayMenu")

    def say(self, name):
        if self.settings.state[self.category(name)]:
            self.play(name)

    def play(self, name):
        volume = self.settings.state["Volume"]
        path = SOUND_DIR / f"{name}.wav"
        self.stop()
        if volume <= 0 or not path.exists():
            return
        try:
            self.proc = subprocess.Popen(
                ["pw-play", "--volume", f"{volume:.2f}", str(path)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as e:
            print(f"Ansage nicht möglich: {e}")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.proc.wait()
        self.proc = None


class SettingsPanel(QWidget):
    done = pyqtSignal()
    say = pyqtSignal(str)

    def __init__(self, settings, get_metadata):
        super().__init__()
        self.settings = settings
        self.get_metadata = get_metadata
        self.save_timer = QTimer(self, singleShot=True, interval=1000,
                                 timeout=settings.save)

        title = QLabel("Bild-Einstellungen")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")

        self.rows = {
            "Brightness": linear_row("Helligkeit", -1.0, 1.0, 0.05, "{:+.2f}"),
            "Contrast": linear_row("Kontrast", 0.0, 4.0, 0.05),
            "Saturation": linear_row("Sättigung", 0.0, 3.0, 0.05),
            "Sharpness": linear_row("Schärfe", 0.0, 8.0, 0.1, "{:.1f}"),
            "ExposureValue": linear_row("Belicht.-Korr.", -4.0, 4.0, 0.1, "{:+.1f} EV"),
            "ExposureTime": SliderRow("Belicht.-Zeit", 100, exp_from_slider,
                                      exp_to_slider, fmt_exposure),
            "AnalogueGain": linear_row("Verstärkung", 1.0, 16.0, 0.1, "{:.1f}×"),
            "PhotoGamma": linear_row("Foto heller", 1.0, 2.0, 0.05),
        }
        for key, row in self.rows.items():
            row.changed.connect(lambda v, k=key: self._set(k, v))

        self.btn_ae = QPushButton()
        self.btn_ae.clicked.connect(self.toggle_ae)
        self.btn_awb = QPushButton()
        self.btn_awb.clicked.connect(self.next_awb)
        btn_default = QPushButton("Standard")
        btn_default.clicked.connect(self.reset)
        btn_done = QPushButton("Fertig")
        btn_done.setObjectName("foto")
        btn_done.setProperty("klein", True)
        btn_done.clicked.connect(self.done.emit)
        for b in (self.btn_ae, self.btn_awb, btn_default, btn_done):
            b.setObjectName(b.objectName() or "small")
            b.setMinimumHeight(40)
            b.setFocusPolicy(Qt.NoFocus)

        toggles = QHBoxLayout()
        toggles.addWidget(self.btn_ae)
        toggles.addWidget(self.btn_awb)
        bottom = QHBoxLayout()
        bottom.addWidget(btn_default)
        bottom.addWidget(btn_done)

        col = QVBoxLayout(self)
        col.setContentsMargins(8, 6, 8, 6)
        col.setSpacing(3)
        col.addWidget(title)
        for key in ("Brightness", "Contrast", "Saturation", "Sharpness"):
            col.addWidget(self.rows[key])
        col.addLayout(toggles)
        for key in ("ExposureValue", "ExposureTime", "AnalogueGain", "PhotoGamma"):
            col.addWidget(self.rows[key])
        col.addStretch(1)
        col.addLayout(bottom)
        self.refresh()

    # Anzeige an den Zustand anpassen
    def refresh(self):
        s = self.settings.state
        for key, row in self.rows.items():
            row.set_value(s[key])
        ae = s["AeEnable"]
        self.btn_ae.setText("Belichtung: Auto" if ae else "Belichtung: Manuell")
        self.rows["ExposureValue"].setEnabled(ae)
        self.rows["ExposureTime"].setEnabled(not ae)
        self.rows["AnalogueGain"].setEnabled(not ae)
        label = next(d for d, k in AWB_MODES if k == s["Awb"])
        self.btn_awb.setText(f"WB: {label}")

    def _set(self, key, value):
        self.settings.state[key] = value
        self.settings.apply()
        self.save_timer.start()

    def toggle_ae(self):
        s = self.settings.state
        if s["AeEnable"]:
            # Beim Umschalten auf Manuell die aktuellen Auto-Werte übernehmen
            meta = self.get_metadata()
            if meta:
                s["ExposureTime"] = meta.get("ExposureTime", s["ExposureTime"])
                s["AnalogueGain"] = min(max(meta.get("AnalogueGain", 1.0), 1.0), 16.0)
        s["AeEnable"] = not s["AeEnable"]
        self.say.emit("belichtung_auto" if s["AeEnable"] else "belichtung_manuell")
        self.settings.apply()
        self.refresh()
        self.save_timer.start()

    def next_awb(self):
        s = self.settings.state
        keys = [k for _, k in AWB_MODES]
        nxt = keys[(keys.index(s["Awb"]) + 1) % len(keys)]
        if nxt == "Locked":
            meta = self.get_metadata()
            gains = meta.get("ColourGains") if meta else None
            if gains:
                s["ColourGains"] = list(gains)
            else:
                nxt = keys[0]
        s["Awb"] = nxt
        self.say.emit(f"wb_{nxt}")
        self.settings.apply()
        self.refresh()
        self.save_timer.start()

    def reset(self):
        self.settings.reset()
        self.refresh()
        self.say.emit("standard")
        self.save_timer.start()


def panel_button(text, slot, obj="small"):
    b = QPushButton(text)
    b.setObjectName(obj)
    if obj == "foto":
        b.setProperty("klein", True)
    b.setMinimumHeight(44)
    b.setFocusPolicy(Qt.NoFocus)
    b.clicked.connect(lambda _=False: slot())
    return b


def panel_title(text):
    label = QLabel(text)
    label.setStyleSheet("font-size: 18px; font-weight: bold;")
    return label


class SoundPanel(QWidget):
    """Lautstärke und Auswahl der Ansagen."""
    done = pyqtSignal()
    TOGGLES = (("SayStart", "Start"), ("SayZoom", "Zoom"),
               ("SayPhoto", "Foto"), ("SayMenu", "Menü"))

    def __init__(self, settings, speaker):
        super().__init__()
        self.settings, self.speaker = settings, speaker
        self.volume = linear_row("Lautstärke", 0.0, 1.0, 0.1, "{:.0%}")
        self.volume.changed.connect(self._set_volume)
        self.test_timer = QTimer(self, singleShot=True, interval=500, timeout=self._test)
        col = QVBoxLayout(self)
        col.setContentsMargins(8, 6, 8, 6)
        col.setSpacing(8)
        col.addWidget(panel_title("Ton"))
        col.addWidget(self.volume)
        col.addWidget(panel_button("Probeansage", self._test))
        col.addSpacing(8)
        col.addWidget(QLabel("Diese Ansagen sprechen:"))
        self.buttons = {}
        for key, _ in self.TOGGLES:
            self.buttons[key] = panel_button("", lambda k=key: self._toggle(k))
            col.addWidget(self.buttons[key])
        col.addStretch(1)
        col.addWidget(panel_button("Fertig", self.done.emit, "foto"))

    def refresh(self):
        s = self.settings.state
        self.volume.set_value(s["Volume"])
        for key, label in self.TOGGLES:
            self.buttons[key].setText(f"{label}: {'An' if s[key] else 'Aus'}")
            self.buttons[key].setStyleSheet("" if s[key] else "color: #888;")

    def _set_volume(self, v):
        self.settings.state["Volume"] = v
        self.test_timer.start()

    def _test(self):
        self.speaker.play("bereit")

    def _toggle(self, key):
        self.settings.state[key] = not self.settings.state[key]
        self.refresh()


class SystemPanel(QWidget):
    """Autostart der App, Version und GitHub."""
    done = pyqtSignal()
    info_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.btn = panel_button("", self._toggle)
        self.info = QLabel()
        self.info.setWordWrap(True)
        col = QVBoxLayout(self)
        col.setContentsMargins(8, 6, 8, 6)
        col.setSpacing(8)
        col.addWidget(panel_title("System"))
        col.addWidget(self.btn)
        col.addWidget(self.info)
        col.addStretch(1)
        version = QLabel(f"Version {VERSION} vom {VERSION_DATE}")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("color: #ccc;")
        col.addWidget(version)
        col.addWidget(panel_button("GitHub", self.info_clicked.emit))
        col.addWidget(panel_button("Fertig", self.done.emit, "foto"))

    def refresh(self, error=""):
        on = AUTOSTART_FILE.exists()
        self.btn.setText(f"Autostart: {'An' if on else 'Aus'}")
        self.info.setText(error or ("Der Pi startet direkt in die Mikroskop-App." if on else
                                    "Nach dem Einschalten erscheint der Desktop."))

    def _toggle(self):
        try:
            if AUTOSTART_FILE.exists():
                AUTOSTART_FILE.unlink()
            else:
                AUTOSTART_FILE.parent.mkdir(parents=True, exist_ok=True)
                AUTOSTART_FILE.write_text(
                    "[Desktop Entry]\nType=Application\nName=Mikroskop\n"
                    f"Exec=python3 {Path(__file__).resolve()}\n"
                    f"Icon={ICON_FILE}\n"
                    "X-GNOME-Autostart-enabled=true\n")
            self.refresh()
        except OSError as e:
            self.refresh(f"Fehler: {e}")


class InfoPanel(QWidget):
    """Version, GitHub-Adresse und QR-Code."""
    done = pyqtSignal()

    def __init__(self):
        super().__init__()
        col = QVBoxLayout(self)
        col.setContentsMargins(8, 6, 8, 6)
        col.setSpacing(6)
        col.addWidget(panel_title(f"Mikroskop {VERSION}"))
        col.addWidget(QLabel(f"Stand {VERSION_DATE}, von ossilampe"))
        qr = QLabel()
        qr.setAlignment(Qt.AlignCenter)
        pix = QPixmap(str(QR_FILE))
        if not pix.isNull():
            qr.setPixmap(pix.scaled(294, 294, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        col.addWidget(qr, 1)
        link = QLabel(GITHUB_TEXT)
        link.setAlignment(Qt.AlignCenter)
        col.addWidget(link)
        col.addWidget(panel_button("Zurück", self.done.emit, "foto"))

    def refresh(self):
        pass


# ------------------------------------------------------------------
# Brücke: GPIO- und Upload-Threads -> Qt-Hauptthread
# ------------------------------------------------------------------
class Bridge(QObject):
    action = pyqtSignal(str)
    status = pyqtSignal(str)
    say = pyqtSignal(str)


def setup_gpio(bridge):
    try:
        from gpiozero import Button, RotaryEncoder
    except ImportError:
        print("gpiozero nicht verfügbar – physische Tasten deaktiviert")
        return []
    buttons = []
    try:
        enc = RotaryEncoder(ENCODER_A, ENCODER_B, max_steps=0)
        enc.when_rotated_clockwise = lambda: bridge.action.emit("enc_up")
        enc.when_rotated_counter_clockwise = lambda: bridge.action.emit("enc_down")
        buttons.append(enc)
    except Exception as e:
        print(f"Drehgeber nicht nutzbar: {e}")
    for name, pin in GPIO_PINS.items():
        try:
            b = Button(pin, pull_up=True, bounce_time=0.05)
            b.when_pressed = lambda n=name: bridge.action.emit(n)
            buttons.append(b)
        except Exception as e:
            print(f"GPIO {pin} ({name}) nicht nutzbar: {e}")
    return buttons


# ------------------------------------------------------------------
# Hauptfenster
# ------------------------------------------------------------------
STYLE = """
QWidget { background: black; color: white; font-size: 15px; }
QPushButton {
    background: #2b2b2b; color: white; border: 2px solid #555;
    border-radius: 12px; font-size: 24px; font-weight: bold;
}
QPushButton:pressed { background: #4a90d9; border-color: #4a90d9; }
QPushButton#foto { background: #1f6f3f; }
QPushButton#foto:pressed { background: #2fae5f; }
QPushButton#quit, QPushButton#small { font-size: 16px; }
QPushButton#foto[klein="true"] { font-size: 18px; }
QPushButton#quit { background: #3a2020; }
QPushButton#half { font-size: 18px; }
QPushButton#bar { font-size: 14px; border-radius: 0; border-width: 1px; }
QLabel#status { color: #ccc; font-size: 14px; }
"""


PAGE_MAIN, PAGE_IMAGE, PAGE_MENU, PAGE_SOUND, PAGE_SYSTEM, PAGE_INFO = range(6)


class MicroscopeWindow(QWidget):
    def __init__(self, picam2):
        super().__init__()
        self.picam2 = picam2
        self.bridge = Bridge()
        self.capturing = False
        self.upload_lock = threading.Lock()
        self.pending_file = None
        self.drag_pos = None
        self.tapping = False
        self.latest_meta = {}
        self.zoom = ZoomController(picam2)
        self.settings = ImageSettings(picam2)
        self.speaker = Speaker(self.settings)
        self.bridge.say.connect(self.speaker.say)
        # Zoom erst ansagen, wenn nicht mehr gedreht wird
        self.zoom_say_timer = QTimer(self, singleShot=True, interval=700,
                                     timeout=self._say_zoom)

        # Metadaten jedes Bildes merken (für Auto->Manuell und WB fixieren)
        picam2.post_callback = self._store_metadata

        self.setWindowTitle("Mikroskop")
        self.setStyleSheet(STYLE)

        # Kamerabild
        self.preview = QGlPicamera2(picam2, width=DISPLAY_W - BUTTON_COL_W,
                                    height=DISPLAY_H, keep_ar=True)
        self.preview.done_signal.connect(self.capture_done)
        self.preview.installEventFilter(self)

        # Seite 1: Hauptbuttons
        self.status = QLabel("Zoom 1.0×")
        self.status.setObjectName("status")
        self.status.setWordWrap(True)
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setFixedHeight(38)
        self.status_timer = QTimer(self, singleShot=True, timeout=self._update_status)

        main_page = QWidget()
        col = QVBoxLayout(main_page)
        col.setContentsMargins(8, 6, 8, 8)
        col.setSpacing(7)
        col.addWidget(self.status)
        for text, slot, stretch, repeat, obj in (
                ("Zoom +", self.zoom_in, 3, True, None),
                ("Zoom −", self.zoom_out, 3, True, None),
                ("1:1|Licht", None, 2, False, None),
                ("Menü", lambda: self.show_page(PAGE_MENU), 2, False, None),
                ("Foto", self.snapshot, 4, False, "foto"),
                ("Beenden", self.close, 1, False, "quit")):
            if text == "1:1|Licht":
                row = QHBoxLayout()
                row.setSpacing(6)
                self.btn_light = self._button("Licht", self.toggle_light, False, "half")
                row.addWidget(self._button("1:1", self.reset, False, "half"))
                row.addWidget(self.btn_light)
                col.addLayout(row, stretch)
                continue
            col.addWidget(self._button(text, slot, repeat, obj), stretch)

        # Seite 2: Bild-Einstellungen
        self.settings_panel = SettingsPanel(self.settings, lambda: self.latest_meta)
        self.settings_panel.done.connect(self.close_settings)
        self.settings_panel.say.connect(self.speaker.say)

        self.side = QStackedWidget()
        # Seite 3: Menü
        menu_page = QWidget()
        col = QVBoxLayout(menu_page)
        col.setContentsMargins(8, 6, 8, 8)
        col.setSpacing(7)
        for text, slot, obj in (
                ("Bild", self.open_settings, None),
                ("Ton", lambda: self.show_page(PAGE_SOUND), None),
                ("SMB", self.open_smb, None),
                ("System", lambda: self.show_page(PAGE_SYSTEM), None),
                ("Zurück", self.close_settings, "foto")):
            col.addWidget(self._button(text, slot, False, obj), 1)

        self.sound_panel = SoundPanel(self.settings, self.speaker)
        self.system_panel = SystemPanel()
        for p in (self.sound_panel, self.system_panel):
            p.done.connect(self.close_settings)
        self.info_panel = InfoPanel()
        self.info_panel.done.connect(lambda: self.show_page(PAGE_SYSTEM))
        self.system_panel.info_clicked.connect(lambda: self.show_page(PAGE_INFO))

        for page in (main_page, self.settings_panel, menu_page,
                     self.sound_panel, self.system_panel, self.info_panel):
            self.side.addWidget(page)
        self.side.setFixedWidth(BUTTON_COL_W)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        # Rahmen für das Bild: ohne Leiste darf das Bild darüber hinausragen
        self.holder = QWidget()
        self.preview.setParent(self.holder)
        self.holder.installEventFilter(self)
        layout.addWidget(self.holder, 1)
        layout.addWidget(self.side)

        # Kleiner Button über dem Bild, solange die Leiste ausgeblendet ist.
        # Eigenes natives Fenster, damit er über dem GL-Bild liegt.
        self.btn_bar = QPushButton("Steuerung", self)
        self.btn_bar.setObjectName("bar")
        self.btn_bar.setAttribute(Qt.WA_NativeWindow)
        self.btn_bar.setFocusPolicy(Qt.NoFocus)
        self.btn_bar.setFixedSize(104, 40)
        self.btn_bar.clicked.connect(lambda _=False: self.show_bar(True))
        self.btn_bar.hide()

        self.bridge.action.connect(self.on_action)
        self.bridge.status.connect(self.show_message)
        self.gpio_buttons = setup_gpio(self.bridge)
        self.light = None
        try:
            from gpiozero import DigitalOutputDevice
            self.light = DigitalOutputDevice(LIGHT_PIN)
            self.gpio_buttons.append(self.light)
        except Exception as e:
            print(f"Licht nicht nutzbar: {e}")
            self.btn_light.setEnabled(False)

    def _store_metadata(self, request):
        try:
            self.latest_meta = request.get_metadata()
        except Exception:
            pass

    def _button(self, text, slot, repeat=False, obj=None):
        b = QPushButton(text)
        b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        if obj:
            b.setObjectName(obj)
        if repeat:
            b.setAutoRepeat(True)
            b.setAutoRepeatDelay(400)
            b.setAutoRepeatInterval(150)
        b.clicked.connect(slot)
        b.setFocusPolicy(Qt.NoFocus)
        return b

    # --- Leiste aus- und einblenden ---------------------------------
    def show_bar(self, on):
        self.side.setVisible(on)
        self.btn_bar.move(self.width() - self.btn_bar.width() - 6,
                          self.height() - self.btn_bar.height() - 6)
        self.btn_bar.setVisible(not on)
        self.btn_bar.raise_()

    def place_preview(self):
        w, h = self.holder.width(), self.holder.height()
        ph = h
        if not self.side.isVisibleTo(self):
            # volle Breite: 4:3 ist höher als das Display, oben und unten
            # steht es gleich weit über
            ph = max(h, w * CAMERA_SIZE[1] // CAMERA_SIZE[0])
        self.preview.setGeometry(0, (h - ph) // 2, w, ph)

    # --- Seitenleiste umschalten ------------------------------------
    def show_page(self, page):
        panel = {PAGE_IMAGE: self.settings_panel, PAGE_SOUND: self.sound_panel,
                 PAGE_SYSTEM: self.system_panel, PAGE_INFO: self.info_panel}.get(page)
        if panel:
            panel.refresh()
        if not self.side.isVisible():     # z. B. Taste B bei ausgeblendeter Leiste
            self.show_bar(True)
        self.side.setCurrentIndex(page)
        self.side.setFixedWidth(SETTINGS_COL_W if panel else BUTTON_COL_W)

    def open_settings(self):
        self.show_page(PAGE_IMAGE)

    def open_smb(self):
        dlg = SmbDialog(self, STYLE)
        dlg.setAttribute(Qt.WA_DeleteOnClose)
        dlg.setWindowModality(Qt.ApplicationModal)
        # Ein verdecktes GL-Fenster blockiert beim Zeichnen die ganze App:
        # Live-Bild anhalten, solange der Dialog offen ist
        self.preview.camera_notifier.setEnabled(False)
        dlg.finished.connect(lambda _: self.preview.camera_notifier.setEnabled(True))
        dlg.showFullScreen()
        self.smb_dialog = dlg

    def close_settings(self):
        self.settings.save()
        self.show_page(PAGE_MAIN)

    def toggle_settings(self):
        if self.side.currentIndex() == 0:
            self.open_settings()
        else:
            self.close_settings()

    # --- Aktionen ---------------------------------------------------
    def on_action(self, name):
        {"light": self.toggle_light, "enc_up": lambda: self.zoom_step(1), "enc_down": lambda: self.zoom_step(-1),
         "reset": self.reset, "snapshot": self.snapshot}[name]()

    def zoom_step(self, direction):
        self.zoom.step(direction); self._zoom_changed()

    def zoom_in(self):
        self.zoom.zoom_in(); self._zoom_changed()

    def zoom_out(self):
        self.zoom.zoom_out(); self._zoom_changed()

    def reset(self):
        self.zoom.reset(); self._zoom_changed()

    def toggle_light(self):
        if self.light is None:
            return
        self.light.toggle()
        on = bool(self.light.value)
        self.btn_light.setStyleSheet("background: #e6c200; color: black;" if on else "")
        self.show_message("Licht an" if on else "Licht aus", 1500)
        self.speaker.say("licht_an" if on else "licht_aus")

    def _zoom_changed(self):
        self._update_status()
        self.zoom_say_timer.start()

    def _say_zoom(self):
        self.speaker.say(f"zoom_{round(self.zoom.zoom * 10)}")

    def _update_status(self):
        if not self.status_timer.isActive():
            self.status.setText(f"Zoom {self.zoom.zoom:.1f}×")

    def show_message(self, text, ms=3000):
        self.status.setText(text)
        self.status_timer.start(ms)

    # --- Foto -------------------------------------------------------
    def snapshot(self):
        if self.capturing:
            return
        self.capturing = True
        QUEUE_DIR.mkdir(parents=True, exist_ok=True)
        name = datetime.now().strftime("mikro_%Y-%m-%d_%H-%M-%S.jpg")
        # ".neu_" verhindert, dass ein laufender Upload ein halbfertiges Foto nimmt
        self.pending_file = QUEUE_DIR / (".neu_" + name)
        self.show_message("Foto …", 1500)
        self.picam2.capture_file(str(self.pending_file),
                                 signal_function=self.preview.signal_done)

    def capture_done(self, job):
        try:
            self.picam2.wait(job)
        except Exception as e:
            self.show_message(f"Fehler: {e}", 5000)
            self.speaker.say("fehler")
            self.capturing = False
            return
        self.capturing = False
        threading.Thread(target=self.upload,
                         args=(self.pending_file, self.settings.state["PhotoGamma"]),
                         daemon=True).start()

    @staticmethod
    def brighten(path, gamma):
        """Helle Stellen bis fast Weiß strecken, dann Mitteltöne anheben."""
        if gamma <= 1.0:
            return
        tmp = path.with_name(".tmp_" + path.name)
        with Image.open(path) as im:
            extra = {"exif": im.info["exif"]} if "exif" in im.info else {}
            rgb = im.convert("RGB")
            # hellster Kanalwert, unter dem 99,5 % der Pixel liegen
            hist = rgb.histogram()
            peak = 1
            for c in range(3):
                h = hist[c * 256:(c + 1) * 256]
                rest = sum(h) * 0.005
                i = 255
                while i > 0 and rest >= h[i]:
                    rest -= h[i]
                    i -= 1
                peak = max(peak, i)
            gain = min(max(250 / peak, 1.0), PHOTO_MAX_GAIN)
            lut = [round(255 * min(1.0, gain * i / 255) ** (1 / gamma)) for i in range(256)]
            rgb.point(lut * 3).save(tmp, "JPEG", quality=JPEG_QUALITY, **extra)
        os.replace(tmp, path)

    def upload(self, path, gamma):
        with self.upload_lock:
            try:
                self.brighten(path, gamma)
            except Exception as e:
                print(f"Foto nicht aufgehellt: {e}")
            try:
                os.replace(path, path.with_name(path.name.removeprefix(".neu_")))
            except OSError as e:
                self.bridge.status.emit(f"Fehler: {e}")
                self.bridge.say.emit("fehler")
                return
            self._upload_queue()

    def _upload_queue(self):
        try:
            # Zugriff löst das Einhängen aus; ismount verhindert, dass Fotos in
            # einem leeren, nicht eingehängten Ordner landen
            os.listdir(SMB_DIR)
            if not os.path.ismount(SMB_DIR):
                raise OSError("Freigabe nicht eingehängt")
            files = sorted(QUEUE_DIR.glob("mikro_*.jpg"))
            for f in files:
                shutil.copy2(f, SMB_DIR / f.name)
                if not KEEP_LOCAL_COPY:
                    f.unlink()
            extra = len(files) - 1
            msg = "Gespeichert ✓" + (f" (+{extra})" if extra > 0 else "")
            self.bridge.status.emit(msg)
            self.bridge.say.emit("gespeichert")
        except Exception as e:
            print(f"SMB-Upload fehlgeschlagen: {e}")
            self.bridge.status.emit("Server offline – lokal gespeichert")
            self.bridge.say.emit("lokal")

    # --- Wischen zum Verschieben -------------------------------------
    def eventFilter(self, obj, ev):
        if obj is self.holder and ev.type() == QEvent.Resize:
            self.place_preview()
        if obj is self.preview:
            t = ev.type()
            if t == QEvent.MouseButtonPress:
                self.drag_pos = ev.pos()
                self.tapping = True
                return True
            if t == QEvent.MouseMove and self.drag_pos is not None:
                d = ev.pos() - self.drag_pos
                if self.tapping and d.manhattanLength() < TAP_LIMIT:
                    return True
                self.tapping = False
                self.drag_pos = ev.pos()
                self.zoom.pan(-d.x() / self.preview.width(), -d.y() / self.preview.height())
                return True
            if t == QEvent.MouseButtonRelease:
                if self.drag_pos is not None and self.tapping and self.side.isVisible():
                    # erst nach dem Ereignis umbauen
                    QTimer.singleShot(0, lambda: self.show_bar(False))
                self.drag_pos = None
                return True
        return super().eventFilter(obj, ev)

    def keyPressEvent(self, ev):
        keys = {
            Qt.Key_Plus: self.zoom_in, Qt.Key_Minus: self.zoom_out,
            Qt.Key_0: self.reset, Qt.Key_Space: self.snapshot,
            Qt.Key_B: self.toggle_settings, Qt.Key_L: self.toggle_light, Qt.Key_Escape: self.close,
            Qt.Key_Left: lambda: self.zoom.pan(-PAN_STEP, 0),
            Qt.Key_Right: lambda: self.zoom.pan(PAN_STEP, 0),
            Qt.Key_Up: lambda: self.zoom.pan(0, -PAN_STEP),
            Qt.Key_Down: lambda: self.zoom.pan(0, PAN_STEP),
        }
        if ev.key() in keys:
            keys[ev.key()]()

    def closeEvent(self, ev):
        self.settings.save()
        self.speaker.stop()
        if self.light is not None:
            self.light.off()
        for b in self.gpio_buttons:
            b.close()
        super().closeEvent(ev)


def is_slow_pi():
    """Pi 3 und älter: Das volle Kamerabild ist für die Grafik zu groß."""
    try:
        model = Path("/proc/device-tree/model").read_text()
    except OSError:
        return False
    return not any(f"Raspberry Pi {n}" in model for n in ("4", "5", "Compute Module 4",
                                                          "Compute Module 5"))


def fix_preview_range():
    """Sagt der Grafik, dass das YUV-Live-Bild den vollen Wertebereich nutzt.

    Ohne den Hinweis ist das Live-Bild dunkler und kontrastreicher als das Foto.
    """
    from picamera2.previews import gl_helpers
    YUV_COLOR_SPACE_HINT, SAMPLE_RANGE_HINT = 0x327B, 0x327C
    ITU_REC601, YUV_FULL_RANGE, EGL_NONE = 0x327F, 0x3282, 0x3038
    original = gl_helpers.eglCreateImageKHR

    def create_image(display, context, target, buffer, attribs):
        values = list(attribs)
        if gl_helpers.str_to_fourcc("YU12") in values and values[-1] == EGL_NONE:
            values[-1:] = [YUV_COLOR_SPACE_HINT, ITU_REC601,
                           SAMPLE_RANGE_HINT, YUV_FULL_RANGE, EGL_NONE]
        return original(display, context, target, buffer, values)

    gl_helpers.eglCreateImageKHR = create_image


def main():
    picam2 = Picamera2()
    streams = {"main": {"size": CAMERA_SIZE, "format": "XBGR8888"}}
    if is_slow_pi():
        streams.update(lores={"size": PREVIEW_SIZE, "format": "YUV420"}, display="lores")
        fix_preview_range()
    config = picam2.create_preview_configuration(buffer_count=4, **streams)
    picam2.configure(config)
    picam2.options["quality"] = JPEG_QUALITY

    app = QApplication(["mikroskop"])
    app.setWindowIcon(QIcon(str(ICON_FILE)))
    win = MicroscopeWindow(picam2)
    picam2.start()
    win.settings.apply()   # gespeicherte Bild-Einstellungen laden
    win.showFullScreen()
    QTimer.singleShot(2000, lambda: win.speaker.say("bereit"))
    app.setOverrideCursor(Qt.BlankCursor)
    try:
        app.exec_()
    finally:
        picam2.stop()


if __name__ == "__main__":
    main()
