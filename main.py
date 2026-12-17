# Deny Everything -- the cat on the keyboard, caught mid-crime.
# Draft notes (the sketch I am committing to, before any pixels):
# 1. One glance must tell it: a fat orange cat is sitting ON a
#    huge keyboard that fills the whole bottom of the frame.
# 2. The cat looks straight at us, caught, with enormous round
#    innocent eyes glancing sideways and ears tipped back.
# 3. One front paw stays planted on the keys, pressing ENTER,
#    because denial works best while the crime continues.
# 4. The other paw is raised in a shrug, palm out, the classic
#    "who, me?" gesture that needs no caption to read.
# 5. A speech bubble says WHO, ME? I DIDN'T TYPE THAT. while
#    the paw underneath is visibly still typing the evidence.
# 6. Behind the cat a big glowing monitor shows rows of pure
#    gibberish -- asdfghjkl, qwertyuiop, semicolons marching.
# 7. The twist: the gibberish ends in a sent message to the
#    boss, stamped SENT in red, so the stakes land instantly.
# 8. A few loose keycaps pop into the air around the cat's
#    bottom, selling the weight squashing the keyboard flat.
# 9. The tail curls round the side and its tip also rests on
#    a key, a second culprit the face pretends not to know.
# 10. Thick dark outlines on cat, keyboard and monitor keep
#     every shape crisp when the judge shrinks it small.
# 11. Night-desk palette: deep teal room, warm desk, pale
#     screen glow on the cat's face, orange fur as the hero.
# 12. Tabby stripes, pink nose, white muzzle and belly, and
#     blush cheeks keep the culprit lovable, not villainous.
# 13. Whiskers splay wide and the tiny mouth is a small "o",
#     frozen mid-denial rather than smiling or hissing.
# 14. A spilled coffee mug and a mouse dangling by its cord
#     add desk chaos without stealing the central gag.
# 15. Everything is hand-drawn on a raw RGB buffer with pure
#     stdlib only; PNG chunks are assembled at the very end.
# 16. The keyboard is drawn in slight perspective, rows of
#     chunky keycaps with letters, so "on the keyboard" is
#     unmistakable even at thumbnail size.
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

INK = (38, 30, 46)
WALL = (27, 58, 74)
WALL_L = (38, 78, 96)
DESK = (122, 78, 48)
DESK_D = (94, 58, 34)
SCREEN = (214, 240, 244)
SCREEN_D = (168, 214, 224)
MONITOR = (30, 34, 48)
KEY = (238, 236, 230)
KEY_D = (198, 196, 192)
KEY_RED = (226, 72, 62)
KEY_TEAL = (64, 168, 160)
KB_BODY = (52, 56, 76)
FUR = (244, 150, 52)
FUR_D = (214, 108, 32)
FUR_L = (252, 190, 110)
CREAM = (255, 244, 222)
PINK = (248, 150, 160)
PINK_D = (226, 104, 122)
WHITE = (255, 252, 246)
RED = (214, 48, 44)
YELLOW = (255, 210, 84)
GREEN = (92, 190, 110)
BROWN = (110, 66, 38)
GREY = (150, 158, 170)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        x0, x1 = max(0, int(cx - dx)), min(W, int(cx + dx) + 1)
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def line(x0, y0, x1, y1, c, w=6):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(steps + 1):
        t = s / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def polyline(pts, c, w=6, close=False):
    seq = list(pts) + ([pts[0]] if close else [])
    for a, b in zip(seq, seq[1:]):
        line(a[0], a[1], b[0], b[1], c, w)


def polygon(pts, c):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            rect(a, y, b + 1, y + 1, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        disc(cx, cy, r, c)


def outline_ellipse(cx, cy, rx, ry, c, w=7):
    steps = 90
    pts = [(cx + rx * math.cos(2 * math.pi * i / steps),
            cy + ry * math.sin(2 * math.pi * i / steps))
           for i in range(steps)]
    polyline(pts, c, w, close=True)


FONT = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"],
    "F": ["###", "#..", "##.", "#..", "#.."],
    "G": [".##", "#..", "#.#", "#.#", ".#."],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "#.#", ".#."],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
    "O": [".#.", "#.#", "#.#", "#.#", ".#."],
    "P": ["##.", "#.#", "##.", "#..", "#.."],
    "Q": [".#.", "#.#", "#.#", "##.", ".##"],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": [".##", "#..", ".#.", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", ".#.#."],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", ".#.", "#..", "###"],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "!": [".#.", ".#.", ".#.", "...", ".#."],
    "?": ["##.", "..#", ".#.", "...", ".#."],
    ".": ["...", "...", "...", "...", ".#."],
    ",": ["...", "...", "...", ".#.", "#.."],
    "'": [".#.", ".#.", "...", "...", "..."],
    ";": ["...", ".#.", "...", ".#.", "#.."],
    ":": ["...", ".#.", "...", ".#.", "..."],
    "-": ["...", "...", "###", "...", "..."],
    ">": ["#..", ".#.", "..#", ".#.", "#.."],
    " ": ["...", "...", "...", "...", "..."],
}


