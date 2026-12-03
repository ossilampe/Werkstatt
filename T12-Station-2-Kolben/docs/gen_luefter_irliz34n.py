"""Nur die Lüfter-Schaltung der T12-Station, mit IRLIZ34N (TO-220 FullPak, Logic Level) statt SMD-MOSFET.

Kanal 1: Netzteil-Lüfter an GPIO47, Kanal 2: Absaug-Lüfter an GPIO48 über GX12-5 (Pin 1/2).
Erzeugt docs/luefter_irliz34n.svg
"""
import os

B, H = 1200, 860
el = []
FONT = "font-family=\"'Segoe UI',Arial,sans-serif\""
SCHWARZ, ROT, BLAU, GRUEN, GRAU, IR = "#111111", "#C62828", "#1565C0", "#2E7D32", "#777777", "#AD1457"


def L(*pts, f=SCHWARZ, w=2.2):
    el.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linejoin="round"/>'
              % (" ".join("%g,%g" % p for p in pts), f, w))


def T(x, y, t, s=15, f=SCHWARZ, a="start", b=False):
    el.append('<text x="%g" y="%g" font-size="%g" fill="%s" text-anchor="%s" %s%s>%s</text>'
              % (x, y, s, f, a, FONT, ' font-weight="700"' if b else "", t.replace("&", "&amp;")))


def punkt(x, y, f=SCHWARZ):
    el.append('<circle cx="%g" cy="%g" r="4.5" fill="%s"/>' % (x, y, f))


def widerstand_v(x, y1, y2, name, wert, f=SCHWARZ):
    m = (y1 + y2) / 2
    L((x, y1), (x, m - 22), f=f)
    el.append('<rect x="%g" y="%g" width="16" height="44" fill="#FFFFFF" stroke="%s" stroke-width="2.2"/>' % (x - 8, m - 22, f))
    L((x, m + 22), (x, y2), f=f)
    T(x + 14, m - 2, name, 13, GRAU)
    T(x + 14, m + 14, wert, 14, f, b=True)


def widerstand_h(x1, x2, y, name, wert, f=SCHWARZ):
    m = (x1 + x2) / 2
    L((x1, y), (m - 22, y), f=f)
    el.append('<rect x="%g" y="%g" width="44" height="16" fill="#FFFFFF" stroke="%s" stroke-width="2.2"/>' % (m - 22, y - 8, f))
    L((m + 22, y), (x2, y), f=f)
    T(m, y - 14, "%s  %s" % (name, wert), 13, f, "middle", True)


def diode_v(x, y_k, y_a, name):                        # Kathode (Ring) oben
    m = (y_k + y_a) / 2
    L((x, y_k), (x, m - 12))
    el.append('<polygon points="%g,%g %g,%g %g,%g" fill="#FFFFFF" stroke="%s" stroke-width="2.2"/>'
              % (x - 12, m + 10, x + 12, m + 10, x, m - 10, SCHWARZ))
    L((x - 12, m - 11), (x + 12, m - 11), w=3)
    L((x, m + 10), (x, y_a))
    T(x - 18, m - 2, name, 13, GRAU, "end")
    T(x - 18, m + 14, "SB 120", 14, SCHWARZ, "end", True)


def luefter(x, y, name, zeile2):
    el.append('<circle cx="%g" cy="%g" r="26" fill="#FFFFFF" stroke="%s" stroke-width="2.4"/>' % (x, y, SCHWARZ))
    T(x, y + 7, "M", 22, SCHWARZ, "middle", True)
    T(x + 34, y - 6, name, 15, SCHWARZ, b=True)
    T(x + 34, y + 12, zeile2, 13, GRAU)
    T(x - 8, y - 32, "+ rot", 12, ROT, "end")
    T(x - 8, y + 44, "− schwarz", 12, SCHWARZ, "end")


def mosfet(x, y, name):                                # Drain oben (x, y-40), Source unten (x, y+40), Gate links (x-40, y)
    L((x, y - 40), (x, y - 18), (x - 14, y - 18))
    L((x, y + 40), (x, y + 18), (x - 14, y + 18))
    L((x - 14, y - 26), (x - 14, y + 26), w=3)
    L((x - 22, y - 20), (x - 22, y + 20), w=2.2)
    L((x - 40, y), (x - 22, y))
    el.append('<polygon points="%g,%g %g,%g %g,%g" fill="%s"/>' % (x - 14, y + 18, x - 4, y + 13, x - 4, y + 23, SCHWARZ))
    T(x + 10, y - 24, "2 D", 13, GRAU, b=True)
    T(x + 10, y + 36, "3 S", 13, GRAU, b=True)
    T(x - 40, y - 8, "1 G", 13, GRAU, "end", True)
    T(x + 12, y + 2, name, 13, GRAU)
    T(x + 12, y + 18, "IRLIZ34N", 14, SCHWARZ, b=True)


