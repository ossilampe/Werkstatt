"""SMB-Einstellungen im Vollbild mit eigener Bildschirmtastatur."""

import os
import subprocess
import threading

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (QDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QSizePolicy, QVBoxLayout, QWidget)

HELPER = "/usr/local/sbin/mikroskop-smb"
MOUNT = "/mnt/mikroskop"

LETTERS = ["1234567890", "qwertzuiopü", "asdfghjklöä", "yxcvbnmß.-_"]
SYMBOLS = ["1234567890", "!\"§$%&/()=?", "+*#'~<>|@€^", ",;:\\{}[]°`´"]


def current_share():
    """(Server, Freigabe) aus /etc/fstab."""
    try:
        with open("/etc/fstab", encoding="utf-8") as f:
            for zeile in f:
                teile = zeile.split()
                if len(teile) > 2 and not zeile.lstrip().startswith("#") and teile[1] == MOUNT:
                    server, _, share = teile[0].lstrip("/").partition("/")
                    return server, share.replace("\\040", " ")
    except OSError:
        pass
    return "", ""


def call_helper(cmd, lines=()):
    """Ruft den Root-Helfer auf; Rückgabe (ok, Meldung). Passwort nur über stdin."""
    if not os.path.exists(HELPER):
        return False, "Erst freigeben: sudo bash smb-menue-einrichten.sh"
    try:
        p = subprocess.run(["sudo", "-n", HELPER, cmd], capture_output=True, text=True,
                           input="".join(z + "\n" for z in lines), timeout=70)
    except subprocess.TimeoutExpired:
        return False, "Zeitüberschreitung"
    except OSError as e:
        return False, str(e)
    if p.returncode and not p.stdout.strip():
        return False, "Keine Freigabe für sudo"
    return p.returncode == 0, p.stdout.strip()


class Keyboard(QWidget):
    """Einfache QWERTZ-Tastatur; schreibt in das Feld, das get_target liefert."""

    def __init__(self, get_target):
        super().__init__()
        self.get_target = get_target
        self.shift = False
        self.symbols = False
        self.keys = []
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)
        for r in range(4):
            row = QHBoxLayout()
            row.setSpacing(4)
            for c in range(len(LETTERS[r])):
                b = self._key("", lambda _=False, r=r, c=c: self._insert(self._char(r, c)))
                self.keys.append((b, r, c))
                row.addWidget(b)
            box.addLayout(row)
        row = QHBoxLayout()
        row.setSpacing(4)
        self.btn_shift = self._key("Groß", self._toggle_shift)
        self.btn_sym = self._key("?#+", self._toggle_symbols)
        for b, breite in ((self.btn_shift, 2), (self.btn_sym, 2),
                          (self._key("Leer", lambda: self._insert(" ")), 4),
                          (self._key("⌫", self._backspace, True), 2)):
            row.addWidget(b, breite)
        box.addLayout(row)
        self._labels()

    def _key(self, text, slot, repeat=False):
        b = QPushButton(text)
        b.setObjectName("key")
        b.setFocusPolicy(Qt.NoFocus)
        b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        b.setMinimumWidth(10)
        b.setAutoRepeat(repeat)
        b.clicked.connect(lambda _=False: slot())
        return b

    def _char(self, r, c):
        ch = (SYMBOLS if self.symbols else LETTERS)[r][c]
        return ch.upper() if self.shift and not self.symbols and ch != "ß" else ch

    def _labels(self):
        for b, r, c in self.keys:
            b.setText(self._char(r, c).replace("&", "&&"))
        for b, on in ((self.btn_shift, self.shift), (self.btn_sym, self.symbols)):
            b.setStyleSheet("background: #4a90d9;" if on else "")
        self.btn_sym.setText("abc" if self.symbols else "?#+")

    def _insert(self, ch):
        self.get_target().insert(ch)
        if self.shift:
            self.shift = False
            self._labels()

    def _backspace(self):
        self.get_target().backspace()

    def _toggle_shift(self):
        self.shift = not self.shift
        self._labels()

    def _toggle_symbols(self):
        self.symbols = not self.symbols
        self._labels()