def text(x, y, s, c, scale=4):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale, y + (gy + 1) * scale, c)
        cx += (len(glyph[0]) + 1) * scale
    return cx


# ---------- room ----------
rect(0, 0, W, H, WALL)
for i in range(9):
    rect(0, i * 90, W, i * 90 + 44, WALL_L if i % 2 else WALL)
# hanging lamp glow, top-left
line(120, 0, 120, 92, INK, 7)
polygon([(66, 150), (174, 150), (146, 92), (94, 92)], YELLOW)
polyline([(66, 150), (174, 150), (146, 92), (94, 92)], INK, 7, close=True)
disc(120, 158, 20, (255, 238, 170))
for ang in (0.5, 0.9, 1.3, 1.7, 2.1):
    line(120 + 34 * math.cos(ang), 158 + 34 * math.sin(ang),
         120 + 58 * math.cos(ang), 158 + 58 * math.sin(ang), YELLOW, 6)
# picture frame on wall, right
rrect(842, 66, 986, 196, 10, BROWN)
rrect(858, 82, 970, 180, 8, CREAM)
disc(914, 122, 26, FUR)
polygon([(892, 108), (884, 78), (908, 96)], FUR)
polygon([(936, 108), (944, 78), (920, 96)], FUR)
disc(904, 120, 5, INK)
disc(924, 120, 5, INK)
line(906, 140, 922, 140, PINK_D, 5)

# ---------- monitor with gibberish ----------
rrect(96, 196, 928, 618, 26, MONITOR)
rrect(126, 226, 898, 560, 14, SCREEN)
rect(126, 226, 898, 284, SCREEN_D)
for i, c in enumerate((RED, YELLOW, GREEN)):
    disc(162 + i * 44, 255, 14, c)
text(678, 244, "MAIL: BOSS", INK, 5)
text(150, 300, "DEAR BOSS,", (70, 90, 110), 5)
gibberish = [
    ("ASDFGHJKL;;;;", INK),
    ("QWERTYUIOP123", (70, 90, 110)),
    ("ZXCVBNM,,,,,,", INK),
    ("ASDF ASDF ASDF", (70, 90, 110)),
    (";;;;;;;;;;;;;", INK),
]
for i, (row_text, c) in enumerate(gibberish):
    text(150, 344 + i * 42, row_text, c, 6)
# the fatal line the paw is about to send
rrect(656, 452, 888, 544, 12, (255, 226, 214))
text(668, 468, "I QUIT!!!", RED, 6)
text(690, 512, "MEOW MEOW", RED, 4)
# red SENT stamp, tilted feel via offset double border
for off in (0, 7):
    polyline([(668 + off, 300 + off), (884 - off, 286 + off),
              (890 - off, 356 - off), (674 + off, 370 - off)],
             RED, 6, close=True)
text(692, 308, "SENT!", RED, 8)
disc(512, 590, 9, GREEN)
rect(472, 618, 552, 668, MONITOR)
rect(386, 662, 638, 688, MONITOR)

# ---------- desk ----------
rect(0, 688, W, H, DESK)
rect(0, 688, W, 712, DESK_D)
for i in range(6):
    line(0, 748 + i * 48, W, 736 + i * 48, DESK_D, 4)
# spilled coffee, left
ellipse(118, 880, 96, 30, BROWN)
ellipse(150, 866, 58, 20, (140, 88, 50))
polygon([(52, 796), (128, 796), (112, 862), (66, 862)], KEY_TEAL)
polyline([(52, 796), (128, 796), (112, 862), (66, 862)], INK, 6, close=True)
ellipse(90, 796, 38, 12, BROWN)
outline_ellipse(90, 796, 38, 12, INK, 5)
# dangling mouse, right
polyline([(928, 700), (962, 770), (940, 836)], INK, 6)
ellipse(936, 884, 44, 58, GREY)
outline_ellipse(936, 884, 44, 58, INK, 6)
line(936, 832, 936, 884, INK, 5)
rrect(924, 846, 948, 876, 8, RED)