# ---------------------------------------------------------------- Titel
T(30, 38, "T12-Station – Lüfter-Schaltung mit IRLIZ34N", 24, SCHWARZ, b=True)
T(30, 62, "2 Kanäle, low-side geschaltet, 25 kHz PWM vom ESP32. IRLIZ34N = Logic Level (schaltet mit 3,3 V), FullPak-Gehäuse isoliert.", 14, GRAU)

# ---------------------------------------------------------------- Versorgung
el.append('<rect x="30" y="95" width="200" height="70" rx="8" fill="#FFF3F3" stroke="%s" stroke-width="2.5"/>' % ROT)
T(130, 122, "LM2596 (Lüfter)", 16, ROT, "middle", True)
T(130, 145, "24 V → 12 V einstellen!", 13, ROT, "middle")
L((230, 120), (1130, 120), f=ROT, w=3)
T(1135, 125, "+12 V", 15, ROT, b=True)
L((30, 150), (15, 150), (15, 700))
T(21, 185, "OUT−", 10, SCHWARZ)
T(130, 182, "IN: 24 V vom Netzteil", 11, GRAU, "middle")
T(236, 113, "OUT+", 10, ROT)
L((15, 700), (1130, 700), w=3)
T(1135, 705, "GND", 15, SCHWARZ, b=True)
T(60, 725, "GND verbinden: LM2596 OUT−, Waveshare GND (Leiste Pin 3), Source von Q1 und Q2", 13, GRAU)

# ---------------------------------------------------------------- Waveshare-Leiste
el.append('<rect x="30" y="270" width="160" height="170" rx="8" fill="#F4F4F4" stroke="%s" stroke-width="2.5"/>' % SCHWARZ)
T(40, 292, "Waveshare-Leiste", 14, SCHWARZ, b=True)
Y47, Y48, YG = 330, 380, 420
for n, pin, y, f in [("GPIO47", 21, Y47, BLAU), ("GPIO48", 23, Y48, GRUEN), ("GND", 3, YG, SCHWARZ)]:
    T(40, y + 5, "Pin %d" % pin, 12, GRAU)
    T(180, y + 5, n, 14, f, "end", True)
    punkt(190, y, f)
L((190, YG), (215, YG), (215, 700)); punkt(215, 700)

# ---------------------------------------------------------------- Kanal 1: Netzteil-Lüfter
X1 = 560
punkt(X1, 120, ROT); L((X1, 120), (X1, 200), f=ROT)
luefter(X1, 226, "Netzteil-Lüfter", "12 V, im Gehäuse")
L((X1, 252), (X1, 330))
punkt(X1, 330)
L((X1, 175), (X1 - 80, 175), (X1 - 80, 185)); punkt(X1, 175, ROT)
diode_v(X1 - 80, 185, 290, "D1")
L((X1 - 80, 290), (X1 - 80, 300), (X1, 300)); punkt(X1, 300)
mosfet(X1, 370, "Q1")
L((X1, 410), (X1, 700)); punkt(X1, 700)
widerstand_h(190, X1 - 40, Y47, "R1", "100 Ω", BLAU)
L((X1 - 40, Y47), (X1 - 40, 370))
punkt(X1 - 70, Y47, BLAU)
widerstand_v(X1 - 70, Y47, 470, "R2", "100 kΩ")
L((X1 - 70, 470), (X1 - 70, 700)); punkt(X1 - 70, 700)
T(X1 + 12, 460, "Drehzahl nach DS18B20:", 13, BLAU)
T(X1 + 12, 477, "aus unter Start-Temperatur, 30–100 %", 13, GRAU)

# ---------------------------------------------------------------- Kanal 2: Absaugung über GX12-5 Pin 1/2
X2 = 900
punkt(X2, 120, ROT)
L((X2, 120), (X2, 140))
el.append('<rect x="%g" y="140" width="20" height="50" fill="#FFFFFF" stroke="%s" stroke-width="2.2"/>' % (X2 - 10, ROT))
L((X2 - 10, 165), (X2 + 10, 165), f=ROT)
T(X2 + 18, 160, "F1", 13, GRAU)
T(X2 + 18, 177, "MINI TR 1 A träge", 14, ROT, b=True)
L((X2, 190), (X2, 222))
el.append('<rect x="%g" y="222" width="36" height="58" rx="6" fill="#FBEFF4" stroke="%s" stroke-width="2.4"/>' % (X2 - 18, IR))
for nr, y, f in [(1, 236, ROT), (2, 266, SCHWARZ)]:
    el.append('<circle cx="%g" cy="%g" r="9" fill="#FFFFFF" stroke="%s" stroke-width="2"/>' % (X2, y, f))
    T(X2, y + 4, str(nr), 11, f, "middle", True)
