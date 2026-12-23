#!/usr/bin/env python3
"""Genere le kit d'impression Football Dice (A4, prets a imprimer).

Usage : python3 generer_football_dice.py
Dependance : reportlab (pip install reportlab)
Sortie : Football_Dice_Kit_IMPRESSION.pdf (a cote de ce script)
"""

import math
import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas

W, H = A4
M = 30.0
CONTENT_W = W - 2 * M
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "Football_Dice_Kit_IMPRESSION.pdf")

GREEN_DARK = HexColor("#14532D")
GREEN = HexColor("#1B7A43")
GREEN_LIGHT = HexColor("#E7F4EC")
GOLD = HexColor("#E6A700")
GOLD_LIGHT = HexColor("#FFF6DB")
RED = HexColor("#C0392B")
RED_LIGHT = HexColor("#FBEAE8")
ORANGE = HexColor("#D96A1B")
ORANGE_LIGHT = HexColor("#FDF0E4")
BLUE = HexColor("#2E86C1")
BLUE_LIGHT = HexColor("#E9F2FA")
GREY = HexColor("#5D6D7E")
GREY_LIGHT = HexColor("#F4F6F4")
BORDER = HexColor("#C9D2CC")
INK = HexColor("#1C2B21")
PALE_GREEN = HexColor("#CFE8D8")

BOLD = "Helvetica-Bold"
REG = "Helvetica"
ITAL = "Helvetica-Oblique"


def ty(y):
    """Convertit une coordonnee mesuree depuis le haut en coordonnee PDF."""
    return H - y


def text(c, x, y, s, size=9, font=REG, color=INK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, ty(y), s)


