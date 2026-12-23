#!/usr/bin/env python3
# Football Dice - Extension : nouvelles cartes clubs + plateaux stade par équipe
import math
import random
import pymupdf

random.seed(42)

# ---------- couleurs ----------
def C(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))

BLACK = C('0a0a0a')
GOLD = C('f0a41c')
ORANGE = C('e67e22')
WHITE = C('ffffff')
GREY = C('9aa0a6')
DARKGREY = C('3a3f44')
PITCH = C('0e3a1f')
PITCH_LIGHT = C('1e6b3c')
RED = C('c0392b')
GREEN = C('1e8449')
BLUE = C('2980b9')

def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

def contrast(c):
    return BLACK if lum(c) > 0.55 else WHITE

def D(dashes):
    return '[' + ' '.join(str(d) for d in dashes) + '] 0' if dashes else None

# ---------- équipes ----------
TEAMS = [
    dict(name='RENNES', primary=C('e30613'), secondary=WHITE,
         border=C('e30613'), initials='SRFC', atq='3', def_='3'),
    dict(name='TOTTENHAM', primary=C('132257'), secondary=WHITE,
         border=C('c9d4e8'), initials='THFC', atq='4', def_='3'),
    dict(name='GALATASARAY', primary=C('a90432'), secondary=C('f9b000'),
         border=C('f9b000'), initials='GAL', atq='4', def_='2'),
    dict(name='LENS', primary=C('fdb913'), secondary=C('e30613'),
         border=C('fdb913'), initials='RCL', atq='3', def_='4', crest_text=C('a00000')),
    dict(name='BAYER LEVERKUSEN', primary=C('e32219'), secondary=WHITE,
         border=C('e32219'), initials='B04', atq='4', def_='4'),
    dict(name='AJAX', primary=C('d2122e'), secondary=WHITE,
         border=C('f2f2f2'), initials='AJAX', atq='4', def_='2'),
    dict(name='BODØ/GLIMT', primary=C('ffcc00'), secondary=BLACK,
         border=C('ffcc00'), initials='B/G', atq='3', def_='3', crest_text=BLACK),
    dict(name='BETIS', primary=C('00954c'), secondary=WHITE,
         border=C('00954c'), initials='RB', atq='3', def_='3'),
    dict(name='SÉVILLE', primary=C('d60000'), secondary=WHITE,
         border=C('d60000'), initials='SFC', atq='3', def_='4'),
]
BLANK_CARD = dict(name='VOTRE CLUB', primary=C('7f8c8d'), secondary=WHITE,
                  border=C('bdc3c7'), initials='??', atq='?', def_='?')
BLANK_BOARD = dict(name='VOTRE ÉQUIPE', primary=C('7f8c8d'),
                   secondary=WHITE, border=C('bdc3c7'), initials='??', atq='?', def_='?')

# ---------- primitives ----------
def text(page, x, y, s, size=8, font='helv', color=WHITE):
    page.insert_text((x, y), s, fontname=font, fontsize=size, color=color)

def text_c(page, cx, y, s, size=8, font='helv', color=WHITE):
    w = pymupdf.get_text_length(s, fontname=font, fontsize=size)
    page.insert_text((cx - w / 2, y), s, fontname=font, fontsize=size, color=color)

def text_r(page, rx, y, s, size=8, font='helv', color=WHITE):
    w = pymupdf.get_text_length(s, fontname=font, fontsize=size)
    page.insert_text((rx - w, y), s, fontname=font, fontsize=size, color=color)

def rect(page, x0, y0, x1, y1, color=None, fill=None, width=1, dashes=None):
    page.draw_rect(pymupdf.Rect(x0, y0, x1, y1), color=color, fill=fill, width=width,
                   dashes=D(dashes))

def circle(page, cx, cy, r, color=None, fill=None, width=1, dashes=None):
    page.draw_circle(pymupdf.Point(cx, cy), r, color=color, fill=fill, width=width,
                     dashes=D(dashes))

def line(page, x0, y0, x1, y1, color=WHITE, width=1, dashes=None):
    page.draw_line(pymupdf.Point(x0, y0), pymupdf.Point(x1, y1), color=color,
                   width=width, dashes=D(dashes))

