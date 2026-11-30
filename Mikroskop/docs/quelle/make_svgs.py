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
    W, H = 1100, 1040
    s = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>",
         f"<rect width='{W}' height='{H}' fill='white'/>",
         text(W / 2, 30, "Digitales Mikroskop – Verdrahtung", 22, "middle", weight="bold")]

    # --- obere Reihe: Komponenten ---
    s.append(rect(40, 60, 170, 70, "#fdf2d0"))
    s.append(text(125, 90, "Netzteil", 15, "middle", weight="bold"))
    s.append(text(125, 112, "USB-C 5,1 V / 3 A", 13, "middle"))

    s.append(rect(40, 165, 170, 95, "#e3e9f5"))
    s.append(text(125, 195, "HQ-Kamera", 15, "middle", weight="bold"))
    s.append(text(125, 217, "IMX477, 12,3 MP", 13, "middle"))
    s.append(text(125, 237, "+ Mikroskop-Objektiv", 13, "middle"))

    s.append(rect(330, 55, 330, 210, "#2e7d4f", "#1d5234"))
    s.append(text(495, 155, "Raspberry Pi 4", 20, "middle", "white", "bold"))
    # 40-Pin-Leiste oben
    s.append(rect(380, 64, 230, 26, "#1a1a1a", "#000", 3))
    for i in range(20):
        s.append(dot(388 + i * 11.3, 71, 2.6, "#d4af37"))
        s.append(dot(388 + i * 11.3, 83, 2.6, "#d4af37"))
    s.append(text(495, 108, "40-Pin GPIO (Pin 1 links)", 12, "middle", "white"))
    # Ports
    s.append(rect(320, 80, 22, 34, "#bbb", "#555", 3))
    s.append(text(350, 102, "USB-C", 11, "start", "white"))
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

    # Verbindungen oben
    s.append(line([(210, 97), (320, 97)], "#c0392b", 4))
    s.append(line([(210, 212), (300, 212), (300, 207), (395, 207)], "#e67e22", 8))
    s.append(text(255, 198, "Flachband CSI", 11, "middle", "#e67e22"))
    s.append(line([(614, 180), (760, 180), (760, 218), (880, 218)], "#e67e22", 8))
    s.append(text(705, 170, "Flachband DSI", 11, "middle", "#e67e22"))

    # --- Detail Pinleiste ---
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
    used = {2, 4, 6, 9, 11, 12, 13, 14, 15, 16, 18, 33, 34, 35, 39, 40}

    def pin_color(name):
        if name == "5V":
            return "#c0392b"
        if name == "3V3":
            return "#e67e22"
        if name == "GND":
            return "#555"
        return "#27ae60"

    for r, (lo, le) in enumerate(pins):
        y = y0 + r * dy
        for col, name, x, anchor, lx in ((0, lo, xo, "end", 500), (1, le, xe, "start", 600)):
            n = 2 * r + 1 + col
            c = pin_color(name)
            hl = n in used
            s.append(f"<circle cx='{x}' cy='{y}' r='12' fill='{c}' stroke='{'#f1c40f' if hl else '#000'}' stroke-width='{3 if hl else 1}'/>")
            s.append(text(x, y + 4, str(n), 10, "middle", "white", "bold"))
            s.append(text(lx, y + 5, name, 13, anchor, "#222" if hl else "#999",
                          "bold" if hl else "normal"))

    def py(n):
        return y0 + ((n - 1) // 2) * dy

    # Drehgeber (links) und Foto-Taster
    s.append(rect(150, py(9) - 24, 130, 2 * dy + 48, "#f0f0f0"))
    s.append(f"<circle cx='190' cy='{py(11)}' r='26' fill='#ccc' stroke='#333' stroke-width='2'/>")
    s.append(line([(190, py(11)), (190, py(11) - 20)], "#333", 3))
    for n, lab, c in ((9, "C", "#555"), (11, "A", "#27ae60"), (13, "B", "#27ae60")):
        s.append(line([(440, py(n)), (280, py(n))], c, 2.5))
        s.append(text(270, py(n) + 5, lab, 13, "end", weight="bold"))
    s.append(text(140, py(11) - 4, "Drehgeber", 14, "end", weight="bold"))
    s.append(text(140, py(11) + 14, "Zoom", 14, "end", weight="bold"))
    y = py(15) + 22
    s.append(line([(440, py(15)), (390, py(15)), (390, y), (300, y)], "#27ae60", 2.5))
    s.append(button_symbol(250, 300, y))
    s.append(line([(250, y), (220, y), (220, y + 32), (340, y + 32), (340, py(9))], "#555", 2.5))
    s.append(dot(340, py(9)))
    s.append(text(210, y + 5, "Foto", 14, "end", weight="bold"))
    s.append(text(275, y + 24, "Taster S1", 12, "middle", "#555"))

    # rechter Taster (Reset) gegen GND Pin 14
    bus_r = 940
    y16, y14 = py(16), py(14)
    s.append(line([(660, y16), (800, y16)], "#27ae60", 2.5))
    s.append(button_symbol(800, 850, y16))
    s.append(line([(850, y16), (bus_r, y16), (bus_r, y14), (660, y14)], "#555", 2.5))
    s.append(dot(bus_r, y16))
    s.append(text(bus_r + 12, y16 + 5, "Reset 1:1", 14, "start", weight="bold"))
    s.append(text(825, y16 + 34, "Taster S2", 12, "middle", "#555"))

    # Licht-Taster
    s.append(line([(660, py(18)), (780, py(18)), (780, 625), (800, 625)], "#27ae60", 2.5))
    s.append(button_symbol(800, 850, 625))
    s.append(line([(850, 625), (bus_r, 625), (bus_r, y16)], "#555", 2.5))
    s.append(text(bus_r + 12, 630, "Licht", 14, "start", weight="bold"))
    s.append(text(825, 650, "Taster S3", 12, "middle", "#555"))

    # 2 weiße LEDs über Transistor (links unten)
    y33, y39 = py(33), py(39)
    s.append(line([(440, y33), (345, y33)], "#27ae60", 2.5))
    s.append(rect(295, y33 - 9, 50, 18, "white", "#222", 2))
    s.append(text(320, y33 - 15, "1 kΩ", 12, "middle"))
    s.append(line([(295, y33), (216, y33)], "#222", 2.5))
    s.append(f"<circle cx='225' cy='{y33}' r='24' fill='none' stroke='#222' stroke-width='2'/>")
    s.append(line([(216, y33 - 14), (216, y33 + 14)], "#222", 4))
    s.append(line([(216, y33 - 6), (232, y33 - 18), (232, 760)], "#222", 2.5))
    s.append(line([(216, y33 + 6), (232, y33 + 18), (232, y39), (440, y39)], "#555", 2.5))
    s.append("<path d='M%d,%d l-11,-2 l6,-8 z' fill='#222'/>" % (232, y33 + 18))
    s.append(text(188, y33 + 5, "BC337", 12, "end", weight="bold"))
    s.append(text(246, y33 - 26, "C", 11))
    s.append(text(246, y33 + 34, "E", 11))
    s.append(line([(150, 760), (314, 760)], "#222", 2.5))
    s.append(dot(232, 760))
    s.append(line([(150, 620), (314, 620)], "#c0392b", 3))
    s.append(line([(232, 620), (232, 608)], "#c0392b", 3))
    for lx, lab in ((150, "LED 1"), (314, "LED 2")):
        s.append(line([(lx, 620), (lx, 632)], "#c0392b", 3))
        s.append(rect(lx - 9, 632, 18, 46, "white", "#222", 2))
        s.append(text(lx + 15, 660, "100 Ω", 12))
        s.append(line([(lx, 678), (lx, 702)], "#222", 2.5))
        s.append(f"<path d='M{lx - 14},702 h28 l-14,24 z' fill='#fff200' stroke='#222' stroke-width='2'/>")
        s.append(line([(lx - 14, 728), (lx + 14, 728)], "#222", 3))
        s.append(line([(lx, 728), (lx, 760)], "#222", 2.5))
        s.append(text(lx + 22, 722, lab, 12, weight="bold"))
    s.append(text(222, 640, "5 V von Pin 4", 12, "middle", "#c0392b", "bold"))

    # Display-Stromversorgung von Pin 2 (5V) und Pin 6 (GND)
    s.append(line([(650, py(2)), (1010, py(2)), (1010, 231)], "#c0392b", 3))
    s.append(line([(660, py(6)), (1040, py(6)), (1040, 231), (990, 231), (990, 226)], "#333", 3))
    s.append(line([(1010, 231), (1010, 226)], "#c0392b", 3))
    s.append(text(1025, py(2) - 8, "5V → Display", 12, "end", "#c0392b"))
    s.append(text(1040, py(6) - 8, "GND → Display", 12, "end", "#333"))
    s.append(text(895, 262, "Jumper 5V/GND (nur falls Display", 11, "middle", "#555"))
    s.append(text(895, 277, "nicht separat per USB versorgt)", 11, "middle", "#555"))

    # Verstärker MAX98357A mit Lautsprecher
    s.append(rect(860, 685, 150, 240, "#e3e9f5"))
    s.append(text(1000, 775, "MAX98357A", 14, "end", weight="bold"))
    s.append(text(1000, 793, "I²S-Verstärker", 12, "end"))
    for y, lab in ((720, "VIN"), (750, "BCLK"), (810, "GND"), (870, "DIN"), (900, "LRC")):
        s.append(text(868, y + 5, lab, 12, weight="bold"))
    s.append(line([(650, py(4)), (760, py(4)), (760, 720), (860, 720)], "#c0392b", 3))
    s.append(line([(660, py(12)), (720, py(12)), (720, 750), (860, 750)], "#8e44ad", 2.5))
    s.append(line([(660, py(34)), (860, py(34))], "#333", 3))
    s.append(line([(660, py(40)), (800, py(40)), (800, 870), (860, 870)], "#8e44ad", 2.5))
    s.append(line([(440, py(35)), (400, py(35)), (400, 950), (830, 950), (830, 900), (860, 900)], "#8e44ad", 2.5))
    s.append(line([(1010, 840), (1045, 840)], "#222", 2.5))
    s.append(line([(1010, 870), (1045, 870)], "#222", 2.5))
    s.append(text(1002, 845, "+", 14, "end", weight="bold"))
    s.append(text(1002, 875, "−", 14, "end", weight="bold"))
    s.append("<path d='M1045,832 h14 l22,-18 v82 l-22,-18 h-14 z' fill='#ddd' stroke='#222' stroke-width='2'/>")
    s.append(text(1085, 925, "4–8 Ω, 3 W", 12, "end", "#555"))

    # Legende
    ly = 975
    s.append(line([(40, ly), (900, ly)], "#ddd", 1))
    items = [("#27ae60", "GPIO (Eingang, interner Pull-up)"), ("#555", "GND"),
             ("#c0392b", "5 V"), ("#e67e22", "Flachband"), ("#8e44ad", "I²S (Ton)")]
    x = 40
    for c, t in items:
        s.append(f"<rect x='{x}' y='{ly + 14}' width='22' height='10' fill='{c}'/>")
        s.append(text(x + 30, ly + 24, t, 12))
        x += 250 if t.startswith("GPIO") else 170
    s.append(text(40, ly + 46, "Taster ohne Widerstände: die Software schaltet die internen Pull-ups ein. "
                  "Taster drücken = Pin wird auf GND gezogen.", 12, "start", "#555"))
    s.append("</svg>")
    (OUT / "schaltplan.svg").write_text("\n".join(s), encoding="utf-8")


wiring()
print("ok")