def text_c(c, x, y, s, size=9, font=REG, color=INK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(x, ty(y), s)


def text_r(c, x, y, s, size=9, font=REG, color=INK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawRightString(x, ty(y), s)


def box(c, x, y, w, h, fill=None, stroke=BORDER, lw=0.7, dashed=False, radius=0):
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


def section(c, x, y, w, title):
    text(c, x, y, title.upper(), 10, BOLD, GREEN_DARK)
    c.setStrokeColor(GREEN)
    c.setLineWidth(1.1)
    c.line(x, ty(y) + 4, x + w, ty(y) + 4)
    return y + 18


def table(c, x, y, widths, rows, row_h=15, header=True, aligns=None,
          font_size=8.5, header_fill=GREEN_DARK, pad=4):
    """Draws a table from y (top). Returns the y of the table bottom."""
    total_w = sum(widths)
    aligns = aligns or ["l"] * len(widths)
    for r, row in enumerate(rows):
        is_header = header and r == 0
        fill = header_fill if is_header else (GREY_LIGHT if r % 2 == 0 else white)
        box(c, x, y, total_w, row_h, fill=fill, stroke=BORDER, lw=0.5)
        cx = x
        for i, cell in enumerate(row):
            if i > 0:
                c.setStrokeColor(BORDER)
                c.setLineWidth(0.5)
                c.line(cx, ty(y), cx, ty(y) - row_h)
            color = white if is_header else INK
            font = BOLD if is_header else REG
            baseline = y + row_h / 2 + font_size * 0.36
            if aligns[i] == "c":
                text_c(c, cx + widths[i] / 2, baseline, str(cell), font_size, font, color)
            elif aligns[i] == "r":
                text_r(c, cx + widths[i] - pad, baseline, str(cell), font_size, font, color)
            else:
                text(c, cx + pad, baseline, str(cell), font_size, font, color)
            cx += widths[i]
        y += row_h
    return y


def ball(c, cx, cy, r, color=white):
    """Ballon de football simplifie, cy mesure depuis le haut."""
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


def scissors(c, x, y, s=8, color=GREY):
    c.saveState()
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(1.2)
    c.circle(x, ty(y) - s * 0.55, s * 0.32, stroke=1, fill=0)
    c.circle(x + s * 0.9, ty(y) - s * 0.55, s * 0.32, stroke=1, fill=0)
    c.line(x + s * 0.25, ty(y) - s * 0.3, x + s * 1.25, ty(y) + s * 0.65)
    c.line(x + s * 1.15, ty(y) - s * 0.3, x + s * 0.15, ty(y) + s * 0.65)
    c.restoreState()


def page_header(c, title, subtitle, page_no):
    box(c, 0, 0, W, 66, fill=GREEN_DARK, stroke=None)
    box(c, 0, 66, W, 4, fill=GOLD, stroke=None)
    ball(c, W - M - 14, 32, 15)
    text(c, M, 30, title, 19, BOLD, white)
    text(c, M, 50, subtitle, 9, REG, PALE_GREEN)
    text_r(c, W - M, 84, f"Football Dice  •  {page_no}/5", 7.5, REG, GREY)


def page_footer(c):
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.6)
    c.line(M, 30, W - M, 30)
    text(c, M, H - 16, "Football Dice — kit d'impression A4 — imprimer à 100 % (taille réelle)",
         7, REG, GREY)


# ---------------------------------------------------------------- page 1
def page_reference(c):
    page_header(c, "CARTE DE RÉFÉRENCE", "Solo  •  2 dés  •  6 séquences  •  90 minutes", 1)
    col_w = (CONTENT_W - 16) / 2
    x1, x2 = M, M + col_w + 16
    y = 96

    # Colonne gauche : formule, deroule, resultats, exemple
    y = section(c, x1, y, col_w, "La formule du tir")
    box(c, x1, y, col_w, 48, fill=GREEN_LIGHT, stroke=GREEN, radius=4)
    text_c(c, x1 + col_w / 2, y + 21,
           "Total = ATQ + action + bonus + dé 2 – malus", 11.5, BOLD, GREEN_DARK)
    text_c(c, x1 + col_w / 2, y + 38, "(malus = défense adverse)", 8.5, ITAL, GREEN_DARK)
    y += 62

    y = section(c, x1, y, col_w, "Déroulement d'une séquence")
    steps = [
        ("1", "Tactique : choisissez-en une (carte) pour la séquence."),
        ("2", "Lancez les deux dés ensemble."),
        ("3", "Action : dé 1 = qualité de l'action (table ci-contre)."),
        ("4", "Finition : dé 2 = valeur du tir."),
        ("5", "Adversaire : tire sa tactique au dé (page 5)."),
    ]
    for n, label in steps:
        c.setFillColor(GREEN)
        c.circle(x1 + 8, ty(y + 6), 8, stroke=0, fill=1)
        text_c(c, x1 + 8, y + 9, n, 9, BOLD, white)
        text(c, x1 + 22, y + 9, label, 8.8)
        y += 19
    y += 10

    y = section(c, x1, y, col_w, "Résultat du tir (selon le total)")
    results = [
        ("4 ou moins", "RATÉ", RED, RED_LIGHT),
        ("5 – 6", "REPOUSSÉ", ORANGE, ORANGE_LIGHT),
        ("7 – 8", "ARRÊTÉ", BLUE, BLUE_LIGHT),
        ("9 – 10", "BUT !", GREEN, GREEN_LIGHT),
        ("11 ou plus", "SPECTACULAIRE !", GOLD, GOLD_LIGHT),
    ]
    for rng, label, col, light in results:
        box(c, x1, y, col_w, 22, fill=light, stroke=col, lw=0.8, radius=3)
        box(c, x1, y, 70, 22, fill=col, stroke=None, radius=3)
        text_c(c, x1 + 35, y + 15.5, rng, 9, BOLD, white)
        text(c, x1 + 80, y + 15.5, label, 10, BOLD, col)
        if label.startswith("SPECTACULAIRE"):
            star(c, x1 + col_w - 15, y + 11, 7)
        y += 25
    y += 10

    y = section(c, x1, y, col_w, "Exemple")
    box(c, x1, y, col_w, 46, fill=GREY_LIGHT, stroke=BORDER, radius=4)
    text(c, x1 + 8, y + 19, "ATQ 4 + action 1 + tactique 0 + dé 2 (4)", 9)
    text(c, x1 + 8, y + 35, "– défense 1 = 8  →  TIR ARRÊTÉ", 9, BOLD, BLUE)

    # Colonne droite : tables de reference
    y2 = section(c, x2, 96, col_w, "Dé 1 — qualité de l'action")
    rows = [
        ["DÉ", "ACTION", "BONUS"],
        ["1", "Perte de balle", "Fin, pas de tir"],
        ["2", "Faute", "+1"],
        ["3", "Récupération", "0"],
        ["4", "Construction", "0"],
        ["5", "Occasion", "+1"],
        ["6", "Grosse occasion", "+2"],
    ]
    y2 = table(c, x2, y2, [32, 122, col_w - 154], rows, row_h=19,
               aligns=["c", "l", "l"], font_size=9) + 14

    y2 = section(c, x2, y2, col_w, "Malus selon la défense adverse")
    rows = [
        ["DÉF", "1-2", "3", "4", "5"],
        ["MALUS", "0", "–1", "–2", "–3"],
    ]
    y2 = table(c, x2, y2, [col_w / 5] * 5, rows, row_h=19,
               aligns=["c"] * 5, font_size=9) + 14

    y2 = section(c, x2, y2, col_w, "Les doubles (s'ajoutent à l'action)")
    doubles = [
        ("1-1", "ROUGE : ATQ –1 au prochain lancer", RED),
        ("2-2", "BLESSURE : ATQ –1 jusqu'à la fin", RED),
        ("3-3", "PENALTY : 1 dé ; 1-3 raté, 4-6 but", INK),
        ("4-4", "VAR : si but, 1 dé ; 1-3 annulé, sinon penalty", INK),
        ("5-5", "STADE EN FEU : +2 au prochain tir", GOLD),
        ("6-6", "COUP DE FOLIE : but immédiat", GREEN),
    ]
    for d, label, col in doubles:
        box(c, x2, y2, 36, 20, fill=GREEN_DARK, stroke=None, radius=3)
        text_c(c, x2 + 18, y2 + 14, d, 9, BOLD, white)
        text(c, x2 + 42, y2 + 14, label, 8.3, REG, col)
        y2 += 22
    y2 += 10

    y2 = section(c, x2, y2, col_w, "Moral & forme")
    moral = [
        "Victoire +1 / défaite –1 (moral de 0 à 5).",
        "Moral 0-1 : –1 au 1er tir suivant.  Moral 4-5 : +1 au 1er tir.",
        "2 buts ou plus marqués : forme +1 et +1 au 1er tir suivant.",
    ]
    for line in moral:
        text(c, x2, y2 + 9, line, 8.3)
        y2 += 14
    y2 += 18

    y2 = section(c, x2, y2, col_w, "Dernière séquence (76-90')")
    final = [
        ("Mené :", "+1 ATQ", GREEN),
        ("En tête :", "–1 ATQ", RED),
        ("Égalité :", "prudent 0, ou risque +2 ATQ / –1 DÉF", INK),
    ]
    for label, effect, col in final:
        text(c, x2, y2 + 9, label, 8.3, BOLD)
        text(c, x2 + 56, y2 + 9, effect, 8.3, REG, col)
        y2 += 14

    # Bandeau bas : les 6 sequences
    by = 672
    by = section(c, M, by, CONTENT_W, "Les 6 séquences de jeu")
    seq_w = (CONTENT_W - 5 * 8) / 6
    for i, seq in enumerate(["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"]):
        sx = M + i * (seq_w + 8)
        box(c, sx, by, seq_w, 34, fill=GREEN_LIGHT if i < 5 else GOLD_LIGHT,
            stroke=GREEN if i < 5 else GOLD, radius=3)
        text_c(c, sx + seq_w / 2, by + 13, f"SÉQUENCE {i + 1}", 7, REG, GREEN_DARK)
        text_c(c, sx + seq_w / 2, by + 27, seq, 10.5, BOLD, GREEN_DARK)
    page_footer(c)


# ---------------------------------------------------------------- page 2
def tactic_card(c, x, y, w, h, name, lines, color):
    box(c, x, y, w, h, fill=white, stroke=color, lw=1.2, dashed=True, radius=6)
    box(c, x, y, w, 28, fill=color, stroke=None, radius=6)
    box(c, x, y + 22, w, 6, fill=color, stroke=None)
    text_c(c, x + w / 2, y + 19, name, 13, BOLD, white)
    cy = y + 48
    for line in lines:
        text_c(c, x + w / 2, cy, line, 9.5, REG, INK)
        cy += 16


def club_card(c, x, y, w, h, club, atq, dif):
    box(c, x, y, w, h, fill=white, stroke=GREY, lw=0.8, dashed=True, radius=5)
    box(c, x, y, w, 24, fill=GREEN_DARK, stroke=None, radius=5)
    box(c, x, y + 19, w, 5, fill=GREEN_DARK, stroke=None)
    text_c(c, x + w / 2, y + 16, club, 10, BOLD, white)
    text_c(c, x + w / 2, y + 46, f"ATQ {atq}", 11, BOLD, GREEN_DARK)
    text_c(c, x + w / 2, y + 66, f"DÉF {dif}", 11, BOLD, BLUE)


def page_cards(c):
    page_header(c, "CARTES À DÉCOUPER", "Tactiques + clubs — imprimez sur papier 160 g ou plus", 2)
    y = 96
    scissors(c, W - M - 20, y - 4)
    text_r(c, W - M - 28, y, "Découper sur les pointillés", 8, ITAL, GREY)

    y = section(c, M, y, CONTENT_W, "Cartes tactiques (1 par séquence)")
    cw, ch = (CONTENT_W - 14) / 2, 118
    tactics = [
        ("BLOC BAS", ["ATQ –1 ;", "rival –1 au prochain tour"], BLUE),
        ("ÉQUILIBRÉ", ["Aucun bonus", "ni malus"], GREY),
        ("TOUS DEVANT", ["ATQ +1 ;", "DÉF –1"], ORANGE),
        ("CONTRE-ATTAQUE", ["+2 si dé 1 = 3 ; +1 si dé 1 = 4", "DÉF –1 au tour suivant", "si activée"], GREEN),
    ]
    for i, (name, lines, color) in enumerate(tactics):
        cx = M + (i % 2) * (cw + 14)
        cy = y + (i // 2) * (ch + 14)
        tactic_card(c, cx, cy, cw, ch, name, lines, color)
    y += 2 * ch + 14 + 26

    y = section(c, M, y, CONTENT_W, "Cartes clubs (ATQ 2 à 5 / DÉF 2 à 5)")
    cw2, ch2, gap2 = (CONTENT_W - 3 * 10) / 4, 84, 10
    clubs = [
        ("Bayern Munich", "4", "3"), ("Arsenal", "3", "4"),
        ("Real Madrid", "4", "3"), ("PSG", "3", "4"),
        ("Inter Milan", "3-2", "5"), ("FC Barcelone", "5", "2"),
        ("Manchester City", "4", "3"), ("Liverpool", "3", "4"),
    ]
    for i, (club, atq, dif) in enumerate(clubs):
        cx = M + (i % 4) * (cw2 + gap2)
        cy = y + (i // 4) * (ch2 + 12)
        club_card(c, cx, cy, cw2, ch2, club, atq, dif)
    page_footer(c)


# ---------------------------------------------------------------- page 3
def token(c, cx, cy, d, top, big, small, fill, text_color=white, big_size=20):
    c.saveState()
    c.setFillColor(fill)
    c.setStrokeColor(GREEN_DARK)
    c.setLineWidth(1)
    c.circle(cx, ty(cy), d / 2, stroke=1, fill=1)
    c.setStrokeColor(HexColor("#FFFFFF"))
    c.setLineWidth(0.8)
    c.circle(cx, ty(cy), d / 2 - 4, stroke=1, fill=0)
    c.restoreState()
    text_c(c, cx, cy - d / 2 + 18, top, 7.5, BOLD, text_color)
    text_c(c, cx, cy + 3, big, big_size, BOLD, text_color)
    if small:
        text_c(c, cx, cy + d / 2 - 16, small, 7, REG, text_color)


def page_tokens(c):
    page_header(c, "JETONS À DÉCOUPER", "Moral / forme + modificateurs actifs", 3)
    y = 96
    scissors(c, W - M - 20, y - 4)
    text_r(c, W - M - 28, y, "Découper les ronds", 8, ITAL, GREY)

    d, gap = 120, 15
    xs = [M + d / 2 + i * (d + gap) for i in range(4)]
    row_tops = [y + 16, y + 16 + d + gap, y + 16 + 2 * (d + gap)]
    centers = [t + d / 2 for t in row_tops]

    # Rangée 1 : moral 0 a 3
    for i, n in enumerate(["0", "1", "2", "3"]):
        col = GREY if n == "0" else GREEN
        token(c, xs[i], centers[0], d, "MORAL / FORME", n, "", col, big_size=36)
    # Rangée 2 : moral 4-5 + modificateurs de tir
    token(c, xs[0], centers[1], d, "MORAL / FORME", "4", "", GREEN_DARK, big_size=36)
    token(c, xs[1], centers[1], d, "MORAL / FORME", "5", "", GOLD,
          text_color=GREEN_DARK, big_size=36)
    token(c, xs[2], centers[1], d, "PROCHAIN TIR", "+1", "moral 4-5 ou forme", BLUE)
    token(c, xs[3], centers[1], d, "STADE EN FEU", "+2", "au prochain tir", GOLD,
          text_color=GREEN_DARK)
    # Rangée 3 : modificateurs de fiches
    token(c, xs[0], centers[2], d, "MODIFICATEUR", "ATQ –1", "attaque réduite", RED, big_size=17)
    token(c, xs[1], centers[2], d, "MODIFICATEUR", "DÉF –1", "défense réduite", RED, big_size=17)
    token(c, xs[2], centers[2], d, "BLESSURE", "ATQ –1", "jusqu'en fin de match", ORANGE, big_size=17)
    token(c, xs[3], centers[2], d, "CARTE ROUGE", "ATQ –1", "au prochain lancer", RED, big_size=17)

    note_y = row_tops[2] + d + 26
    box(c, M, note_y, CONTENT_W, 38, fill=GREEN_LIGHT, stroke=GREEN, radius=4)
    text(c, M + 10, note_y + 16,
         "Moral : victoire +1, défaite –1 (0 à 5).  Moral 0-1 : –1 au 1er tir ; moral 4-5 : +1 au 1er tir.",
         8.5, REG, GREEN_DARK)
    text(c, M + 10, note_y + 30,
         "Gardez sur la table les jetons de modificateurs actifs ; retirez-les une fois leur effet joué.",
         8.5, REG, GREEN_DARK)
    page_footer(c)


# ---------------------------------------------------------------- page 4
def match_table(c, x, y, title, color):
    y = section(c, x, y, CONTENT_W, title)
    fixed = [56, 78, 36, 36, 131, 42, 102]
    widths = fixed + [CONTENT_W - sum(fixed)]
    rows = [["SÉQUENCE", "TACTIQUE", "DÉ 1", "DÉ 2", "DÉTAIL DU CALCUL",
             "TOTAL", "RÉSULTAT", "SCORE"]]
    for seq in ["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"]:
        rows.append([seq, "", "", "", "", "", "", ""])
    aligns = ["c", "l", "c", "c", "l", "c", "l", "c"]
    return table(c, x, y, widths, rows, row_h=26, aligns=aligns,
                 font_size=8.5, header_fill=color)


def page_sheet(c):
    page_header(c, "FEUILLE DE MATCH", "Une ligne par séquence — score cumulé en fin de ligne", 4)
    y = 96
    half = (CONTENT_W - 12) / 2
    box(c, M, y, half, 36, fill=GREY_LIGHT, stroke=BORDER, radius=4)
    text(c, M + 8, y + 15, "Mon club : ____________________", 9, BOLD)
    text(c, M + 8, y + 29, "ATQ ____   DÉF ____", 9)
    box(c, M + half + 12, y, half, 36, fill=GREY_LIGHT, stroke=BORDER, radius=4)
    text(c, M + half + 20, y + 15, "Adversaire : ____________________", 9, BOLD)
    text(c, M + half + 20, y + 29, "ATQ ____   DÉF ____", 9)
    y += 50

    y = match_table(c, M, y, "Domicile", GREEN_DARK)
    y += 20
    y = match_table(c, M, y, "Extérieur", BLUE)
    y += 22

    box(c, M, y, CONTENT_W, 32, fill=GOLD_LIGHT, stroke=GOLD, lw=1.1, radius=4)
    text(c, M + 12, y + 21, "SCORE FINAL :   Mon club  ______  –  ______  Adversaire", 12, BOLD, GREEN_DARK)
    y += 46
    text(c, M, y, "Lecture des totaux : 4 ou moins = raté  •  5-6 = repoussé  •  7-8 = arrêtéd  •  9-10 = but  •  11+ = spectaculaire.",
         8, REG, GREY)
    text(c, M, y + 13, "Détail du calcul : ATQ + action + bonus + dé 2 – malus défense (ex. 4+1+0+4–1 = 8).",
         8, REG, GREY)
    page_footer(c)


# ---------------------------------------------------------------- page 5
def page_help(c):
    page_header(c, "MODE D'EMPLOI & IMPRESSION", "Tout ce qu'il faut pour jouer", 5)
    y = 96
    col_w = (CONTENT_W - 16) / 2
    x1, x2 = M, M + col_w + 16

    y = section(c, x1, y, col_w, "Contenu du kit")
    content = [
        "Page 1 : carte de référence (formule, tables, doubles).",
        "Page 2 : 4 cartes tactiques + 8 cartes clubs.",
        "Page 3 : 12 jetons (moral / forme + modificateurs).",
        "Page 4 : feuille de match (domicile + extérieur).",
        "Page 5 : ce mode d'emploi.",
    ]
    for line in content:
        text(c, x1, y + 9, "•  " + line, 8.8)
        y += 15
    y += 12

    y = section(c, x1, y, col_w, "Impression")
    tips = [
        "Format A4, échelle 100 % / taille réelle (pas « ajuster »).",
        "Cartes et jetons : papier 160-200 g, plastification conseillée.",
        "Découper sur les pointillés ; agrafer les feuilles de match.",
        "Il vous faut : 2 dés à 6 faces, un crayon, les jetons.",
    ]
    for line in tips:
        text(c, x1, y + 9, "•  " + line, 8.8)
        y += 15
    y += 12

    y = section(c, x1, y, col_w, "Exemple complet")
    box(c, x1, y, col_w, 66, fill=GREY_LIGHT, stroke=BORDER, radius=4)
    example = [
        "Séquence 31-45' : vous jouez Tous devant (ATQ +1).",
        "ATQ 4 + tactique 1 + action 1 (dé 1 = 5, occasion +1)",
        "+ dé 2 = 4 – malus défense 1 = total 9 : BUT !",
        "Notez 9 dans TOTAL, « but » en RÉSULTAT, 1 dans SCORE.",
    ]
    for i, line in enumerate(example):
        text(c, x1 + 8, y + 16 + i * 13, line, 8.2)

    y2 = section(c, x2, 96, col_w, "Tactique de l'adversaire")
    text(c, x2, y2 + 2, "Choisissez la vôtre, puis lancez 1 dé pour lui :", 8.5, ITAL)
    y2 += 16
    rows = [
        ["DÉ", "TACTIQUE", "EFFET"],
        ["1-2", "Bloc bas", "ATQ –1 ; vous –1 au prochain tour"],
        ["3-4", "Équilibré", "Aucun bonus / malus"],
        ["5", "Tous devant", "ATQ +1 ; DÉF –1"],
        ["6", "Contre-attaque", "+2 si dé 1 = 3 ; +1 si 4 ; puis DÉF –1"],
    ]
    y2 = table(c, x2, y2, [34, 82, col_w - 116], rows, row_h=20,
               aligns=["c", "l", "l"], font_size=8) + 8
    text(c, x2, y2 + 8, "Contre-attaque : DÉF –1 au tour suivant si activée.", 8)
    y2 += 22

    y2 = section(c, x2, y2, col_w, "Dernière séquence (76-90')")
    text(c, x2, y2 + 4, "Pas de dé pour l'adversaire :", 8.5, BOLD)
    y2 += 16
    last = [
        "S'il est mené : il joue Tous devant.",
        "S'il mène : il joue Bloc bas.",
        "À égalité : lancez le dé.",
    ]
    for line in last:
        text(c, x2, y2 + 8, "•  " + line, 8.5)
        y2 += 15
    y2 += 10

    y2 = section(c, x2, y2, col_w, "Les 6 séquences")
    text(c, x2, y2 + 8, "0-15'  •  16-30'  •  31-45'", 8.5)
    text(c, x2, y2 + 22, "46-60'  •  61-75'  •  76-90'", 8.5)

    page_footer(c)


def main():
    c = canvas.Canvas(OUT, pagesize=A4)
    c.setTitle("Football Dice — Kit d'impression")
    c.setAuthor("Football Dice")
    page_reference(c)
    c.showPage()
    page_cards(c)
    c.showPage()
    page_tokens(c)
    c.showPage()
    page_sheet(c)
    c.showPage()
    page_help(c)
    c.showPage()
    c.save()
    print(f"PDF genere : {OUT}")


if __name__ == "__main__":
    main()