def poly(page, pts, fill=None, color=None, width=1):
    shape = page.new_shape()
    shape.draw_polyline([pymupdf.Point(*p) for p in pts])
    shape.finish(color=color, fill=fill, width=width, closePath=True)
    shape.commit()

def star(page, cx, cy, r, color=GOLD):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    poly(page, pts, fill=color)

def football(page, cx, cy, r, ring, detail=WHITE):
    circle(page, cx, cy, r, color=ring, fill=BLACK, width=1.1)
    pts = []
    for i in range(5):
        ang = -math.pi / 2 + i * 2 * math.pi / 5
        pts.append((cx + r * 0.42 * math.cos(ang), cy + r * 0.42 * math.sin(ang)))
    poly(page, pts, fill=detail)
    for p in pts:
        line(page, p[0], p[1], cx + r * 0.92 * (p[0] - cx) / (r * 0.42),
             cy + r * 0.92 * (p[1] - cy) / (r * 0.42), color=detail, width=0.55)
    circle(page, cx, cy, r, color=ring, width=1.1)

def laurel(page, cx, cy, radius, color=GOLD):
    for a0, a1 in ((100, 260), (-80, 80)):
        a = a0
        while a <= a1:
            rad = math.radians(a)
            lx = cx + radius * math.cos(rad)
            ly = cy + radius * math.sin(rad)
            tx, ty = -math.sin(rad), math.cos(rad)
            rx_, ry_ = math.cos(rad), math.sin(rad)
            L, W = 4.6, 1.7
            pts = [(lx + tx * L, ly + ty * L),
                   (lx + rx_ * W, ly + ry_ * W),
                   (lx - tx * L, ly - ty * L),
                   (lx - rx_ * W, ly - ry_ * W)]
            poly(page, pts, fill=color)
            a += 20

def crest(page, cx, cy, r, team, with_wreath=True):
    if with_wreath:
        laurel(page, cx, cy, r * 1.42)
    circle(page, cx, cy, r, color=team['secondary'], fill=team['primary'], width=1.6)
    circle(page, cx, cy, r * 0.78, color=team['secondary'], width=0.6)
    star(page, cx, cy - r * 0.48, r * 0.16, color=team['secondary'])
    fs = r * 0.52 if len(team['initials']) <= 3 else r * 0.42
    ctext = team.get('crest_text') or contrast(team['primary'])
    text_c(page, cx, cy + r * 0.42, team['initials'], size=fs, font='hebo', color=ctext)

def player(page, x, y, s, color=GOLD):
    w = 2.6 * s
    circle(page, x, y - 15 * s, 3.1 * s, fill=color)
    line(page, x, y - 11 * s, x + 2 * s, y - 1 * s, color=color, width=w)
    line(page, x, y - 9 * s, x - 6 * s, y - 3 * s, color=color, width=w * 0.8)
    line(page, x, y - 9 * s, x + 7 * s, y - 5 * s, color=color, width=w * 0.8)
    line(page, x + 2 * s, y - 1 * s, x - 5 * s, y + 10 * s, color=color, width=w)
    line(page, x + 2 * s, y - 1 * s, x + 9 * s, y + 8 * s, color=color, width=w)
    circle(page, x + 2 * s, y - 1 * s, w / 2, fill=color)
    circle(page, x + 14 * s, y + 10 * s, 3 * s, color=color, width=1)

def swirl(page, x, y, s, color):
    shape = page.new_shape()
    shape.draw_bezier(pymupdf.Point(x, y), pymupdf.Point(x + 10 * s, y - 8 * s),
                      pymupdf.Point(x + 18 * s, y + 2 * s), pymupdf.Point(x + 26 * s, y - 6 * s))
    shape.finish(color=color, width=0.8)
    shape.commit()