class SmbDialog(QDialog):
    result_ready = pyqtSignal(bool, str)
    user_ready = pyqtSignal(str)

    def __init__(self, parent, style):
        super().__init__(parent)
        self.setStyleSheet(style + """
            QPushButton { font-size: 18px; border-radius: 8px; }
            QPushButton#key { font-size: 20px; border-width: 1px; }
            QPushButton:disabled { color: #777; }
            QLineEdit { background: #222; border: 2px solid #555; border-radius: 8px;
                        padding: 4px 8px; font-size: 18px; }
            QLineEdit:focus { border-color: #4a90d9; }""")
        self.busy = False
        self.fields = {}
        grid = QGridLayout()
        grid.setSpacing(6)
        for i, (key, label) in enumerate((("server", "Server"), ("share", "Freigabe"),
                                          ("user", "Benutzer"), ("pw", "Passwort"))):
            e = QLineEdit()
            e.setFixedHeight(40)
            e.setContextMenuPolicy(Qt.NoContextMenu)
            self.fields[key] = e
            grid.addWidget(QLabel(label), i // 2, (i % 2) * 2)
            grid.addWidget(e, i // 2, (i % 2) * 2 + 1)
        self.btn_show = QPushButton("Zeigen")
        self.btn_show.setCheckable(True)
        self.btn_show.setFixedSize(92, 40)
        self.btn_show.setFocusPolicy(Qt.NoFocus)
        self.btn_show.setAutoDefault(False)
        self.btn_show.toggled.connect(self._show_password)
        grid.removeWidget(self.fields["pw"])
        pw_row = QHBoxLayout()
        pw_row.setSpacing(6)
        pw_row.addWidget(self.fields["pw"], 1)
        pw_row.addWidget(self.btn_show)
        grid.addLayout(pw_row, 1, 3)
        for c in (1, 3):
            grid.setColumnStretch(c, 1)
        self.fields["pw"].setEchoMode(QLineEdit.Password)
        self.fields["server"].setPlaceholderText("192.168.1.10")
        self.fields["share"].setPlaceholderText("Freigabe/Unterordner")

        server, share = current_share()
        self.fields["server"].setText(server)
        self.fields["share"].setText(share)
        if server:
            self.fields["pw"].setPlaceholderText("gespeichert")

        self.status = QLabel("Eingehängt" if os.path.ismount(MOUNT) else "Nicht eingehängt")
        self.status.setWordWrap(True)
        self.btn_set = QPushButton("Verbinden")
        self.btn_set.setObjectName("foto")
        self.btn_set.clicked.connect(self._connect)
        self.btn_del = QPushButton("Trennen")
        self.btn_del.clicked.connect(self._disconnect)
        self.btn_back = QPushButton("Zurück")
        self.btn_back.clicked.connect(self.reject)
        bar = QHBoxLayout()
        bar.addWidget(self.status, 1)
        for b in (self.btn_set, self.btn_del, self.btn_back):
            b.setFixedSize(122, 42)
            b.setFocusPolicy(Qt.NoFocus)
            b.setAutoDefault(False)
            bar.addWidget(b)

        box = QVBoxLayout(self)
        box.setContentsMargins(8, 8, 8, 8)
        box.setSpacing(6)
        box.addLayout(grid)
        box.addLayout(bar)
        self.target = self.fields["server"]
        box.addWidget(Keyboard(self._target), 1)
        self.result_ready.connect(self._finished)
        self.user_ready.connect(self._show_user)
        self.fields["server"].setFocus()
        threading.Thread(target=self._load_user, daemon=True).start()

    def _target(self):
        f = self.focusWidget()
        if isinstance(f, QLineEdit):
            self.target = f
        return self.target

    def _show_password(self, on):
        self.fields["pw"].setEchoMode(QLineEdit.Normal if on else QLineEdit.Password)
        self.btn_show.setText("Verbergen" if on else "Zeigen")
        self.btn_show.setStyleSheet("font-size: 15px;")

    def _load_user(self):
        ok, text = call_helper("status")
        self._emit(self.user_ready, text if ok else "")

    @staticmethod
    def _emit(signal, *args):
        try:
            signal.emit(*args)
        except RuntimeError:
            pass        # Dialog inzwischen geschlossen

    def _show_user(self, name):
        if name and not self.fields["user"].text():
            self.fields["user"].setText(name)

    def _run(self, cmd, lines=()):
        self.busy = True
        for b in (self.btn_set, self.btn_del, self.btn_back):
            b.setEnabled(False)
        self.status.setText("Bitte warten …")
        threading.Thread(target=lambda: self._emit(self.result_ready, *call_helper(cmd, lines)),
                         daemon=True).start()

    def _connect(self):
        f = {k: e.text() for k, e in self.fields.items()}
        self._run("set", (f["server"].strip(), f["share"].strip().replace("\\", "/"),
                          f["user"].strip(), f["pw"]))

    def _disconnect(self):
        self._run("remove")

    def _finished(self, ok, text):
        self.busy = False
        for b in (self.btn_set, self.btn_del, self.btn_back):
            b.setEnabled(True)
        self.status.setText(text)
        self.status.setStyleSheet(f"color: {'#6fdc8c' if ok else '#ff8a80'};")
        if ok:
            self.fields["pw"].clear()
            self.btn_show.setChecked(False)
            self.fields["pw"].setPlaceholderText("gespeichert" if text == "Verbunden" else "")

    def reject(self):
        if not self.busy:       # laufenden Vorgang nicht abbrechen
            super().reject()
