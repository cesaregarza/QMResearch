"""Vector illustrations for the notes. All geometry is in PDF points."""
import cmath
import csv
from math import cos, degrees, log10, pi, sin, sqrt
from pathlib import Path

import numpy as np
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from check import A, B, cart_modes, stiffness

INK = "#142F41"
SLATE = "#466274"
GRID = "#CFDDDE"
FAINT = "#EFF5F5"
TEAL = "#006F67"
ORANGE = "#A4461B"
BLUE = "#345E89"
WHITE = "#FFFFFF"

# Embed the fonts shipped with ReportLab so each reader sees the same labels.
fonts = Path(reportlab.__file__).parent / "fonts"
pdfmetrics.registerFont(TTFont("Vera", str(fonts / "Vera.ttf")))
pdfmetrics.registerFont(TTFont("VeraBold", str(fonts / "VeraBd.ttf")))


def sheet(name, height, title):
    p = canvas.Canvas(f"{name}.pdf", pagesize=(490, height), invariant=1, initialFontName="Vera")
    p.setTitle(title)
    p.setAuthor("QMResearch")
    p.setLineCap(1)
    p.setLineJoin(1)
    p.setFillColor(HexColor(WHITE))
    p.rect(0, 0, 490, height, fill=1, stroke=0)
    return p


def text(p, x, y, label, size=10, color=INK, bold=False, align="left"):
    p.setFont("VeraBold" if bold else "Vera", size * .94)
    p.setFillColor(HexColor(color))
    draw = {"left": p.drawString, "mid": p.drawCentredString, "right": p.drawRightString}
    draw[align](x, y, str(label))


def line(p, points, color=INK, width=1, dash=()):
    p.setStrokeColor(HexColor(color))
    p.setLineWidth(width)
    p.setDash(list(dash))
    path = p.beginPath()
    path.moveTo(*points[0])
    for xy in points[1:]:
        path.lineTo(*xy)
    p.drawPath(path)
    p.setDash([])


def rect(p, x, y, width, height, fill=FAINT, radius=0):
    p.setFillColor(HexColor(fill))
    p.roundRect(x, y, width, height, radius, fill=1, stroke=0)


def dot(p, x, y, color=INK, r=2.65):
    p.setFillColor(HexColor(color))
    p.circle(x, y, r, fill=1, stroke=0)


def spring(p, x0, x1, y, color, width):
    turns = [(x0 + (x1-x0)*(i+.5)/8, y + (-1)**i*3.4) for i in range(1, 7)]
    line(p, [(x0, y), (x0+(x1-x0)/8, y), *turns,
             (x1-(x1-x0)/8, y), (x1, y)], color, width)