# ---------- carte club (230 x 160) ----------
def draw_card(page, x0, y0, team):
    w, h = 230, 160
    rect(page, x0, y0, x0 + w, y0 + h, fill=BLACK)
    rect(page, x0 + 4, y0 + 4, x0 + w - 4, y0 + h - 4, color=team['border'], width=2.2)
    rect(page, x0 + 9, y0 + 9, x0 + w - 9, y0 + h - 9, color=team['border'], width=0.7)
    m = 6.5
    per = []
    x = x0 + m
    while x <= x0 + w - m:
        per.append((x, y0 + m)); per.append((x, y0 + h - m)); x += 9
    y = y0 + m
    while y <= y0 + h - m:
        per.append((x0 + m, y)); per.append((x0 + w - m, y)); y += 9
    for px, py in per:
        circle(page, px, py, 1.05, fill=team['border'])
    for bx, by in ((x0 + 18, y0 + 18), (x0 + w - 18, y0 + 18),
                   (x0 + 18, y0 + h - 18), (x0 + w - 18, y0 + h - 18)):
        football(page, bx, by, 8.5, team['border'])
    text_c(page, x0 + w / 2, y0 + 25, team['name'], size=12.5, font='hebo', color=WHITE)
    tw = pymupdf.get_text_length(team['name'], fontname='hebo', fontsize=12.5)
    star(page, x0 + w / 2 - tw / 2 - 11, y0 + 20.5, 4)
    star(page, x0 + w / 2 + tw / 2 + 11, y0 + 20.5, 4)
    line(page, x0 + 48, y0 + 31, x0 + w - 48, y0 + 31, color=team['border'], width=1)
    crest(page, x0 + w / 2, y0 + 73, 23, team)
    ct = contrast(team['primary'])
    for bx, lab, val in ((x0 + 26, 'ATQ', team['atq']), (x0 + w - 54, 'DÉF', team['def_'])):
        rect(page, bx, y0 + 53, bx + 28, y0 + 89, color=GOLD, fill=team['primary'], width=0.8)
        text_c(page, bx + 14, y0 + 64, lab, size=6.5, font='hebo', color=ct)
        text_c(page, bx + 14, y0 + 83, val, size=17, font='hebo', color=ct)
    player(page, x0 + 62, y0 + 121, 1.0, color=GOLD)
    player(page, x0 + w - 62, y0 + 121, 1.0, color=GOLD)
    swirl(page, x0 + 30, y0 + 137, 1.0, team['border'])
    swirl(page, x0 + w - 56, y0 + 137, -1.0, team['border'])
    star(page, x0 + w / 2 - 8, y0 + 147, 2.6)
    star(page, x0 + w / 2, y0 + 148, 3.2)
    star(page, x0 + w / 2 + 8, y0 + 147, 2.6)

# ---------- stade miniature (170 x 54) ----------
def stadium(page, x0, y0, team):
    w = 170
    rect(page, x0 + 14, y0 + 2, x0 + w - 14, y0 + 12, fill=team['primary'])
    rect(page, x0 + 14, y0 + 44, x0 + w - 14, y0 + 54, fill=team['primary'])
    rect(page, x0 + 2, y0 + 2, x0 + 12, y0 + 54, fill=team['secondary'])
    rect(page, x0 + w - 12, y0 + 2, x0 + w - 2, y0 + 54, fill=team['secondary'])
    for _ in range(46):
        rx = random.uniform(x0 + 16, x0 + w - 16)
        ry = random.choice([random.uniform(y0 + 3, y0 + 11), random.uniform(y0 + 45, y0 + 53)])
        circle(page, rx, ry, 0.8, fill=random.choice([WHITE, GOLD, team['secondary']]))
    for _ in range(16):
        ry = random.uniform(y0 + 4, y0 + 52)
        rx = random.choice([random.uniform(x0 + 3, x0 + 11), random.uniform(x0 + w - 11, x0 + w - 3)])
        circle(page, rx, ry, 0.8, fill=random.choice([WHITE, GOLD]))
    rect(page, x0 + 14, y0 + 14, x0 + w - 14, y0 + 42, fill=PITCH_LIGHT)
    rect(page, x0 + 14, y0 + 14, x0 + w - 14, y0 + 42, color=WHITE, width=0.6)
    line(page, x0 + w / 2, y0 + 14, x0 + w / 2, y0 + 42, color=WHITE, width=0.6)
    circle(page, x0 + w / 2, y0 + 28, 5, color=WHITE, width=0.6)
    rect(page, x0 + 14, y0 + 20, x0 + 26, y0 + 36, color=WHITE, width=0.6)
    rect(page, x0 + w - 26, y0 + 20, x0 + w - 14, y0 + 36, color=WHITE, width=0.6)
    for px in (x0 - 6, x0 + w + 6):
        line(page, px, y0 + 18, px, y0 + 50, color=GREY, width=1.2)
        rect(page, px - 4, y0 + 12, px + 4, y0 + 18, fill=GOLD)
        line(page, px - 3, y0 + 18, px - 8, y0 + 30, color=GOLD, width=0.5)
        line(page, px + 3, y0 + 18, px + 8, y0 + 30, color=GOLD, width=0.5)