T(X2 + 34, 236, "GX12-5 vorne (Absaugung)", 15, SCHWARZ, b=True)
T(X2 + 34, 254, "Pin 1 = +12 V → Absaug-Lüfter + (rot)", 13, ROT)
T(X2 + 34, 271, "Pin 2 = Lüfter − (schwarz), NICHT GND", 13, SCHWARZ)
T(X2 + 34, 290, "D2 direkt an Pin 1/2 der Buchse löten", 12, GRAU)
L((X2, 275), (X2, 330)); punkt(X2, 330)
punkt(X2, 205, ROT)
L((X2, 205), (X2 - 80, 205), (X2 - 80, 215))
diode_v(X2 - 80, 215, 290, "D2")
L((X2 - 80, 290), (X2 - 80, 300), (X2, 300)); punkt(X2, 300)
mosfet(X2, 370, "Q2")
L((X2, 410), (X2, 700)); punkt(X2, 700)
L((190, Y48), (240, Y48)); punkt(240, Y48, GRUEN)
L((240, Y48), (240, 520))
# Leitung kreuzt R2 (x = X1-70) und Q1 (x = X1) ohne Verbindung -> Brückenbögen
for xs, xe in [(240, X1 - 82), (X1 - 58, X1 - 12)]:
    L((xs, 520), (xe, 520), f=GRUEN)
for xm in (X1 - 70, X1):
    el.append('<path d="M%g 520 A 12 12 0 0 1 %g 520" fill="none" stroke="%s" stroke-width="2.2"/>' % (xm - 12, xm + 12, GRUEN))
widerstand_h(X1 + 12, X2 - 40, 520, "R3", "100 Ω", GRUEN)
L((X2 - 40, 520), (X2 - 40, 370))
punkt(X2 - 70, 520, GRUEN)
widerstand_v(X2 - 70, 520, 690, "R4", "100 kΩ")
L((X2 - 70, 690), (X2 - 70, 700)); punkt(X2 - 70, 700)
T(X2 + 12, 460, "Absaugung: Auto / Hand (IR) /", 13, GRUEN)
T(X2 + 12, 477, "Auto + Hand / immer an / aus", 13, GRAU)

# ---------------------------------------------------------------- Anschlussbild TO-220 FullPak
XP, YP = 40, 755
el.append('<rect x="%g" y="%g" width="1120" height="90" rx="10" fill="#FAFAFA" stroke="#DDDDDD" stroke-width="1.5"/>' % (XP - 10, YP - 15))
# Gehäuse
el.append('<rect x="%g" y="%g" width="70" height="40" rx="4" fill="#333333"/>' % (XP + 10, YP - 5))
T(XP + 45, YP + 13, "IRLIZ34N", 10, "#FFFFFF", "middle", True)
T(XP + 45, YP + 27, "Schrift zu dir", 9, "#BBBBBB", "middle")
for i, (nr, n, f) in enumerate([(1, "G", BLAU), (2, "D", SCHWARZ), (3, "S", SCHWARZ)]):
    x = XP + 25 + i * 20
    L((x, YP + 35), (x, YP + 62), w=3, f="#888888")
    T(x, YP + 72, "%d %s" % (nr, n), 11, f, "middle", True)
T(XP + 120, YP + 8, "Anschlüsse IRLIZ34N (TO-220 FullPak, Schrift zu dir, Beine nach unten):", 14, SCHWARZ, b=True)
T(XP + 120, YP + 28, "1 = Gate (100 Ω zum GPIO, 100 kΩ nach GND) · 2 = Drain (Lüfter −) · 3 = Source (GND)", 14, SCHWARZ)
T(XP + 120, YP + 48, "FullPak: Gehäuse komplett isoliert – keine Isolierscheibe nötig, Kühlkörper bei Lüfterströmen nicht nötig.", 13, GRAU)
T(XP + 120, YP + 66, "Geht auch: IRLZ44N (gleiche Pinfolge, Fahne = Drain!). Nicht geeignet: IRF640, IRF540, IRFZ44N (brauchen 10 V am Gate), IRF9Z24N (P-Kanal).", 13, GRAU)

el.insert(0, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d"><rect width="%d" height="%d" fill="#FFFFFF"/>'
          % (B, H, B, H, B, H))
el.append("</svg>\n")
ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "luefter_irliz34n.svg")
open(ziel, "w", encoding="utf-8").write("".join(el))
print(ziel)