def modes():
    p = sheet("modes", 244, "Ten free carts. Signed extension of the four joining springs.")
    data = list(cart_modes())
    for i, y, color in ((1, 181, TEAL), (3, 68, ORANGE)):
        _, _, hz, vec, ratios = data[i]
        text(p, 8, y+42, f"MODE {i}    /    {hz:.3f} Hz", 10.2, color, True)
        caption = "All four extend together" if i == 1 else "The two central springs compress"
        text(p, 482, y+42, caption, 10.2, INK, False, "right")
        base = np.linspace(37, 453, 10)
        center = base + 13*vec
        line(p, [(6, y-13), (484, y-13)], SLATE, .95)
        for j, (x, x0) in enumerate(zip(center, base)):
            line(p, [(x0, y-16), (x0, y-20)], SLATE, .9)
            for wheel in (x-6.2, x+6.2):
                dot(p, wheel, y-10, INK, 3.1)
                dot(p, wheel, y-10, WHITE, 1.25)
            rect(p, x-10, y-7.5, 20, 15, INK, 2.4)
            text(p, x, y-3.3, j+1, 9, WHITE, True, "mid")
            if j == 9:
                break
            b = center[j+1]
            spring(p, x+10, b-10, y, color if j%2 else "#8399A0", 1.7 if j%2 else .85)
            if j % 2:
                xx = (x+b)/2
                line(p, [(xx, y-6), (xx, y-29)], color, .8, (1.5, 2.2))
                dot(p, xx, y-28, color, 1.8)
                ratio = ratios[j//2]
                val = "1" if abs(ratio-1)<1e-7 else f"{ratio:.3f}".replace("-", "−")
                text(p, xx, y-44, val, 12.5, color, True, "mid")
    line(p, [(8, 123), (482, 123)], GRID, .65)
    p.save()


def projection():
    p = sheet("projection", 191, "Four projections on a semicircle with radius two")
    x0, y0, r = 150, 42, 123
    text(p, 338, 157, "ANGLE", 9, SLATE, True)
    text(p, 472, 157, "2 cos q", 9, SLATE, True, "right")
    line(p, [(x0-r, y0), (x0+r, y0)], INK, 1.15)
    line(p, [(x0, y0), (x0, y0+r)], GRID, .8, (3, 2))
    turns = np.linspace(0, pi, 201)
    line(p, [(x0+r*cos(t), y0+r*sin(t)) for t in turns], INK, 1.6)
    for j, col in enumerate((TEAL, SLATE, ORANGE, SLATE), start=1):
        q = j*pi/5
        x, y = x0+r*cos(q), y0+r*sin(q)
        line(p, [(x0, y0), (x, y)], col, 1)
        line(p, [(x, y), (x, y0)], col, .9, (2, 2))
        dot(p, x, y, col, 3.25)
        dot(p, x, y0, col, 2.45)
        text(p, x0+(r+16)*cos(q), y0+(r+15)*sin(q)-3,
             f"{degrees(q):.0f}°", 9.7, col, True, "mid")
        text(p, x, y0-16, f"{2*cos(q):.3f}".replace("-", "−"), 9, col, True, "mid")
        yrow = 155-29*j
        line(p, [(338, yrow+18), (472, yrow+18)], GRID, .6)
        text(p, 338, yrow, f"{degrees(q):.0f}°", 10.5, col, True)
        text(p, 472, yrow, f"{2*cos(q):.6f}".replace("-", "−"), 11, col, True, "right")
    dot(p, x0, y0, INK, 2)
    text(p, x0, 26, "0", 9, SLATE, False, "mid")
    text(p, 150, 5, "Horizontal coordinate", 9, SLATE, False, "mid")
    p.save()


def frequencies():
    p = sheet("frequencies", 102, "Frequency ladder for the ten-cart model")
    text(p, 6, 89, "NORMAL MODE", 8.5, SLATE, True)
    text(p, 483, 89, "Frequency (Hz)", 9, SLATE, False, "right")
    x = lambda hz: 12+462*hz/1.12
    for tick in np.arange(0, 1.11, .2):
        xx = x(tick)
        line(p, [(xx, 24), (xx, 66)], GRID, .7)
        text(p, xx, 9, f"{tick:.1f}", 9, SLATE, False, "mid")
    line(p, [(12, 24), (479, 24)], SLATE, .8)
    for i, _, hz, _, _ in cart_modes():
        col = {1: TEAL, 3: ORANGE}.get(i, SLATE)
        xx = x(hz)
        y = 71 if i in (7, 9) else 51
        line(p, [(xx, 25), (xx, y-8)], col, 1.65)
        dot(p, xx, y-6, col, 2.4)
        text(p, xx, y+2, i, 10.8, col, True, "mid")
    p.save()


def branches():
    p = sheet("branches", 245, "Four sites with k = 1 and h = 2. Crossing and onset.")
    cross, onset = 1/sqrt(2), sqrt(3)-1
    x = lambda g: 42 + (g-.67) * 434/.08
    y = lambda w: 43 + (w-.665) * 166/.20
    rect(p, x(onset), 43, 476-x(onset), 166, "#FAF0E9")
    text(p, 5, 228, "REAL PART OF FREQUENCY", 9, SLATE, True)
    for w in (.68, .72, .76, .8, .84):
        line(p, [(42, y(w)), (476, y(w))], GRID, .65)
        text(p, 32, y(w)-3, f"{w:.2f}", 9.5, SLATE, False, "right")
    for tick in range(67, 76):
        xx = x(tick/100)
        line(p, [(xx, 39), (xx, 43)], SLATE, .8)
        text(p, xx, 25, f"{tick/100:.2f}", 9.5, SLATE, False, "mid")
    line(p, [(42, 209), (42, 43), (476, 43)], SLATE, .7)
    text(p, 260, 6, "Gain and loss magnitude", 10, INK, False, "mid")

    def freq(g, sign, a=2, b=3):
        d = 2*a-g*g
        return cmath.sqrt((d + sign*cmath.sqrt(d*d - 4*b))/(2*b)).real

    real = onset - (onset-.67)*np.linspace(1, 0, 360)**2
    for side in (-1, 1):
        line(p, [(x(t), y(freq(t, side))) for t in real], TEAL, 2)
    line(p, [(x(t), y(freq(t, 1, 4, 11))) for t in np.linspace(.67, .75, 80)], BLUE, 1.9)
    line(p, [(x(t), y(freq(t, 1))) for t in np.linspace(onset, .75, 90)], ORANGE, 2, (4, 3))
    text(p, 63, 202, "Isolated pair", 9.6, TEAL, True)
    text(p, 469, 55, "Link mode", 9.6, BLUE, True, "right")
    text(p, (476+x(onset))/2, 197, "Complex pair", 9.0, ORANGE, True, "mid")
    for xx, yy, end_x, end_y, caption in (
        (x(cross), y(cross), 163, 114, "Real crossing"),
        (x(onset), y(3**(-.25)), 355, 181, "Onset")
    ):
        line(p, [(xx, yy), (end_x, end_y)], INK, .8)
        text(p, end_x-5, end_y-3, caption, 10, INK, True, "right")
        dot(p, xx, yy, WHITE, 4.6)
        dot(p, xx, yy, INK, 3.3)
    p.save()


def phasors():
    p = sheet("phasors", 158, "Equal complex voltages at the central capacitor")
    rect(p, 0, 0, 490, 158, FAINT)
    rect(p, 153, 10, 184, 137, "#DAEDE7", 4)
    text(p, 245, 128, "IDENTICAL VOLTAGES", 9, TEAL, True, "mid")
    for i, label in enumerate(("1", "i", "i", "−1")):
        xx = 65+120*i
        col = TEAL if i in (1, 2) else BLUE
        text(p, xx, 104, "SITE "+str(i+1), 8.6, SLATE, True, "mid")
        p.setLineWidth(.75)
        p.setStrokeColor(HexColor("#91A9AE"))
        p.circle(xx, 72, 22, stroke=1, fill=0)
        line(p, [(xx-24, 72), (xx+24, 72)], "#91A9AE", .6)
        line(p, [(xx, 48), (xx, 96)], "#91A9AE", .6)
        angle = (0, pi/2, pi/2, pi)[i]
        tip = (xx+22*cos(angle), 72+22*sin(angle))
        line(p, [(xx, 72), tip], col, 2.5)
        for side in (-.46, .46):
            line(p, [(tip[0]-6*cos(angle+side), tip[1]-6*sin(angle+side)), tip], col, 2)
        dot(p, xx, 72, col, 2.2)
        text(p, xx, 29, label, 13, col, True, "mid")
        if i != 3:
            mid = xx+60
            tone = TEAL if i == 1 else SLATE
            line(p, [(mid-28, 72), (mid-3, 72)], tone, 1)
            line(p, [(mid+3, 72), (mid+28, 72)], tone, 1)
            for x in (mid-3, mid+3):
                line(p, [(x, 64), (x, 80)], tone, 1.6)
            text(p, mid, 52, "h" if i == 1 else "k", 10.5, tone, True, "mid")
    p.save()


def boundary():
    p = sheet("boundary", 135, "Normalized weight on each cart after moving the end spring")
    for j, side in enumerate(("Left", "Right")):
        x0 = 18 + 245*j
        ends = (B, 0) if j == 0 else (0, B)
        vals, vec = np.linalg.eigh(stiffness(10, A, B, ends))
        weight = vec[:, np.argmin(abs(vals-A-B))]**2
        text(p, x0, 119, f"{side} wall attached", 10.8, INK, True)
        for i, v in enumerate(weight):
            x = x0+i*22.1
            col = TEAL if v > .5 else BLUE
            rect(p, x, 27, 14, 86*v, col)
            text(p, x+7, 11, i+1, 9.4, SLATE, False, "mid")
        line(p, [(x0-4, 27), (x0+218, 27)], SLATE, .8)
        text(p, x0+(22 if j == 0 else 192), 94, f"{100*max(weight):.2f}%",
             10, TEAL, True, "left" if j == 0 else "right")
    line(p, [(244, 7), (244, 127)], GRID, .65)
    p.save()


def join():
    p = sheet("join", 108, "Two independently tuned copies joined by a weak link")
    rect(p, 0, 0, 490, 108)
    for x0, col, label, caption in (
        (22, TEAL, "COPY A", "Original order of pairs"),
        (281, BLUE, "COPY B", "Reversed order of pairs")
    ):
        text(p, x0+93, 82, label, 9, col, True, "mid")
        for j in range(4):
            x = x0+j*54
            line(p, [(x, 52), (x+24, 52)], col, 2.5)
            if j != 3:
                line(p, [(x+24, 52), (x+37, 52)], SLATE, 1.1)
                line(p, [(x+41, 52), (x+54, 52)], SLATE, 1.1)
                for dx in (37, 41):
                    line(p, [(x+dx, 46), (x+dx, 58)], SLATE, 1.6)
            for dx in (0, 24):
                dot(p, x+dx, 52, col, 4.7)
        text(p, x0+93, 18, caption, 9.1, SLATE, False, "mid")
    for start, end in ((213, 241), (276, 249)):
        line(p, [(start, 52), (end, 52)], ORANGE, 1.8)
        line(p, [(end, 41), (end, 63)], ORANGE, 2.1)
    text(p, 245, 74, "Weak link", 10, ORANGE, True, "mid")
    p.save()


def spans():
    p = sheet("spans", 145, "Joining capacitances for three designs, on a log scale")
    group = {}
    path = Path(__file__).resolve().parents[1] / "review" / "links.csv"
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            group.setdefault(row["case"], []).append(float(row["h_center_approx"]))
    x = lambda value: 118 + 57*log10(value)
    for i in range(7):
        tick = x(10**i)
        line(p, [(tick, 25), (tick, 130)], GRID, .65)
        text(p, tick, 10, f"{10**i:,}", 8.6, SLATE, False, "mid")
    for i, (key, title, col) in enumerate((
        ("draft-page-17", "Draft, order 12", SLATE),
        ("revised-12", "Revised, order 12", TEAL),
        ("extension-13", "Order 13", ORANGE)
    )):
        values = group[key]
        if len(values) != 20:
            raise ValueError(f"Wrong number of links in {key}")
        y = 112-34*i
        text(p, 2, y-3.5, title, 9.9, col, True)
        line(p, [(x(min(values)), y), (x(max(values)), y)], col, 1.)
        for j, val in enumerate(values):
            dot(p, x(val), y+((j*7)%11-5)*1.34, col, 2.35)
    p.save()


def draw_all():
    for draw in (modes, projection, frequencies, branches, phasors, boundary, join, spans):
        draw()