# ---------- keyboard (cat sits on this) ----------
polygon([(70, 742), (954, 742), (1004, 1006), (20, 1006)], KB_BODY)
polyline([(70, 742), (954, 742), (1004, 1006), (20, 1006)], INK, 9, close=True)
key_rows = [
    ("QWERTYUIOP", 766, 86),
    ("ASDFGHJKL;", 842, 92),
    ("ZXCVBNM,.", 918, 98),
]
for letters, ky, kw in key_rows:
    x = 512 - len(letters) * kw // 2
    for j, ch in enumerate(letters):
        kx = x + j * kw
        pressed = ch in "ASDFGHJKL"
        drop = 10 if pressed else 0
        rrect(kx + 4, ky + drop, kx + kw - 6, ky + 62 + drop, 12,
              KEY_D if pressed else KEY)
        text(kx + kw // 2 - 12, ky + 16 + drop, ch, INK, 6)
# big ENTER key, bottom right, under the guilty paw
rrect(742, 918, 962, 992, 14, KEY_RED)
text(806, 942, "ENTER", WHITE, 6)
# spacebar, bottom centre, squashed by the cat
rrect(300, 952, 700, 1000, 14, KEY_D)
text(438, 966, "SPACE", INK, 6)


# ---------- tail: second culprit on a key ----------
tail_pts = [(250, 856), (150, 902), (120, 962), (210, 992), (330, 978)]
polyline(tail_pts, INK, 62)
polyline(tail_pts, FUR, 46)
for tx, ty in ((168, 918), (150, 962), (226, 986)):
    line(tx - 14, ty - 20, tx + 16, ty + 18, FUR_D, 13)
ellipse(348, 974, 44, 26, FUR_L)
outline_ellipse(348, 974, 44, 26, INK, 6)

# ---------- body squashing the keyboard ----------
ellipse(470, 724, 268, 208, FUR)
outline_ellipse(470, 724, 268, 208, INK, 9)
ellipse(470, 776, 158, 138, CREAM)
# tabby stripes on the flanks
for sx, sy, flip in ((252, 660, 1), (238, 736, 1), (688, 660, -1),
                     (702, 736, -1), (286, 812, 1), (654, 812, -1)):
    line(sx, sy, sx + 58 * flip, sy + 26, FUR_D, 16)
# hind feet planted wide on the keys
for fx in (252, 688):
    ellipse(fx, 916, 88, 46, FUR)
    outline_ellipse(fx, 916, 88, 46, INK, 8)
    ellipse(fx, 928, 52, 28, CREAM)
    for toe in (-34, 0, 34):
        line(fx + toe, 900, fx + toe, 928, INK, 6)

# ---------- raised paw: the shrug of denial ----------
line(282, 668, 176, 540, INK, 96)
line(282, 668, 176, 540, FUR, 78)
disc(164, 518, 62, FUR)
outline_ellipse(164, 518, 62, 62, INK, 8)
ellipse(164, 532, 34, 28, PINK)
for tx, ty in ((126, 492), (164, 478), (202, 492)):
    disc(tx, ty, 15, PINK)
    outline_ellipse(tx, ty, 15, 15, INK, 4)
# little motion arcs by the waving paw
for r in (86, 116):
    pts = [(164 + r * math.cos(a), 518 + r * math.sin(a))
           for a in [math.radians(d) for d in range(150, 231, 10)]]
    polyline(pts, YELLOW, 8)

# ---------- planted paw: still pressing the keys ----------
line(646, 700, 716, 884, INK, 98)
line(646, 700, 716, 884, FUR, 80)
ellipse(726, 912, 76, 52, FUR)
outline_ellipse(726, 912, 76, 52, INK, 8)
for toe in (-40, -13, 14, 41):
    line(726 + toe, 884, 726 + toe, 918, INK, 6)
    disc(726 + toe, 944, 13, PINK)
# impact star where paw meets key
for ang in (0.2, 0.9, 1.6, 2.3, 3.0, 3.7, 4.4, 5.1, 5.8):
    line(726 + 84 * math.cos(ang), 918 + 56 * math.sin(ang),
         726 + 118 * math.cos(ang), 918 + 82 * math.sin(ang), YELLOW, 9)

# ---------- flying keycaps ----------
for kx, ky, ch, tilt in ((96, 690, "A", -18), (858, 668, "S", 14),
                          (916, 772, "D", -10), (64, 586, "F", 16)):
    rrect(kx - 34, ky - 30, kx + 34, ky + 30, 12, KEY)
    polyline([(kx - 34, ky - 30), (kx + 34, ky - 30),
              (kx + 34, ky + 30), (kx - 34, ky + 30)], INK, 6, close=True)
    text(kx - 12, ky - 15, ch, INK, 6)

# ---------- head: caught, denying everything ----------
# ears tipped back in alarm
polygon([(318, 330), (238, 196), (420, 252)], FUR)
polyline([(318, 330), (238, 196), (420, 252)], INK, 9, close=True)
polygon([(322, 306), (276, 232), (388, 262)], PINK)
polygon([(612, 330), (692, 196), (510, 252)], FUR)
polyline([(612, 330), (692, 196), (510, 252)], INK, 9, close=True)
polygon([(608, 306), (654, 232), (542, 262)], PINK)
disc(465, 452, 196, FUR)
outline_ellipse(465, 452, 196, 196, INK, 10)
# forehead stripes
for sx in (405, 465, 525):
    line(sx, 272, sx, 330, FUR_D, 17)
line(292, 420, 348, 438, FUR_D, 15)
line(638, 420, 582, 438, FUR_D, 15)
# cream muzzle
ellipse(465, 548, 118, 82, CREAM)
# enormous innocent eyes, glancing at the SENT stamp
for ex in (384, 546):
    ellipse(ex, 448, 56, 68, WHITE)
    outline_ellipse(ex, 448, 56, 68, INK, 8)
    disc(ex + 22, 428, 27, INK)
    disc(ex + 32, 416, 10, WHITE)
    disc(ex + 12, 442, 6, WHITE)
# raised worried brows
polyline([(330, 362), (384, 338), (438, 356)], INK, 11)
polyline([(492, 356), (546, 338), (600, 362)], INK, 11)
# sweat drop of the truly innocent, clear of the stamp
polygon([(622, 300), (600, 350), (644, 350)], (120, 200, 240))
disc(622, 352, 22, (120, 200, 240))
outline_ellipse(622, 352, 22, 22, INK, 5)
disc(614, 345, 7, WHITE)
# nose, tiny "o" mouth, blush, whiskers
polygon([(440, 520), (490, 520), (465, 548)], PINK_D)
polyline([(440, 520), (490, 520), (465, 548)], INK, 5, close=True)
ellipse(465, 584, 20, 26, (146, 62, 58))
outline_ellipse(465, 584, 20, 26, INK, 6)
ellipse(322, 536, 40, 24, PINK)
ellipse(608, 536, 40, 24, PINK)
for wy, tilt in ((516, -22), (544, 0), (572, 22)):
    line(356, wy, 216, wy + tilt, INK, 6)
    line(574, wy, 714, wy + tilt, INK, 6)


# ---------- speech bubble: the denial ----------
polygon([(330, 188), (416, 188), (356, 286)], WHITE)
line(330, 188, 356, 286, INK, 7)
line(416, 188, 356, 286, INK, 7)
rrect(34, 26, 540, 196, 34, WHITE)
polyline([(68, 26), (506, 26)], INK, 8)
polyline([(68, 196), (330, 196)], INK, 8)
polyline([(416, 196), (506, 196)], INK, 8)
line(34, 60, 34, 162, INK, 8)
line(540, 60, 540, 162, INK, 8)
for cx, cy, a0 in ((68, 60, 180), (506, 60, 270),
                   (506, 162, 0), (68, 162, 90)):
    pts = [(cx + 34 * math.cos(math.radians(a0 + d)),
            cy + 34 * math.sin(math.radians(a0 + d)))
           for d in range(0, 91, 10)]
    polyline(pts, INK, 8)
text(78, 48, "WHO, ME?", INK, 10)
text(80, 112, "I DIDN'T TYPE", RED, 7)
text(80, 152, "THAT!", RED, 7)
text(330, 152, "...", INK, 7)

# ---------- write the PNG, stdlib only ----------
def chunk(kind, data):
    body = kind + data
    return (struct.pack(">I", len(data)) + body +
            struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
               for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
try:
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
except OSError:
    path = "entry.png"
    with open(path, "wb") as fh:
        fh.write(png)
print(f"wrote {path} {len(png)} bytes {W}x{H}")
