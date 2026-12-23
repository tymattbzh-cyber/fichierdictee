#!/usr/bin/env python3

import math
import os

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BASE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE, "assets", "fonts")
OUT = os.path.join(BASE, "Football_Dice_Kit_IMPRESSION.pdf")

pdfmetrics.registerFont(TTFont("Montserrat", os.path.join(FONT_DIR, "Montserrat-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Montserrat-SemiBold", os.path.join(FONT_DIR, "Montserrat-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("Montserrat-Bold", os.path.join(FONT_DIR, "Montserrat-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Montserrat-ExtraBold", os.path.join(FONT_DIR, "Montserrat-ExtraBold.ttf")))

REG = "Montserrat"
SEMIBOLD = "Montserrat-SemiBold"
BOLD = "Montserrat-Bold"
EXTRA = "Montserrat-ExtraBold"

W, H = A4
M = 30.0
CONTENT_W = W - 2 * M
TOTAL_PAGES = 6

PITCH_DARK = HexColor("#0B3D2E")
PITCH = HexColor("#146C43")
GREEN = HexColor("#1B7A43")
GREEN_DARK = HexColor("#14532D")
GREEN_LIGHT = HexColor("#E7F4EC")
PALE_GREEN = HexColor("#CFE8D8")
GOLD = HexColor("#F2B705")
GOLD_DARK = HexColor("#8A5A00")
GOLD_LIGHT = HexColor("#FFF6DB")
RED = HexColor("#C0392B")
RED_LIGHT = HexColor("#FBEAE8")
ORANGE = HexColor("#D96A1B")
ORANGE_LIGHT = HexColor("#FDF0E4")
BLUE = HexColor("#2E86C1")
BLUE_DARK = HexColor("#16324F")
BLUE_LIGHT = HexColor("#E9F2FA")
GREY = HexColor("#5D6D7E")
GREY_LIGHT = HexColor("#F4F6F4")
INK = HexColor("#17251D")
MUTED = HexColor("#5F6F66")
LINE = HexColor("#D6E0D8")
SOFT = HexColor("#F5F8F6")
SHADOW = HexColor("#E3EAE5")


def ty(y):
    return H - y


def sw(s, font, size):
    return pdfmetrics.stringWidth(s, font, size)


def fit_size(s, font, size, max_w, min_size=6.0):
    while size > min_size and sw(s, font, size) > max_w:
        size -= 0.2
    return size


def text(c, x, y, s, size=9, font=REG, color=INK, max_w=None):
    if max_w is not None:
        size = fit_size(s, font, size, max_w)
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, ty(y), s)


def text_c(c, x, y, s, size=9, font=REG, color=INK, max_w=None):
    if max_w is not None:
        size = fit_size(s, font, size, max_w)
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(x, ty(y), s)


def text_r(c, x, y, s, size=9, font=REG, color=INK, max_w=None):
    if max_w is not None:
        size = fit_size(s, font, size, max_w)
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawRightString(x, ty(y), s)


def wrap_text(s, font, size, max_w):
    lines = []
    current = ""
    for word in s.split():
        trial = word if not current else current + " " + word
        if sw(trial, font, size) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def paragraph(c, x, y, s, max_w, size=9, font=REG, color=INK, leading=None, center_x=None):
    leading = leading or size * 1.35
    for line in wrap_text(s, font, size, max_w):
        if center_x is None:
            text(c, x, y, line, size, font, color, max_w=max_w)
        else:
            text_c(c, center_x, y, line, size, font, color, max_w=max_w)
        y += leading
    return y


def shade(color, factor):
    return Color(color.red * factor, color.green * factor, color.blue * factor)


def box(c, x, y, w, h, fill=None, stroke=LINE, lw=0.7, dashed=False, radius=0):
    c.saveState()
    if dashed:
        c.setDash(3, 3)
    if stroke is None:
        c.setLineWidth(0)
    else:
        c.setStrokeColor(stroke)
        c.setLineWidth(lw)
    if fill is not None:
        c.setFillColor(fill)
    if radius:
        c.roundRect(x, ty(y) - h, w, h, radius, stroke=1 if stroke else 0,
                    fill=1 if fill is not None else 0)
    else:
        c.rect(x, ty(y) - h, w, h, stroke=1 if stroke else 0,
               fill=1 if fill is not None else 0)
    c.restoreState()


def card_base(c, x, y, w, h, fill=white, stroke=LINE, radius=10, cut=False, shadow=True):
    if shadow:
        c.saveState()
        c.setFillColor(SHADOW)
        c.roundRect(x + 2, ty(y) - h - 2, w, h, radius, stroke=0, fill=1)
        c.restoreState()
    box(c, x, y, w, h, fill=fill, stroke=stroke, lw=0.8, radius=radius)
    if cut:
        c.saveState()
        c.setDash(3, 3)
        c.setStrokeColor(MUTED)
        c.setLineWidth(0.6)
        c.roundRect(x - 4, ty(y) - h - 4, w + 8, h + 8, radius + 2, stroke=1, fill=0)
        c.restoreState()


def pill(c, x, y, w, h, label, fill, color, size=8, font=BOLD, max_w=None):
    box(c, x, y, w, h, fill=fill, stroke=None, radius=h / 2)
    text_c(c, x + w / 2, y + h / 2 + size * 0.36, label, size, font, color,
           max_w=max_w if max_w is not None else w - 8)


def section(c, x, y, w, title, accent=GOLD):
    text(c, x, y, title.upper(), 9.5, BOLD, PITCH_DARK, max_w=w)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(x, ty(y) - 5, x + w, ty(y) - 5)
    c.setStrokeColor(accent)
    c.setLineWidth(2)
    c.line(x, ty(y) - 5, x + 38, ty(y) - 5)
    return y + 18


def table(c, x, y, widths, rows, row_h=20, header=True, aligns=None,
          font_size=8.5, header_fill=PITCH_DARK, pad=5):
    total_w = sum(widths)
    aligns = aligns or ["l"] * len(widths)
    for r, row in enumerate(rows):
        is_header = header and r == 0
        fill = header_fill if is_header else (SOFT if r % 2 == 0 else white)
        box(c, x, y, total_w, row_h, fill=fill, stroke=LINE, lw=0.5)
        cx = x
        for i, cell in enumerate(row):
            if i > 0:
                c.setStrokeColor(LINE)
                c.setLineWidth(0.5)
                c.line(cx, ty(y), cx, ty(y) - row_h)
            color = white if is_header else INK
            font = BOLD if is_header else REG
            baseline = y + row_h / 2 + font_size * 0.36
            max_w = widths[i] - 2 * pad
            if aligns[i] == "c":
                text_c(c, cx + widths[i] / 2, baseline, str(cell), font_size, font, color, max_w=max_w)
            elif aligns[i] == "r":
                text_r(c, cx + widths[i] - pad, baseline, str(cell), font_size, font, color, max_w=max_w)
            else:
                text(c, cx + pad, baseline, str(cell), font_size, font, color, max_w=max_w)
            cx += widths[i]
        y += row_h
    return y


def ball(c, cx, cy, r, color=white):
    c.saveState()
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(1.4)
    c.circle(cx, ty(cy), r, stroke=1, fill=0)
    c.setLineWidth(1)
    pts = []
    for i in range(5):
        a = math.radians(90 + i * 72)
        pts.append((cx + r * 0.42 * math.cos(a), ty(cy) - r * 0.42 * math.sin(a)))
    p = c.beginPath()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    for i in range(5):
        a = math.radians(90 + i * 72)
        x2 = cx + r * math.cos(a)
        y2 = ty(cy) - r * math.sin(a)
        c.line(pts[i][0], pts[i][1], x2, y2)
    c.restoreState()


def star(c, cx, cy, r, color=GOLD):
    c.saveState()
    c.setFillColor(color)
    p = c.beginPath()
    for i in range(10):
        a = math.radians(90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        x = cx + rr * math.cos(a)
        y = ty(cy) - rr * math.sin(a)
        if i == 0:
            p.moveTo(x, y)
        else:
            p.lineTo(x, y)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def scissors(c, x, y, s=8, color=MUTED):
    c.saveState()
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(1.2)
    c.circle(x, ty(y) - s * 0.55, s * 0.32, stroke=1, fill=0)
    c.circle(x + s * 0.9, ty(y) - s * 0.55, s * 0.32, stroke=1, fill=0)
    c.line(x + s * 0.25, ty(y) - s * 0.3, x + s * 1.25, ty(y) + s * 0.65)
    c.line(x + s * 1.15, ty(y) - s * 0.3, x + s * 0.15, ty(y) + s * 0.65)
    c.restoreState()


def icon_shield(c, cx, cy, s, color):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(2)
    p = c.beginPath()
    points = [(cx, cy - s), (cx + s * 0.8, cy - s * 0.55),
              (cx + s * 0.62, cy + s * 0.45), (cx, cy + s),
              (cx - s * 0.62, cy + s * 0.45), (cx - s * 0.8, cy - s * 0.55)]
    p.moveTo(points[0][0], ty(points[0][1]))
    for px, py in points[1:]:
        p.lineTo(px, ty(py))
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.line(cx - s * 0.35, ty(cy), cx - s * 0.05, ty(cy + s * 0.3))
    c.line(cx - s * 0.05, ty(cy + s * 0.3), cx + s * 0.42, ty(cy - s * 0.3))
    c.restoreState()


def icon_arrow(c, cx, cy, s, color):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(2.2)
    c.line(cx, ty(cy + s * 0.75), cx, ty(cy - s * 0.65))
    c.line(cx, ty(cy - s * 0.65), cx - s * 0.45, ty(cy - s * 0.15))
    c.line(cx, ty(cy - s * 0.65), cx + s * 0.45, ty(cy - s * 0.15))
    c.restoreState()


def icon_equal(c, cx, cy, s, color):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(2.4)
    c.line(cx - s * 0.65, ty(cy - s * 0.25), cx + s * 0.65, ty(cy - s * 0.25))
    c.line(cx - s * 0.65, ty(cy + s * 0.25), cx + s * 0.65, ty(cy + s * 0.25))
    c.restoreState()


def icon_bolt(c, cx, cy, s, color):
    c.saveState()
    c.setFillColor(color)
    p = c.beginPath()
    points = [(cx + s * 0.15, cy - s), (cx - s * 0.55, cy + s * 0.1),
              (cx - s * 0.05, cy + s * 0.1), (cx - s * 0.2, cy + s),
              (cx + s * 0.55, cy - s * 0.15), (cx + s * 0.05, cy - s * 0.15)]
    p.moveTo(points[0][0], ty(points[0][1]))
    for px, py in points[1:]:
        p.lineTo(px, ty(py))
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def tactic_icon(c, kind, cx, cy, s, color):
    if kind == "shield":
        icon_shield(c, cx, cy, s, color)
    elif kind == "equal":
        icon_equal(c, cx, cy, s, color)
    elif kind == "arrow":
        icon_arrow(c, cx, cy, s, color)
    else:
        icon_bolt(c, cx, cy, s, color)


def page_header(c, title, subtitle, page_no):
    box(c, 0, 0, W, 74, fill=PITCH_DARK, stroke=None)
    box(c, 0, 74, W, 4, fill=GOLD, stroke=None)
    c.saveState()
    c.setFillColor(HexColor("#1A5A42"))
    c.circle(W - M - 100, ty(37), 30, stroke=0, fill=1)
    c.restoreState()
    ball(c, W - M - 100, 37, 16)
    text(c, M, 32, title, 20, EXTRA, white, max_w=W - 2 * M - 150)
    text(c, M, 53, subtitle, 9, REG, PALE_GREEN, max_w=W - 2 * M - 150)
    pill(c, W - M - 62, 18, 62, 22, f"{page_no:02d} / {TOTAL_PAGES:02d}", GOLD, PITCH_DARK, 8, BOLD)


def page_footer(c):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(M, 30, W - M, 30)
    text(c, M, H - 16, "Football Dice — kit d'impression A4 — imprimer à 100 % (taille réelle)",
         7, REG, MUTED)
    text_r(c, W - M, H - 16, "Football Dice", 7, SEMIBOLD, MUTED)


def page_reference(c):
    page_header(c, "CARTE DE RÉFÉRENCE", "Solo  •  2 dés  •  6 séquences  •  90 minutes", 1)
    box(c, M, 96, CONTENT_W, 64, fill=PITCH_DARK, stroke=None, radius=10)
    text(c, M + 16, 116, "LA FORMULE DU TIR", 8, BOLD, GOLD)
    text(c, M + 16, 140, "Total = ATQ + action + bonus + dé 2 – malus", 14, EXTRA, white,
         max_w=CONTENT_W - 32)
    text(c, M + 16, 154, "malus = défense adverse", 7.5, REG, PALE_GREEN)

    col_w = (CONTENT_W - 16) / 2
    x1, x2 = M, M + col_w + 16
    y = section(c, x1, 178, col_w, "Déroulement d'une séquence")
    steps = [
        "Tactique : choisis une carte pour la séquence.",
        "Lance les deux dés ensemble.",
        "Action : dé 1 = qualité de l'action.",
        "Finition : dé 2 = valeur du tir.",
        "Adversaire : 1 dé pour sa tactique (page 6).",
    ]
    for i, label in enumerate(steps, 1):
        c.setFillColor(GREEN)
        c.circle(x1 + 10, ty(y + 8), 9, stroke=0, fill=1)
        text_c(c, x1 + 10, y + 11, str(i), 8.5, BOLD, white)
        if i < 5:
            c.setStrokeColor(GREEN_LIGHT)
            c.setLineWidth(2)
            c.line(x1 + 10, ty(y + 18), x1 + 10, ty(y + 28))
        paragraph(c, x1 + 26, y + 7, label, col_w - 26, 8.5, REG, INK, leading=10.5)
        y += 28

    y = section(c, x1, y + 10, col_w, "Résultat du tir")
    results = [
        ("4 ou moins", "RATÉ", RED, RED_LIGHT),
        ("5 – 6", "REPOUSSÉ", ORANGE, ORANGE_LIGHT),
        ("7 – 8", "ARRÊTÉ", BLUE, BLUE_LIGHT),
        ("9 – 10", "BUT !", GREEN, GREEN_LIGHT),
        ("11 ou plus", "SPECTACULAIRE !", GOLD, GOLD_LIGHT),
    ]
    for rng, label, color, light in results:
        box(c, x1, y, col_w, 26, fill=light, stroke=color, lw=0.7, radius=6)
        pill(c, x1 + 6, y + 5, 74, 16, rng, color, white, 7.2, BOLD)
        text(c, x1 + 88, y + 17, label, 9.5, BOLD, GOLD_DARK if color == GOLD else color,
             max_w=col_w - 104)
        if label.startswith("SPECTACULAIRE"):
            star(c, x1 + col_w - 14, y + 13, 6)
        y += 31

    y = section(c, x1, y + 12, col_w, "Exemple")
    box(c, x1, y, col_w, 54, fill=SOFT, stroke=LINE, radius=8)
    box(c, x1, y, 5, 54, fill=GOLD, stroke=None)
    text(c, x1 + 16, y + 20, "ATQ 4 + action 1 + tactique 0 + dé 2 (4)", 8.5, REG, INK,
         max_w=col_w - 28)
    text(c, x1 + 16, y + 38, "– défense 1 = total 8 : TIR ARRÊTÉ", 8.5, BOLD, BLUE,
         max_w=col_w - 28)

    y2 = section(c, x2, 178, col_w, "Dé 1 — qualité de l'action")
    rows = [
        ["DÉ", "ACTION", "BONUS"],
        ["1", "Perte de balle", "Fin, pas de tir"],
        ["2", "Faute", "+1"],
        ["3", "Récupération", "0"],
        ["4", "Construction", "0"],
        ["5", "Occasion", "+1"],
        ["6", "Grosse occasion", "+2"],
    ]
    y2 = table(c, x2, y2, [32, 122, col_w - 154], rows, row_h=22,
               aligns=["c", "l", "l"], font_size=8.5) + 14

    y2 = section(c, x2, y2, col_w, "Malus défense adverse")
    rows = [
        ["DÉF", "1-2", "3", "4", "5"],
        ["MALUS", "0", "–1", "–2", "–3"],
    ]
    y2 = table(c, x2, y2, [col_w / 5] * 5, rows, row_h=22,
               aligns=["c"] * 5, font_size=8.5) + 14

    y2 = section(c, x2, y2, col_w, "Les doubles")
    doubles = [
        ("1-1", "ROUGE : ATQ –1 au prochain lancer", RED),
        ("2-2", "BLESSURE : ATQ –1 jusqu'à la fin", RED),
        ("3-3", "PENALTY : 1 dé ; 1-3 raté, 4-6 but", INK),
        ("4-4", "VAR : si but, 1 dé ; 1-3 annulé, sinon penalty", INK),
        ("5-5", "STADE EN FEU : +2 au prochain tir", GOLD_DARK),
        ("6-6", "COUP DE FOLIE : but immédiat", GREEN),
    ]
    for d, label, color in doubles:
        pill(c, x2, y2 + 1, 36, 20, d, PITCH_DARK, white, 8, BOLD)
        text(c, x2 + 44, y2 + 15, label, 8.2, REG, color, max_w=col_w - 44)
        y2 += 22

    by = 626
    left_w = 330
    right_x = M + left_w + 16
    right_w = CONTENT_W - left_w - 16
    section(c, M, by, left_w, "Les 6 séquences")
    seq_w = (left_w - 16) / 3
    for i, seq in enumerate(["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"]):
        sx = M + (i % 3) * (seq_w + 8)
        sy = by + 18 + (i // 3) * 42
        fill = GOLD_LIGHT if i == 5 else GREEN_LIGHT
        stroke = GOLD if i == 5 else GREEN
        box(c, sx, sy, seq_w, 34, fill=fill, stroke=stroke, lw=0.7, radius=6)
        text_c(c, sx + seq_w / 2, sy + 12, f"SÉQ. {i + 1}", 6.5, SEMIBOLD, MUTED)
        text_c(c, sx + seq_w / 2, sy + 26, seq, 10, BOLD, PITCH_DARK)

    section(c, right_x, by, right_w, "Dernière séquence")
    paragraph(c, right_x, by + 20,
              "76-90' : mené +1 ATQ ; en tête –1 ATQ ; égalité prudent 0 ou risque +2 ATQ / –1 DÉF.",
              right_w, 7.8, REG, INK, leading=10.5)
    text(c, right_x, by + 72, "Adversaire : voir page 6.", 7.5, SEMIBOLD, MUTED, max_w=right_w)
    page_footer(c)


def tactic_card(c, x, y, w, h, name, main, details, color, light, icon):
    card_base(c, x, y, w, h, cut=True)
    c.saveState()
    c.setFillColor(color)
    c.roundRect(x, ty(y) - 70, w, 70, 10, stroke=0, fill=1)
    c.rect(x, ty(y) - 70, w, 10, stroke=0, fill=1)
    c.restoreState()
    c.setFillColor(white)
    c.circle(x + 34, ty(y + 35), 20, stroke=0, fill=1)
    tactic_icon(c, icon, x + 34, y + 35, 11, color)
    text(c, x + 64, y + 24, "TACTIQUE", 7, SEMIBOLD, PALE_GREEN if color != GOLD else GOLD_LIGHT)
    text(c, x + 64, y + 47, name, 14, EXTRA, white, max_w=w - 80)
    text(c, x + 18, y + 94, "EFFET", 7.5, BOLD, color)
    paragraph(c, x + 18, y + 118, main, w - 36, 12, BOLD, color, leading=15)
    paragraph(c, x + 18, y + 154, details, w - 36, 9, REG, INK, leading=12)
    pill(c, x + 18, y + h - 38, w - 36, 24, "À JOUER : 1 PAR SÉQUENCE", light,
         PITCH_DARK, 7.5, BOLD)


def page_tactics(c):
    page_header(c, "CARTES TACTIQUES", "4 cartes à choisir — une par séquence de jeu", 2)
    section(c, M, 96, CONTENT_W, "Cartes à découper")
    scissors(c, W - M - 20, 92)
    text_r(c, W - M - 28, 96, "Découper sur les pointillés", 8, REG, MUTED)
    cw = (CONTENT_W - 16) / 2
    ch = 260
    cards = [
        ("BLOC BAS", "ATQ –1", "Rival –1 au prochain tour.", BLUE, BLUE_LIGHT, "shield"),
        ("ÉQUILIBRÉ", "Aucun bonus ni malus", "Aucune modification au lancer.", GREY, GREY_LIGHT, "equal"),
        ("TOUS DEVANT", "ATQ +1", "DÉF –1 pendant la séquence.", ORANGE, ORANGE_LIGHT, "arrow"),
        ("CONTRE-ATTAQUE", "+2 si dé 1 = 3 ; +1 si dé 1 = 4",
         "DÉF –1 au tour suivant si activée.", GREEN, GREEN_LIGHT, "bolt"),
    ]
    for i, (name, main, details, color, light, icon) in enumerate(cards):
        cx = M + (i % 2) * (cw + 16)
        cy = 126 + (i // 2) * (ch + 16)
        tactic_card(c, cx, cy, cw, ch, name, main, details, color, light, icon)
    box(c, M, 690, CONTENT_W, 44, fill=GREEN_LIGHT, stroke=GREEN, radius=8)
    text(c, M + 14, 710, "Pose la carte devant toi pendant toute la séquence.", 9, SEMIBOLD, PITCH_DARK)
    text(c, M + 14, 724, "Son effet s'applique au calcul du tir et au tour suivant si indiqué.", 8.5, REG, PITCH_DARK)
    page_footer(c)


def club_card(c, x, y, w, h, club, initials, atq, dif, color, dark_text=False):
    card_base(c, x, y, w, h, cut=True, radius=9)
    badge_color = color
    c.setFillColor(badge_color)
    c.circle(x + 38, ty(y + 66), 27, stroke=0, fill=1)
    c.setStrokeColor(white)
    c.setLineWidth(1.2)
    c.circle(x + 38, ty(y + 66), 22, stroke=1, fill=0)
    text_c(c, x + 38, y + 70, initials, 11, EXTRA, PITCH_DARK if dark_text else white, max_w=42)
    text(c, x + 74, y + 32, club, 11, BOLD, PITCH_DARK, max_w=w - 88)
    text(c, x + 74, y + 47, "PROFIL CLUB", 6.5, SEMIBOLD, MUTED)
    stat_w = (w - 88 - 8) / 2
    box(c, x + 74, y + 60, stat_w, 54, fill=GREEN_LIGHT, stroke=None, radius=7)
    text_c(c, x + 74 + stat_w / 2, y + 76, "ATQ", 7, BOLD, GREEN_DARK)
    text_c(c, x + 74 + stat_w / 2, y + 100, atq, 18, EXTRA, GREEN_DARK)
    box(c, x + 74 + stat_w + 8, y + 60, stat_w, 54, fill=BLUE_LIGHT, stroke=None, radius=7)
    text_c(c, x + 74 + stat_w + 8 + stat_w / 2, y + 76, "DÉF", 7, BOLD, BLUE_DARK)
    text_c(c, x + 74 + stat_w + 8 + stat_w / 2, y + 100, dif, 18, EXTRA, BLUE_DARK)


def page_clubs(c):
    page_header(c, "CARTES CLUBS", "8 profils ATQ / DÉF — à découper et à choisir", 3)
    section(c, M, 96, CONTENT_W, "Cartes à découper")
    scissors(c, W - M - 20, 92)
    text_r(c, W - M - 28, 96, "Découper sur les pointillés", 8, REG, MUTED)
    cw = (CONTENT_W - 16) / 2
    ch = 132
    clubs = [
        ("Bayern Munich", "BAY", "4", "3", HexColor("#C8102E"), False),
        ("Arsenal", "ARS", "3", "4", HexColor("#D73027"), False),
        ("Real Madrid", "RMA", "4", "3", GOLD, True),
        ("PSG", "PSG", "3", "4", HexColor("#14213D"), False),
        ("Inter Milan", "INT", "3-2", "5", HexColor("#0068A8"), False),
        ("FC Barcelone", "FCB", "5", "2", HexColor("#A50044"), False),
        ("Manchester City", "MCI", "4", "3", HexColor("#6CABDD"), True),
        ("Liverpool", "LIV", "3", "4", HexColor("#C8102E"), False),
    ]
    for i, (club, initials, atq, dif, color, dark_text) in enumerate(clubs):
        cx = M + (i % 2) * (cw + 16)
        cy = 126 + (i // 2) * (ch + 12)
        club_card(c, cx, cy, cw, ch, club, initials, atq, dif, color, dark_text)
    box(c, M, 714, CONTENT_W, 40, fill=SOFT, stroke=LINE, radius=8)
    text(c, M + 14, 738, "Choisis ton club avant le match et pose sa carte à côté de la feuille de score.",
         8.5, REG, MUTED, max_w=CONTENT_W - 28)
    page_footer(c)


def chip(c, cx, cy, d, fill, top, big, bottom="", text_color=white, big_size=30):
    r = d / 2
    c.saveState()
    c.setFillColor(SHADOW)
    c.circle(cx + 1.5, ty(cy) - 2, r, stroke=0, fill=1)
    c.setFillColor(shade(fill, 0.78))
    c.circle(cx, ty(cy), r, stroke=0, fill=1)
    c.setStrokeColor(white)
    c.setLineWidth(3)
    for i in range(8):
        a = math.radians(i * 45)
        c.line(cx + (r - 8) * math.cos(a), ty(cy) + (r - 8) * math.sin(a),
               cx + (r - 2) * math.cos(a), ty(cy) + (r - 2) * math.sin(a))
    c.setFillColor(fill)
    c.circle(cx, ty(cy), r - 12, stroke=0, fill=1)
    c.setStrokeColor(white)
    c.setLineWidth(0.8)
    c.circle(cx, ty(cy), r - 12, stroke=1, fill=0)
    c.setDash(3, 3)
    c.setStrokeColor(MUTED)
    c.setLineWidth(0.6)
    c.circle(cx, ty(cy), r + 4, stroke=1, fill=0)
    c.restoreState()
    text_c(c, cx, cy - r + 25, top, 7, BOLD, text_color, max_w=62)
    text_c(c, cx, cy + 6, big, big_size, EXTRA, text_color, max_w=82)
    if bottom:
        text_c(c, cx, cy + r - 22, bottom, 6.8, SEMIBOLD, text_color, max_w=56)


def page_tokens(c):
    page_header(c, "JETONS DE JEU", "Moral / forme et modificateurs — style poker", 4)
    section(c, M, 96, CONTENT_W, "Jetons à découper")
    scissors(c, W - M - 20, 92)
    text_r(c, W - M - 28, 96, "Découper les ronds", 8, REG, MUTED)
    d, gap = 120, 18
    xs = [M + d / 2 + i * (d + gap) for i in range(4)]
    row_tops = [126, 264, 402]
    centers = [t + d / 2 for t in row_tops]

    moral_colors = [GREY, GREEN, GREEN, GREEN_DARK]
    for i, n in enumerate(["0", "1", "2", "3"]):
        chip(c, xs[i], centers[0], d, moral_colors[i], "MORAL / FORME", n, big_size=34)
    chip(c, xs[0], centers[1], d, GREEN_DARK, "MORAL / FORME", "4", big_size=34)
    chip(c, xs[1], centers[1], d, GOLD, "MORAL / FORME", "5", text_color=PITCH_DARK, big_size=34)
    chip(c, xs[2], centers[1], d, BLUE, "PROCHAIN TIR", "+1", "moral 4-5", big_size=30)
    chip(c, xs[3], centers[1], d, GOLD, "STADE EN FEU", "+2", "au prochain tir",
         text_color=PITCH_DARK, big_size=30)
    chip(c, xs[0], centers[2], d, RED, "MODIFICATEUR", "ATQ –1", "attaque", big_size=17)
    chip(c, xs[1], centers[2], d, RED, "MODIFICATEUR", "DÉF –1", "défense", big_size=17)
    chip(c, xs[2], centers[2], d, ORANGE, "BLESSURE", "ATQ –1", "jusqu'en fin", big_size=17)
    chip(c, xs[3], centers[2], d, RED, "CARTE ROUGE", "ATQ –1", "prochain lancer", big_size=17)

    box(c, M, 552, CONTENT_W, 76, fill=GREEN_LIGHT, stroke=GREEN, radius=9)
    text(c, M + 14, 572, "MORAL & FORME", 8, BOLD, PITCH_DARK)
    paragraph(c, M + 14, 590,
              "Victoire +1, défaite –1 (moral de 0 à 5). Moral 0-1 : –1 au 1er tir ; moral 4-5 : +1 au 1er tir.",
              CONTENT_W - 28, 8.2, REG, PITCH_DARK, leading=11)
    paragraph(c, M + 14, 612, "2 buts ou plus marqués : forme +1 et +1 au 1er tir suivant.",
              CONTENT_W - 28, 8.2, REG, PITCH_DARK, leading=11)
    box(c, M, 644, CONTENT_W, 44, fill=SOFT, stroke=LINE, radius=9)
    text(c, M + 14, 670, "Garde les modificateurs actifs sur la table et retire-les une fois leur effet joué.",
         8.5, REG, MUTED, max_w=CONTENT_W - 28)
    page_footer(c)


def team_card(c, x, y, w, h, label, color):
    card_base(c, x, y, w, h, fill=SOFT, radius=8, shadow=False)
    box(c, x, y, 5, h, fill=color, stroke=None)
    text(c, x + 14, y + 18, label, 7.5, BOLD, color, max_w=w - 28)
    text(c, x + 14, y + 38, "Club : ____________________", 9, REG, INK, max_w=w - 28)
    text(c, x + 14, y + 53, "ATQ ____   DÉF ____", 8.5, SEMIBOLD, MUTED)


def score_table(c, x, y, title, color, light):
    y = section(c, x, y, CONTENT_W, title, accent=color)
    fixed = [58, 82, 38, 38, 120, 44, 100]
    widths = fixed + [CONTENT_W - sum(fixed)]
    headers = ["SÉQ.", "TACTIQUE", "DÉ 1", "DÉ 2", "DÉTAIL DU CALCUL", "TOTAL", "RÉSULTAT", "SCORE"]
    header_h = 26
    row_h = 28
    cx = x
    for i, label in enumerate(headers):
        box(c, cx, y, widths[i], header_h, fill=color, stroke=white, lw=0.4)
        text_c(c, cx + widths[i] / 2, y + header_h / 2 + 2.8, label, 7.2, BOLD, white,
               max_w=widths[i] - 6)
        cx += widths[i]
    y += header_h
    sequences = ["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"]
    for r, seq in enumerate(sequences):
        cx = x
        for i, width in enumerate(widths):
            if i == 7:
                fill = GOLD_LIGHT
            elif i == 0:
                fill = light
            else:
                fill = SOFT if r % 2 == 0 else white
            box(c, cx, y, width, row_h, fill=fill, stroke=LINE, lw=0.4)
            cx += width
        pill(c, x + 7, y + 6, 44, 16, seq, color, white, 7.2, BOLD)
        y += row_h
    return y


def page_score(c):
    page_header(c, "FEUILLE DE MATCH", "Une ligne par séquence — score cumulé en fin de ligne", 5)
    half = (CONTENT_W - 12) / 2
    team_card(c, M, 96, half, 58, "MON CLUB — DOMICILE", GREEN_DARK)
    team_card(c, M + half + 12, 96, half, 58, "ADVERSAIRE — EXTÉRIEUR", BLUE_DARK)
    y = score_table(c, M, 170, "Domicile", GREEN_DARK, GREEN_LIGHT)
    y = score_table(c, M, y + 18, "Extérieur", BLUE_DARK, BLUE_LIGHT)
    box(c, M, y + 18, CONTENT_W, 44, fill=PITCH_DARK, stroke=None, radius=10)
    text(c, M + 16, y + 36, "SCORE FINAL", 8, BOLD, GOLD)
    text(c, M + 16, y + 54, "Mon club ______  –  ______  Adversaire", 13, EXTRA, white,
         max_w=CONTENT_W - 32)
    legend_y = y + 82
    section(c, M, legend_y, CONTENT_W, "Lecture des totaux")
    legends = [
        ("≤ 4  RATÉ", RED, RED_LIGHT),
        ("5-6  REPOUSSÉ", ORANGE, ORANGE_LIGHT),
        ("7-8  ARRÊTÉ", BLUE, BLUE_LIGHT),
        ("9-10  BUT", GREEN, GREEN_LIGHT),
        ("11+  SPECTACULAIRE", GOLD_DARK, GOLD_LIGHT),
    ]
    lw = (CONTENT_W - 32) / 5
    for i, (label, color, light) in enumerate(legends):
        pill(c, M + i * (lw + 8), legend_y + 18, lw, 24, label, light, color, 7.2, BOLD)
    text(c, M, legend_y + 58,
         "Détail du calcul : ATQ + action + bonus + dé 2 – malus défense (ex. 4+1+0+4–1 = 8).",
         8, REG, MUTED, max_w=CONTENT_W)
    page_footer(c)


def page_help(c):
    page_header(c, "MODE D'EMPLOI & IMPRESSION", "Tout ce qu'il faut pour jouer", 6)
    col_w = (CONTENT_W - 16) / 2
    x1, x2 = M, M + col_w + 16

    y = section(c, x1, 96, col_w, "Contenu du kit")
    box(c, x1, y, col_w, 112, fill=SOFT, stroke=LINE, radius=8)
    content = [
        "01  Carte de référence",
        "02  Cartes tactiques",
        "03  Cartes clubs",
        "04  Jetons de jeu",
        "05  Feuille de match",
        "06  Mode d'emploi",
    ]
    for i, line in enumerate(content):
        text(c, x1 + 14, y + 18 + i * 15, line, 8.5, SEMIBOLD if i % 2 == 0 else REG, PITCH_DARK)
    y += 124

    y = section(c, x1, y, col_w, "Impression")
    box(c, x1, y, col_w, 86, fill=SOFT, stroke=LINE, radius=8)
    tips = [
        "A4, échelle 100 % / taille réelle.",
        "Papier 160-200 g pour les cartes.",
        "Plastification conseillée.",
        "2 dés, un crayon, les jetons.",
    ]
    for i, line in enumerate(tips):
        text(c, x1 + 14, y + 18 + i * 16, "•  " + line, 8.3, REG, INK, max_w=col_w - 28)
    y += 98

    y = section(c, x1, y, col_w, "Exemple complet")
    box(c, x1, y, col_w, 100, fill=GOLD_LIGHT, stroke=GOLD, radius=8)
    example = [
        "31-45' : Tous devant (ATQ +1).",
        "ATQ 4 + tactique 1 + action 1 + dé 2 (4)",
        "– malus défense 1 = total 9 : BUT !",
        "Note : total 9, résultat « but », score 1.",
    ]
    cy = y + 18
    for line in example:
        cy = paragraph(c, x1 + 14, cy, line, col_w - 28, 8.2, REG, PITCH_DARK, leading=11) + 2

    y2 = section(c, x2, 96, col_w, "Tactique de l'adversaire")
    text(c, x2, y2, "Choisis la tienne, puis lance 1 dé pour lui.", 8.2, REG, MUTED, max_w=col_w)
    y2 += 16
    rows = [
        ["DÉ", "TACTIQUE", "EFFET"],
        ["1-2", "Bloc bas", "ATQ –1 ; vous –1 au prochain tour"],
        ["3-4", "Équilibré", "Aucun bonus / malus"],
        ["5", "Tous devant", "ATQ +1 ; DÉF –1"],
        ["6", "Contre-attaque", "+2 si dé 1 = 3 ; +1 si 4 ; puis DÉF –1"],
    ]
    y2 = table(c, x2, y2, [34, 82, col_w - 116], rows, row_h=24,
               aligns=["c", "l", "l"], font_size=8) + 8
    text(c, x2, y2 + 8, "Contre-attaque : DÉF –1 au tour suivant si activée.", 7.8, REG, MUTED,
         max_w=col_w)
    y2 += 24

    y2 = section(c, x2, y2, col_w, "Dernière séquence (76-90')")
    box(c, x2, y2, col_w, 86, fill=SOFT, stroke=LINE, radius=8)
    last = [
        "Pas de dé pour l'adversaire.",
        "S'il est mené : il joue Tous devant.",
        "S'il mène : il joue Bloc bas.",
        "À égalité : lancez le dé.",
    ]
    for i, line in enumerate(last):
        text(c, x2 + 14, y2 + 18 + i * 16, "•  " + line, 8.3, REG, INK, max_w=col_w - 28)
    y2 += 98

    y2 = section(c, x2, y2, col_w, "Les 6 séquences")
    box(c, x2, y2, col_w, 54, fill=SOFT, stroke=LINE, radius=8)
    text(c, x2 + 14, y2 + 22, "0-15'  •  16-30'  •  31-45'", 8.5, SEMIBOLD, PITCH_DARK)
    text(c, x2 + 14, y2 + 40, "46-60'  •  61-75'  •  76-90'", 8.5, SEMIBOLD, PITCH_DARK)

    box(c, M, 540, CONTENT_W, 70, fill=PITCH_DARK, stroke=None, radius=12)
    ball(c, W - M - 42, 575, 20, GOLD)
    text(c, M + 20, 570, "BON JEU !", 20, EXTRA, GOLD)
    text(c, M + 20, 592, "6 séquences  •  2 dés  •  1 vainqueur", 10, SEMIBOLD, white)
    page_footer(c)


def main():
    c = canvas.Canvas(OUT, pagesize=A4)
    c.setTitle("Football Dice — Kit d'impression")
    c.setAuthor("Football Dice")
    page_reference(c)
    c.showPage()
    page_tactics(c)
    c.showPage()
    page_clubs(c)
    c.showPage()
    page_tokens(c)
    c.showPage()
    page_score(c)
    c.showPage()
    page_help(c)
    c.showPage()
    c.save()
    print(f"PDF genere : {OUT}")


if __name__ == "__main__":
    main()