# ---------- plateau stade (794 x 256) ----------
SEQS = ["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"]

def slot(page, x0, y0, x1, y1, color, label_lines, label_color=GREY):
    rect(page, x0, y0, x1, y1, color=color, width=1, dashes=[4, 3])
    n = len(label_lines)
    cy = (y0 + y1) / 2
    for i, (s, f, sz) in enumerate(label_lines):
        text_c(page, (x0 + x1) / 2, cy + (i - (n - 1) / 2) * (sz + 3) + sz / 3,
               s, size=sz, font=f, color=label_color)

def draw_board(page, x0, y0, team):
    w, h = 794, 256
    rect(page, x0, y0, x0 + w, y0 + h, color=GREY, width=0.7, dashes=[5, 4])
    rect(page, x0 + 5, y0 + 5, x0 + w - 5, y0 + h - 5, color=team['border'], fill=BLACK, width=1.4)
    # ---- en-tête ----
    crest(page, x0 + 38, y0 + 30, 18, team, with_wreath=False)
    text(page, x0 + 64, y0 + 24, team['name'], size=14, font='hebo', color=WHITE)
    text(page, x0 + 64, y0 + 42, f"ATQ {team['atq']}  ·  DÉF {team['def_']}", size=8.5,
         font='hebo', color=GOLD)
    stadium(page, x0 + 305, y0 + 4, team)
    text(page, x0 + 520, y0 + 24, 'Adversaire :', size=8.5, color=WHITE)
    line(page, x0 + 585, y0 + 25, x0 + 778, y0 + 25, color=GREY, width=0.6)
    text(page, x0 + 520, y0 + 42, 'Domicile / Extérieur :', size=8.5, color=WHITE)
    line(page, x0 + 650, y0 + 43, x0 + 778, y0 + 43, color=GREY, width=0.6)
    line(page, x0 + 14, y0 + 58, x0 + w - 14, y0 + 58, color=team['border'], width=0.8)
    # ---- carte club (230 x 160) ----
    slot(page, x0 + 14, y0 + 62, x0 + 244, y0 + 222, team['border'],
         [('CARTE CLUB', 'hebo', 8), ('(à poser ici)', 'helv', 6.5)])
    text(page, x0 + 14, y0 + 232, 'Total = ATQ + action + bonus + dé 2 - malus défense',
         size=6.3, color=GREY)
    text(page, x0 + 14, y0 + 242, 'Défense adverse : 1-2 : 0 · 3 : -1 · 4 : -2 · 5 : -3',
         size=6.3, color=GREY)
    # ---- tactique + dés ----
    slot(page, x0 + 252, y0 + 62, x0 + 366, y0 + 146, GOLD,
         [('CARTE', 'hebo', 7.5), ('TACTIQUE / BONUS', 'hebo', 6.8)])
    for cx, lab, sub in ((x0 + 281, 'DÉ 1', 'ACTION'), (x0 + 337, 'DÉ 2', 'FINITION')):
        circle(page, cx, y0 + 182, 18, color=GREY, width=0.9, dashes=[3, 3])
        text_c(page, cx, y0 + 185, lab, size=7.5, font='hebo', color=GREY)
        text_c(page, cx, y0 + 212, sub, size=6, color=GREY)
    text_c(page, x0 + 309, y0 + 232, 'dé 1 = qualité', size=5.8, color=GREY)
    text_c(page, x0 + 309, y0 + 242, 'dé 2 = valeur du tir', size=5.8, color=GREY)
    # ---- jetons ----
    text_c(page, x0 + 448, y0 + 72, 'JETONS ACTIFS', size=8, font='hebo', color=GOLD)
    tokens = [(x0 + 398, 'MORAL /', 'FORME (0-5)'), (x0 + 448, 'BONUS', 'PROCHAIN TIR'),
              (x0 + 498, 'MALUS / BLESSURE', 'OU ROUGE')]
    for cx, l1, l2 in tokens:
        circle(page, cx, y0 + 106, 18, color=GOLD, width=0.9, dashes=[3, 3])
        text_c(page, cx, y0 + 134, l1, size=5.6, color=GREY)
        text_c(page, cx, y0 + 142, l2, size=5.6, color=GREY)
    slot(page, x0 + 374, y0 + 154, x0 + 522, y0 + 198, DARKGREY,
         [('AUTRES MODIFICATEURS', 'hebo', 6.5), ('stade en feu, penalty, VAR…', 'helv', 5.8),
          ('retirez le jeton après son effet', 'helv', 5.5)])
    text_c(page, x0 + 448, y0 + 214, 'Doubles : 2-2 blessure · 3-3 penalty', size=5.8, color=GREY)
    text_c(page, x0 + 448, y0 + 224, '4-4 VAR · 5-5 stade en feu · 6-6 but !', size=5.8, color=GREY)
    text_c(page, x0 + 448, y0 + 236, 'Moral : vic. +1 / déf. -1 (0 à 5)', size=5.8, color=GREY)
    # ---- piste de résultat ----
    text(page, x0 + 530, y0 + 74, 'PISTE DE RÉSULTAT DU TIR', size=7.5, font='hebo', color=GOLD)
    pills = [('< 5', 'RATÉ', C('7f8c8d')), ('5-6', 'REPOUSSÉ', ORANGE),
             ('7-8', 'ARRÊTÉ', BLUE), ('9-10', 'BUT !', GREEN), ('11+', 'SPÉCTACULAIRE!', RED)]
    px = x0 + 530
    for val, lab, col in pills:
        rect(page, px, y0 + 80, px + 48, y0 + 102, fill=col)
        text_c(page, px + 24, y0 + 90, val, size=7, font='hebo', color=WHITE)
        text_c(page, px + 24, y0 + 99, lab, size=4.8 if len(lab) > 8 else 5.6, font='hebo', color=WHITE)
        px += 50.5
    # ---- tableau de score ----
    tx0, ty0 = x0 + 530, y0 + 110
    cols = [58, 50, 142]
    headers = ['SÉQUENCE', 'TOTAL', 'RÉSULTAT (but ?)']
    cx = tx0
    for cw, hd in zip(cols, headers):
        rect(page, cx, ty0, cx + cw, ty0 + 14, color=GOLD, fill=GOLD, width=0.5)
        text_c(page, cx + cw / 2, ty0 + 10, hd, size=6.5, font='hebo', color=BLACK)
        cx += cw
    for i, sq in enumerate(SEQS):
        ry = ty0 + 14 + i * 14
        rect(page, tx0, ry, tx0 + cols[0], ry + 14, color=GOLD, fill=C('141414'), width=0.5)
        text_c(page, tx0 + cols[0] / 2, ry + 10, sq, size=6.5, color=WHITE)
        cx = tx0 + cols[0]
        for cw in cols[1:]:
            rect(page, cx, ry, cx + cw, ry + 14, color=GOLD, fill=PITCH, width=0.5)
            cx += cw
    text(page, x0 + 530, y0 + 226, 'SCORE FINAL (buts) :', size=8.5, font='hebo', color=WHITE)
    line(page, x0 + 648, y0 + 227, x0 + 706, y0 + 227, color=GREY, width=0.6)
    text(page, x0 + 716, y0 + 226, 'Moral : ___', size=7.5, color=WHITE)

