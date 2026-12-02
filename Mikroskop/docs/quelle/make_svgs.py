"""Erzeugt den Schaltplan als SVG."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
OUT.mkdir(parents=True, exist_ok=True)
FONT = "font-family='DejaVu Sans, Arial, sans-serif'"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, t, size=14, anchor="start", fill="#222", weight="normal"):
    return (f"<text x='{x}' y='{y}' font-size='{size}' text-anchor='{anchor}' "
            f"fill='{fill}' font-weight='{weight}' {FONT}>{esc(t)}</text>")


def line(pts, color="#222", w=2.5, dash=None):
    d = " ".join(f"{x},{y}" for x, y in pts)
    da = f" stroke-dasharray='{dash}'" if dash else ""
    return (f"<polyline points='{d}' fill='none' stroke='{color}' stroke-width='{w}' "
            f"stroke-linejoin='round' stroke-linecap='round'{da}/>")


def rect(x, y, w, h, fill, stroke="#333", rx=8, sw=2):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>"


def dot(x, y, r=4, c="#222"):
    return f"<circle cx='{x}' cy='{y}' r='{r}' fill='{c}'/>"


def button_symbol(x1, x2, y, color="#222"):
    """Taster (Schließer) zwischen x1 und x2 auf Höhe y."""
    m = (x1 + x2) / 2
    return "".join([
        f"<circle cx='{x1}' cy='{y}' r='4' fill='white' stroke='{color}' stroke-width='2'/>",
        f"<circle cx='{x2}' cy='{y}' r='4' fill='white' stroke='{color}' stroke-width='2'/>",
        line([(x1 - 2, y - 10), (x2 + 2, y - 10)], color, 2.5),
        line([(m, y - 10), (m, y - 20)], color, 2),
        line([(m - 7, y - 20), (m + 7, y - 20)], color, 2.5),
    ])


# ------------------------------------------------------------------
# Schaltplan
# ------------------------------------------------------------------
def wiring():
    W, H = 1100, 1150
    s = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>",
         f"<rect width='{W}' height='{H}' fill='white'/>",
         text(W / 2, 30, "Digitales Mikroskop – Verdrahtung", 22, "middle", weight="bold")]
    ROT, ORA, GRUEN, GRAU, BLAU = "#c0392b", "#e67e22", "#27ae60", "#555", "#2980b9"

    # --- obere Reihe: Komponenten ---
    s.append(rect(40, 60, 170, 70, "#fdf2d0"))
    s.append(text(125, 90, "Step-down 5 V", 15, "middle", weight="bold"))
    s.append(text(125, 112, "5,1 V / 3 A", 13, "middle"))

    s.append(rect(40, 165, 170, 95, "#e3e9f5"))
    s.append(text(125, 195, "HQ-Kamera", 15, "middle", weight="bold"))
    s.append(text(125, 217, "IMX477, 12,3 MP", 13, "middle"))
    s.append(text(125, 237, "+ Mikroskop-Objektiv", 13, "middle"))

    s.append(rect(330, 55, 330, 210, "#2e7d4f", "#1d5234"))
    s.append(text(495, 155, "Raspberry Pi 3B / 4", 20, "middle", "white", "bold"))
    s.append(rect(380, 64, 230, 26, "#1a1a1a", "#000", 3))
    for i in range(20):
        s.append(dot(388 + i * 11.3, 71, 2.6, "#d4af37"))
        s.append(dot(388 + i * 11.3, 83, 2.6, "#d4af37"))
    s.append(text(495, 108, "40-Pin GPIO (Pin 1 links)", 12, "middle", "white"))
    s.append(rect(320, 80, 22, 34, "#bbb", "#555", 3))
    s.append(text(350, 102, "USB-Strom", 11, "start", "white"))
    s.append(rect(395, 200, 60, 14, "#f0f0f0", "#555", 2))
    s.append(text(425, 232, "CAMERA (CSI)", 11, "middle", "white"))
    s.append(rect(600, 150, 14, 60, "#f0f0f0", "#555", 2))
    s.append(text(590, 245, "DISPLAY (DSI)", 11, "end", "white"))

    s.append(rect(810, 55, 250, 150, "#222", "#000"))
    s.append(rect(825, 68, 220, 124, "#3d5a80", "#3d5a80", 3))
    s.append(text(935, 125, "7\" Touch Display", 16, "middle", "white", "bold"))
    s.append(text(935, 147, "800 × 480, DSI", 13, "middle", "white"))
    s.append(rect(880, 205, 110, 26, "#2e7d4f", "#1d5234", 4))
    s.append(text(935, 223, "Adapterplatine", 11, "middle", "white"))

    s.append(line([(210, 97), (320, 97)], ROT, 4))
    s.append(line([(210, 212), (300, 212), (300, 207), (395, 207)], ORA, 8))
    s.append(text(255, 198, "Flachband CSI", 11, "middle", ORA))
    s.append(line([(614, 180), (760, 180), (760, 218), (880, 218)], ORA, 8))
    s.append(text(705, 170, "Flachband DSI", 11, "middle", ORA))

    # --- Pinleiste ---
    y0, dy = 330, 30
    xo, xe = 530, 570
    s.append(text(550, 305, "GPIO-Leiste (Draufsicht, Pins 1–40)", 14, "middle", weight="bold"))
    s.append(rect(510, y0 - 18, 80, 20 * dy + 6, "#1a1a1a", "#000", 4))
    pins = [("3V3", "5V"), ("GPIO2", "5V"), ("GPIO3", "GND"), ("GPIO4", "GPIO14"),
            ("GND", "GPIO15"), ("GPIO17", "GPIO18"), ("GPIO27", "GND"),
            ("GPIO22", "GPIO23"), ("3V3", "GPIO24"), ("GPIO10", "GND"),
            ("GPIO9", "GPIO25"), ("GPIO11", "GPIO8"), ("GND", "GPIO7"), ("ID_SD", "ID_SC"),
            ("GPIO5", "GND"), ("GPIO6", "GPIO12"), ("GPIO13", "GND"), ("GPIO19", "GPIO16"),
            ("GPIO26", "GPIO20"), ("GND", "GPIO21")]
    used = {1, 2, 4, 6, 9, 11, 13, 14, 16, 18, 19, 25, 33, 34, 39}

    def pin_color(name):
        return {"5V": ROT, "3V3": ORA, "GND": GRAU}.get(name, GRUEN)

    for r, (lo, le) in enumerate(pins):
        y = y0 + r * dy
        for col, name, x, anchor, lx in ((0, lo, xo, "end", 500), (1, le, xe, "start", 600)):
            n = 2 * r + 1 + col
            hl = n in used
            s.append(f"<circle cx='{x}' cy='{y}' r='12' fill='{pin_color(name)}' stroke='{'#f1c40f' if hl else '#000'}' stroke-width='{3 if hl else 1}'/>")
            s.append(text(x, y + 4, str(n), 10, "middle", "white", "bold"))
            s.append(text(lx, y + 5, name, 13, anchor, "#222" if hl else "#999", "bold" if hl else "normal"))

    def py(n):
        return y0 + ((n - 1) // 2) * dy

    # --- Drehgeber KY-040 ---
    s.append(text(215, 388, "Drehgeber KY-040", 14, "middle", weight="bold"))
    s.append(rect(150, 398, 130, 165, "#2c3e50", "#1a252f"))
    s.append(f"<circle cx='185' cy='480' r='24' fill='#7f8c8d' stroke='#222' stroke-width='2'/>")
    s.append(f"<circle cx='185' cy='480' r='14' fill='#95a5a6' stroke='#222' stroke-width='1.5'/>")
    for y, lab in ((420, "+"), (450, "GND"), (480, "CLK"), (510, "DT"), (540, "SW")):
        s.append(text(272, y + 5, lab, 12, "end", "white", "bold"))
        s.append(dot(280, y, 3.5, "#d4af37"))
    s.append(line([(280, 420), (400, 420), (400, py(1)), (440, py(1))], ORA, 2.5))
    s.append(line([(280, 450), (440, 450)], GRAU, 2.5))
    s.append(line([(280, 480), (440, 480)], GRUEN, 2.5))
    s.append(line([(280, 510), (440, 510)], GRUEN, 2.5))
    s.append(text(140, 485, "Drehen = Zoom", 13, "end", weight="bold"))
    s.append(text(290, 545, "SW frei", 11, "start", "#999"))
    s.append(text(215, 582, "„+“ an 3,3 V (Pin 1),", 11, "middle", ROT, "bold"))
    s.append(text(215, 597, "nicht an 5 V!", 11, "middle", ROT, "bold"))

    # --- Taster S1 Foto: GPIO10 (Pin 19) gegen GND Pin 25 ---
    y = py(19)
    s.append(line([(440, y), (410, y)], GRUEN, 2.5))
    s.append(button_symbol(360, 410, y))
    s.append(line([(360, y), (360, py(25)), (440, py(25))], GRAU, 2.5))
    s.append(text(385, y - 30, "Taster S1 Foto", 11, "middle", GRAU))

    # --- Taster S2 (1:1) und S3 (Licht) gegen GND Pin 14 ---
    bus_r = 940
    y16, y14 = py(16), py(14)
    s.append(line([(660, y16), (800, y16)], GRUEN, 2.5))
    s.append(button_symbol(800, 850, y16))
    s.append(line([(850, y16), (bus_r, y16), (bus_r, y14), (660, y14)], GRAU, 2.5))
    s.append(dot(bus_r, y16))
    s.append(text(bus_r + 12, y16 + 5, "1:1", 14, "start", weight="bold"))
    s.append(text(825, y16 + 34, "Taster S2", 12, "middle", GRAU))
    s.append(line([(660, py(18)), (780, py(18)), (780, 625), (800, 625)], GRUEN, 2.5))
    s.append(button_symbol(800, 850, 625))
    s.append(line([(850, 625), (bus_r, 625), (bus_r, y16)], GRAU, 2.5))
    s.append(text(bus_r + 12, 630, "Licht", 14, "start", weight="bold"))
    s.append(text(825, 650, "Taster S3", 12, "middle", GRAU))

    # --- LED-Ring 12 V über MOSFET IRLZ44N ---
    s.append(rect(30, 612, 100, 78, "#fdf2d0"))
    s.append(text(80, 632, "Step-down", 12, "middle", weight="bold"))
    s.append(text(80, 648, "12 V", 12, "middle", weight="bold"))
    s.append(text(120, 668, "+", 13, "end", weight="bold"))
    s.append(text(120, 685, "−", 13, "end", weight="bold"))
    s.append(dot(130, 663, 3.5, "#d4af37")); s.append(dot(130, 680, 3.5, "#d4af37"))
    s.append(f"<circle cx='225' cy='700' r='34' fill='none' stroke='#333' stroke-width='12'/>")
    for i in range(12):
        import math
        a = i * math.pi / 6
        s.append(dot(225 + 34 * math.cos(a), 700 + 34 * math.sin(a), 4, "#fff6a0"))
    s.append(text(273, 683, "LED-Ring", 13, "start", weight="bold"))
    s.append(text(273, 700, "60 mm, 12 V", 13, "start", weight="bold"))
    s.append(line([(130, 663), (170, 663), (170, 650), (225, 650), (225, 666)], ROT, 3))
    s.append(text(236, 655, "+", 13, weight="bold"))
    s.append(text(236, 760, "−", 13, weight="bold"))
    s.append(line([(225, 734), (225, 790)], "#222", 2.5))
    # MOSFET-Symbol (N-Kanal)
    s.append(line([(200, 792), (200, 828)], "#222", 3))
    s.append(line([(208, 790), (208, 830)], "#222", 3))
    s.append(line([(208, 795), (225, 795), (225, 790)], "#222", 2.5))
    s.append(line([(208, 825), (225, 825), (225, 900)], "#222", 2.5))
    s.append(line([(208, 810), (225, 810)], "#222", 2))
    s.append("<path d='M210,810 l10,-5 v10 z' fill='#222'/>")
    s.append(text(233, 800, "D", 11)); s.append(text(233, 830, "S", 11)); s.append(text(182, 815, "G", 11))
    s.append(line([(200, 810), (270, 810), (300, 810)], "#222", 2.5))
    s.append(rect(300, 801, 50, 18, "white", "#222", 2))
    s.append(text(325, 794, "100 Ω", 12, "middle"))
    s.append(line([(350, 810), (440, 810)], GRUEN, 2.5))
    s.append(dot(270, 810))
    s.append(line([(270, 810), (270, 828)], "#222", 2.5))
    s.append(rect(261, 828, 18, 46, "white", "#222", 2))
    s.append(text(285, 856, "100 kΩ", 12))
    s.append(line([(270, 874), (270, 900)], "#222", 2.5))
    s.append(line([(130, 680), (145, 680), (145, 900), (440, 900)], GRAU, 2.5))
    s.append(dot(225, 900)); s.append(dot(270, 900))
    s.append(text(152, 918, "MOSFET IRLZ44N (Logic-Level)", 11, "start", weight="bold"))
    s.append(text(40, 948, "GND vom 12-V-Kreis und GND vom Pi verbinden!", 12, "start", ROT, "bold"))

    # --- Display-Strom von Pin 2 / 6 ---
    s.append(line([(650, py(2)), (1010, py(2)), (1010, 231)], ROT, 3))
    s.append(line([(660, py(6)), (1040, py(6)), (1040, 231), (990, 231), (990, 226)], "#333", 3))
    s.append(line([(1010, 231), (1010, 226)], ROT, 3))
    s.append(text(1025, py(2) - 8, "5V → Display", 12, "end", ROT))
    s.append(text(1040, py(6) - 8, "GND → Display", 12, "end", "#333"))
    s.append(text(895, 262, "Jumper 5V/GND (nur falls Display", 11, "middle", GRAU))
    s.append(text(895, 277, "nicht separat per USB versorgt)", 11, "middle", GRAU))

    # --- Verstärker 8002A an der Klinke ---
    s.append(rect(860, 690, 150, 230, "#e3e9f5"))
    s.append(text(1002, 717, "8002A", 15, "end", weight="bold"))
    s.append(text(1002, 734, "Verstärker", 12, "end"))
    s.append(text(1002, 749, "(analog, mono)", 11, "end", GRAU))
    for y, lab in ((720, "VCC"), (810, "GND"), (850, "L"), (875, "GND"), (900, "R")):
        s.append(text(868, y + 5, lab, 12, weight="bold"))
    for y, lab in ((790, "V1"), (820, "V2")):
        s.append(text(1002, y + 5, lab, 12, "end", weight="bold"))
        s.append(line([(1010, y), (1045, y)], "#222", 2.5))
    s.append("<path d='M1045,780 h14 l22,-18 v82 l-22,-18 h-14 z' fill='#ddd' stroke='#222' stroke-width='2'/>")
    s.append(text(1080, 860, "8 Ω, 2 W", 12, "end", GRAU))
    s.append(text(935, 940, "V1/V2 nie an GND!", 12, "middle", ROT, "bold"))
    s.append(line([(650, py(4)), (760, py(4)), (760, 720), (860, 720)], ROT, 3))
    s.append(line([(660, py(34)), (860, py(34))], "#333", 3))
    s.append(rect(665, 835, 120, 80, "#f7f7f7"))
    for y, lab, c in ((850, "Spitze", BLAU), (875, "Hülse", GRAU), (900, "Ring", BLAU)):
        s.append(text(776, y + 4, lab, 11, "end"))
        s.append(line([(785, y), (860, y)], c, 2.5))
    s.append(text(725, 932, "Klinke 3,5 mm", 12, "middle", weight="bold"))
    s.append(text(725, 947, "in die Audiobuchse vom Pi", 11, "middle", GRAU))

    # --- Stromversorgung (untere Reihe) ---
    yy = 985
    s.append(text(40, yy, "Stromversorgung", 14, "start", weight="bold"))
    s.append(rect(40, yy + 12, 150, 62, "#fdf2d0"))
    s.append(text(115, yy + 38, "Hohlbuchse", 13, "middle", weight="bold"))
    s.append(text(115, yy + 58, "Steckernetzteil 12–24 V", 11, "middle"))
    s.append(line([(190, yy + 43), (250, yy + 43)], ROT, 3))
    s.append(rect(250, yy + 25, 70, 36, "#eee"))
    s.append(text(285, yy + 48, "Schalter", 12, "middle", weight="bold"))
    s.append(line([(320, yy + 43), (370, yy + 43)], ROT, 3))
    s.append(dot(370, yy + 43))
    s.append(line([(370, yy + 43), (370, yy + 27), (410, yy + 27)], ROT, 3))
    s.append(line([(370, yy + 43), (370, yy + 63), (410, yy + 63)], ROT, 3))
    s.append(rect(410, yy + 12, 170, 30, "#fdf2d0", rx=5))
    s.append(text(495, yy + 32, "Step-down 5,1 V → Pi (USB)", 12, "middle", weight="bold"))
    s.append(rect(410, yy + 48, 170, 30, "#fdf2d0", rx=5))
    s.append(text(495, yy + 68, "Step-down 12 V → LED-Ring", 12, "middle", weight="bold"))
    s.append(text(600, yy + 32, "Ausgang vor dem Anschließen einstellen und messen.", 12, "start", GRAU))
    s.append(text(600, yy + 68, "Mit 12-V-Netzteil entfällt dieser Step-down.", 12, "start", GRAU))

    # --- Legende ---
    ly = 1085
    s.append(line([(40, ly), (1060, ly)], "#ddd", 1))
    items = [(GRUEN, "GPIO (Eingang, interner Pull-up)"), (GRAU, "GND"), (ROT, "5 V / 12 V"),
             (ORA, "3,3 V / Flachband"), (BLAU, "Audio (Klinke)")]
    x = 40
    for c, t in items:
        s.append(f"<rect x='{x}' y='{ly + 14}' width='22' height='10' fill='{c}'/>")
        s.append(text(x + 30, ly + 24, t, 12))
        x += 250 if t.startswith("GPIO") else 170
    s.append(text(40, ly + 48, "Taster ohne Widerstände: die Software schaltet die internen Pull-ups ein. "
                  "Taster drücken = Pin wird auf GND gezogen.", 12, "start", GRAU))
    s.append("</svg>")
    (OUT / "schaltplan.svg").write_text("\n".join(s), encoding="utf-8")


wiring()
print("ok")