# ---------- pages ----------
A4 = (595, 842)
A4L = (842, 595)
TOTAL = 7

def header(page, title, subtitle, pageno, landscape=False):
    W = A4L[0] if landscape else A4[0]
    rect(page, 36, 26, W - 36, 72 if not landscape else 52, color=GOLD,
         fill=C('111111'), width=1)
    text(page, 50, 50 if not landscape else 45, title, size=14 if not landscape else 12.5,
         font='hebo', color=WHITE)
    if not landscape:
        text(page, 50, 65, subtitle, size=7.5, color=C('c8c8c8'))
    rect(page, W - 120, 34 if landscape else 38, W - 50, 48 if landscape else 60, fill=ORANGE)
    text_c(page, W - 85, 45 if landscape else 53, f'PAGE {pageno} / {TOTAL}', size=8,
           font='hebo', color=BLACK)

def footer(page, pageno, landscape=False):
    W, H = (A4L if landscape else A4)
    if landscape:
        text(page, 24, H - 5, 'Football Dice – Extension : plateaux stade '
                             '(A4 paysage, échelle 100 % / taille réelle)', size=6.5,
             color=C('555555'))
    else:
        line(page, 36, H - 34, W - 36, H - 34, color=C('cccccc'), width=0.5)
        text(page, 36, H - 20, 'Football Dice – Extension : cartes clubs 3 & plateaux stade '
                             '(A4, échelle 100 % / taille réelle)', size=7, color=C('555555'))
        text_r(page, W - 36, H - 20, f'Page {pageno} of {TOTAL}', size=7, color=C('555555'))

def card_page(doc, teams, pageno, part):
    page = doc.new_page(width=A4[0], height=A4[1])
    header(page, f'CARTES CLUBS 3 — NOUVEAUX CLUBS ({part}/2)',
           'Imprimer sur papier 160-200 g · Découper sur les pointillés', pageno)
    text_c(page, A4[0] / 2, 112, 'FOOTBALL DICE', size=20, font='hebo', color=BLACK)
    football(page, A4[0] / 2 - 118, 126, 7, ORANGE)
    text_c(page, A4[0] / 2, 130, 'C A R T E S   C L U B S   3', size=10, color=C('555555'))
    football(page, A4[0] / 2 + 118, 126, 7, ORANGE)
    cw, ch, gx, gy = 230, 160, 24, 26
    rows = 3 if len(teams) > 4 else 2
    y_start = 150 if rows == 3 else 270
    x_start = (A4[0] - (2 * cw + gx)) / 2
    for i, team in enumerate(teams):
        r, c = divmod(i, 2)
        x0 = x_start + c * (cw + gx)
        y0 = y_start + r * (ch + gy)
        rect(page, x0 - 5, y0 - 5, x0 + cw + 5, y0 + ch + 5, color=GREY, width=0.6, dashes=[4, 3])
        draw_card(page, x0, y0, team)
    footer(page, pageno)

def board_page(doc, teams, pageno):
    page = doc.new_page(width=A4L[0], height=A4L[1])
    header(page, 'PLATEAUX STADE — FICHES SCORE PAR ÉQUIPE', '', pageno, landscape=True)
    bh, gap = 256, 12
    y1 = 58
    for i, team in enumerate(teams):
        draw_board(page, 24, y1 + i * (bh + gap), team)
    footer(page, pageno, landscape=True)

def main():
    doc = pymupdf.open()
    card_page(doc, TEAMS[0:6], 1, 1)
    card_page(doc, TEAMS[6:9] + [BLANK_CARD], 2, 2)
    pairs = [(TEAMS[0], TEAMS[1]), (TEAMS[2], TEAMS[3]), (TEAMS[4], TEAMS[5]),
             (TEAMS[6], TEAMS[7]), (TEAMS[8], BLANK_BOARD)]
    for i, pair in enumerate(pairs):
        board_page(doc, list(pair), 3 + i)
    out = '/workspace/Football_Dice_Extension.pdf'
    doc.save(out, deflate=True)
    print('saved', out, len(doc), 'pages')

main()
