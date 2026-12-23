"""Standalone 320x200 pixel-art 1990s child's bedroom renderer (4x nearest-neighbour PNG)."""
import math
import os
import random
import struct
import zlib

W, H, SCALE = 320, 200, 4

# Palette: warm honey-wood & apricot-cream dominant, twilight navy-teal & sunset orange accents
C_VOID = (22, 18, 34)
C_CAP_OUT, C_CAP_MID, C_CAP_HI = (32, 24, 48), (60, 48, 78), (88, 72, 106)
WALL = ((226, 198, 168), (202, 170, 144), (168, 136, 124), (118, 92, 102))
FLOOR = ((196, 148, 102), (174, 126, 88), (146, 100, 76), (104, 68, 66))
WOOD = ((188, 130, 82), (148, 94, 62), (108, 64, 54), (68, 40, 48))
WOOD_LT = ((216, 164, 106), (182, 126, 78), (138, 88, 62), (86, 52, 54))
NAVY = ((94, 126, 176), (56, 82, 136), (38, 54, 100), (26, 34, 68))
CHEST = ((116, 156, 180), (78, 116, 146), (50, 78, 114), (32, 48, 76))
BRASS = ((246, 216, 126), (204, 158, 76), (148, 102, 54), (92, 60, 44))
TV_COL = ((108, 102, 124), (74, 70, 92), (50, 46, 68), (30, 26, 48))
HOODIE = ((248, 164, 76), (222, 116, 48), (172, 74, 46), (104, 44, 46))
HAIR = ((146, 94, 64), (108, 64, 48), (74, 42, 42), (48, 28, 36))
SKIN = ((240, 196, 158), (212, 160, 126), (168, 116, 94))
CREAM = ((244, 232, 206), (218, 198, 170), (178, 154, 136), (124, 100, 98))
RUG_RED = ((208, 112, 86), (174, 84, 72), (134, 60, 64), (86, 40, 54))
CURTAIN = ((102, 148, 162), (70, 112, 132), (48, 78, 104), (32, 50, 76))

canvas = [[C_VOID for _ in range(W)] for _ in range(H)]


def clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def px(x, y, col):
    ix, iy = int(x), int(y)
    if 0 <= ix < W and 0 <= iy < H:
        canvas[iy][ix] = col


def rect(x, y, w, h, col):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x + w)), min(H, int(y + h))
    for yy in range(y0, y1):
        row = canvas[yy]
        for xx in range(x0, x1):
            row[xx] = col


def box(x, y, w, h, fill, outline):
    rect(x, y, w, h, outline)
    if w > 2 and h > 2:
        rect(x + 1, y + 1, w - 2, h - 2, fill)


def shade(x, y, factor, tint, mix=0.25):
    ix, iy = int(x), int(y)
    if 0 <= ix < W and 0 <= iy < H:
        r, g, b = canvas[iy][ix]
        tr, tg, tb = tint
        im = 1.0 - mix
        canvas[iy][ix] = (
            clamp(r * factor * im + tr * mix),
            clamp(g * factor * im + tg * mix),
            clamp(b * factor * im + tb * mix),
        )


def shadow_rect(x, y, w, h, strength=0.66):
    for yy in range(int(y), int(y + h)):
        for xx in range(int(x), int(x + w)):
            shade(xx, yy, strength, (36, 26, 72), 0.24)


def in_floor(x, y):
    return (
        (104 <= x <= 215 and 84 <= y <= 91)
        or (24 <= x <= 295 and 92 <= y <= 165)
        or (46 <= x <= 273 and 166 <= y <= 183)
    )


def in_room(x, y):
    return (
        (104 <= x <= 215 and 10 <= y <= 91)
        or ((24 <= x <= 103 or 216 <= x <= 295) and 18 <= y <= 91)
        or in_floor(x, y)
        or (138 <= x <= 181 and 184 <= y <= 199)
    )


def draw_room_shell():
    rng = random.Random(1994)
    # Back walls: recessed central TV alcove (y=10..83) + left/right wings (y=18..91)
    for rx, ry, rw in ((104, 10, 112), (24, 18, 80), (216, 18, 80)):
        rect(rx, ry, rw, 74, WALL[1])
        rect(rx, ry, rw, 3, WALL[2])
        rect(rx, ry + 69, rw, 5, WOOD[2])
        rect(rx, ry + 69, rw, 1, WOOD[1])
    for x in range(26, 294, 8):
        if 104 <= x <= 215:
            rect(x, 13, 2, 66, WALL[0])
        elif x <= 101 or x >= 218:
            rect(x, 21, 2, 66, WALL[0])
    for rx, ry, rw in ((104, 10, 3), (213, 10, 3), (24, 18, 2), (294, 18, 2)):
        rect(rx, ry, rw, 74, WALL[2])

    # Warm oak plank floor with clustered grain
    for y in range(84, 184):
        col = FLOOR[2] if (y % 8 == 0) else (FLOOR[1] if (y // 8) % 2 == 0 else FLOOR[0])
        for x in range(24, 296):
            if in_floor(x, y):
                px(x, y, col)
    for row_i, y in enumerate(range(84, 180, 8)):
        for x in range(24 + (row_i * 23) % 44, 294, 44):
            for dy in range(8):
                if in_floor(x, y + dy):
                    px(x, y + dy, FLOOR[2])
    for _ in range(36):
        gx, gy = rng.randint(28, 288), rng.randint(94, 178)
        if in_floor(gx, gy) and in_floor(gx + 5, gy):
            rect(gx, gy, rng.randint(3, 6), 1, FLOOR[2])
    for sx, sy, sw, sh in ((104, 84, 112, 3), (24, 92, 80, 3), (216, 92, 80, 3), (24, 92, 3, 74), (293, 92, 3, 74)):
        shadow_rect(sx, sy, sw, sh, 0.78)

    # Bottom-centre door gap (x=138..181) with threshold and dim hall strip
    rect(138, 184, 44, 16, FLOOR[2])
    rect(138, 184, 44, 4, WOOD[1])
    rect(138, 184, 44, 1, WOOD[0])
    rect(138, 188, 44, 1, WOOD[3])
    for y in range(190, 200):
        for x in range(138, 182):
            shade(x, y, 0.86 - (y - 190) * 0.035, (26, 20, 44), 0.30)

    # Thick beveled wall caps around alcove + cut bottom corners
    cap_rects = [
        (97, 3, 126, 7), (97, 10, 7, 8), (216, 10, 7, 8),
        (17, 11, 87, 7), (216, 11, 87, 7), (17, 18, 7, 155), (296, 18, 7, 155),
        (17, 166, 29, 7), (39, 166, 7, 25), (274, 166, 29, 7), (274, 166, 7, 25),
        (39, 184, 99, 7), (182, 184, 99, 7),
    ]
    for cx, cy, cw, ch in cap_rects:
        rect(cx, cy, cw, ch, C_CAP_MID)
    for y in range(2, 193):
        for x in range(16, 304):
            if canvas[y][x] == C_CAP_MID:
                near_void = any(
                    not (0 <= x + dx < W and 0 <= y + dy < H) or canvas[y + dy][x + dx] == C_VOID
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                near_room = any(in_room(x + dx, y + dy) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if near_void:
                    px(x, y, C_CAP_OUT)
                elif near_room:
                    px(x, y, C_CAP_HI)
    rect(136, 184, 2, 7, WOOD[2])
    rect(182, 184, 2, 7, WOOD[2])


def draw_wall_drawings():
    # Pinned child's drawings (house, rocket, rainbow, tree — no text/insects/skulls)
    box(110, 22, 15, 13, CREAM[0], WALL[3])
    rect(113, 28, 7, 5, RUG_RED[1])
    for i in range(4):
        rect(112 + i, 27 - i, 9 - i * 2, 1, NAVY[1])
    rect(115, 30, 2, 3, WOOD[1])
    rect(120, 24, 3, 3, BRASS[0])
    px(117, 23, RUG_RED[0])

    box(194, 24, 14, 14, NAVY[2], WALL[3])
    rect(199, 27, 4, 7, CREAM[0])
    for rx, ry, c in ((200, 26, RUG_RED[0]), (201, 26, RUG_RED[0]), (198, 33, RUG_RED[0]),
                      (203, 33, RUG_RED[0]), (200, 35, HOODIE[0]), (201, 35, BRASS[0]),
                      (196, 27, BRASS[0]), (205, 30, BRASS[0]), (201, 25, BRASS[0])):
        px(rx, ry, c)

    box(264, 32, 16, 12, CREAM[0], WALL[3])
    for i, col in enumerate((RUG_RED[0], HOODIE[0], BRASS[0], CURTAIN[0])):
        rect(266 + i, 35 + i, 12 - i * 2, 1, col)
    rect(266, 39, 12, 3, CREAM[1])
    px(272, 33, CURTAIN[0])

    box(282, 42, 10, 12, CREAM[1], WALL[3])
    rect(283, 49, 8, 4, (112, 148, 86))
    rect(286, 47, 2, 4, WOOD[1])
    rect(285, 44, 4, 3, (82, 128, 76))
    px(287, 43, RUG_RED[0])


def draw_windows():
    sky_bands = [(108, 76, 126), (146, 86, 122), (192, 108, 104),
                 (230, 138, 92), (248, 174, 96), (252, 206, 126)]
    for wx in (65, 219):
        wy, ww, wh = 26, 36, 40
        shadow_rect(wx + 1, wy + wh + 2, ww - 2, 3, 0.78)
        box(wx, wy, ww, wh, WOOD_LT[1], WOOD[3])
        gx, gy, gw, gh = wx + 3, wy + 3, ww - 6, wh - 6
        for dy in range(gh):
            rect(gx, gy + dy, gw, 1, sky_bands[min(5, (dy * 6) // gh)])
        rect(gx, gy + gh - 7, gw, 7, (62, 46, 78))
        rect(gx + 3, gy + gh - 11, 8, 5, (74, 54, 88))
        rect(gx + 16, gy + gh - 13, 10, 7, (62, 46, 78))
        px(gx + 20, gy + gh - 9, BRASS[0])
        rect(gx + gw // 2 - 1, gy, 2, gh, WOOD_LT[2])
        rect(gx, gy + gh // 2 - 1, gw, 2, WOOD_LT[2])
        for i in range(6):
            px(gx + 4 + i, gy + 10 - i, (254, 224, 178))
        rect(wx - 4, wy - 2, ww + 8, 2, WOOD[2])
        px(wx - 4, wy - 2, BRASS[0])
        px(wx + ww + 3, wy - 2, BRASS[0])
        for side in (0, 1):
            for dy in range(wh + 4):
                cw = 8 - (2 if 18 <= dy <= 24 else (1 if 15 <= dy <= 27 else 0))
                cx = (wx - 3) if side == 0 else (wx + ww + 3 - cw)
                rect(cx, wy - 1 + dy, cw, 1, CURTAIN[1])
                px(cx, wy - 1 + dy, CURTAIN[3])
                px(cx + cw - 1, wy - 1 + dy, CURTAIN[3])
                if cw >= 5:
                    px(cx + 2, wy - 1 + dy, CURTAIN[0])
                    px(cx + cw - 2, wy - 1 + dy, CURTAIN[2])
            rect((wx - 3) if side == 0 else (wx + ww - 3), wy + 21, 6, 2, BRASS[1])
        box(wx - 2, wy + wh - 2, ww + 4, 4, WOOD_LT[0], WOOD[3])


def draw_wall_cabinet():
    x, y, w, h = 132, 14, 56, 22
    shadow_rect(x + 2, y + h, w - 2, 3, 0.74)
    box(x, y, w, h, WOOD[1], WOOD[3])
    rect(x + 1, y + 1, w - 2, 3, WOOD[0])
    rect(x + 1, y + 4, w - 2, 1, WOOD[2])
    rect(x + 3, y + 6, w - 6, h - 9, (64, 62, 82))
    rect(x + 3, y + 13, w - 6, 2, WOOD[2])
    items = [
        (6, 8, 3, 5, RUG_RED[0]), (10, 9, 3, 4, BRASS[0]), (14, 8, 3, 5, CURTAIN[0]),
        (24, 8, 5, 5, CURTAIN[1]), (37, 8, 4, 5, BRASS[0]), (44, 9, 4, 4, CREAM[0]),
        (7, 15, 6, 4, HOODIE[1]), (18, 15, 5, 4, CREAM[1]),
        (33, 15, 7, 4, NAVY[0]), (44, 16, 5, 3, RUG_RED[1]),
    ]
    for ix, iy, iw, ih, col in items:
        rect(x + ix, y + iy, iw, ih, col)
    rect(x + w // 2 - 1, y + 5, 2, h - 7, WOOD[2])
    px(x + w // 2 - 3, y + 13, BRASS[0])
    px(x + w // 2 + 2, y + 13, BRASS[0])
    for dx in (6, 32):
        for i in range(6):
            shade(x + dx + i, y + 12 - i, 1.35, (216, 236, 250), 0.35)


def draw_tv_and_stand():
    # Low wide wooden stand (x=112..207, y=74..96)
    sx, sy, sw, sh = 112, 74, 96, 22
    shadow_rect(sx + 2, sy + sh, sw - 2, 4, 0.62)
    box(sx, sy, sw, sh, WOOD[1], WOOD[3])
    rect(sx + 1, sy + 1, sw - 2, 8, WOOD[0])
    rect(sx + 1, sy + 9, sw - 2, 1, WOOD[3])
    for dx in (3, sw - 27):
        box(sx + dx, sy + 11, 24, 9, WOOD[2], WOOD[3])
        rect(sx + dx + 10, sy + 15, 4, 2, BRASS[1])
    rect(sx + 30, sy + 11, 36, 9, (52, 40, 54))
    box(sx + 33, sy + 13, 22, 6, TV_COL[2], TV_COL[3])
    px(sx + 36, sy + 15, (112, 226, 148))
    rect(sx + 40, sy + 15, 10, 2, TV_COL[0])

    # Big CRT TV (48x40) at x=136..183, y=40..79
    tx, ty, tw, th = 136, 40, 48, 40
    shadow_rect(tx + 2, ty + th, tw - 4, 2, 0.68)
    for i in range(7):
        px(tx + 20 - i, ty - 1 - i, TV_COL[0])
        px(tx + 27 + i, ty - 1 - i, TV_COL[0])
    rect(tx + 21, ty - 2, 6, 2, TV_COL[1])
    box(tx, ty, tw, th, TV_COL[1], TV_COL[3])
    rect(tx + 1, ty + 1, tw - 2, 4, TV_COL[0])
    rect(tx + 2, ty + 5, tw - 4, 28, TV_COL[2])
    # Glowing CRT screen (16-bit landscape, no text/logos)
    scx, scy, scw, sch = tx + 4, ty + 7, 34, 24
    rect(scx, scy, scw, 12, (88, 168, 232))
    rect(scx + 4, scy + 3, 7, 3, (226, 244, 255))
    rect(scx + 21, scy + 5, 8, 3, (226, 244, 255))
    rect(scx, scy + 12, scw, 12, (74, 164, 110))
    rect(scx, scy + 16, scw, 8, (54, 128, 92))
    rect(scx + 13, scy + 9, 8, 7, (218, 206, 188))
    rect(scx + 13, scy + 8, 2, 2, RUG_RED[0])
    rect(scx + 19, scy + 8, 2, 2, RUG_RED[0])
    rect(scx + 16, scy + 13, 2, 3, (56, 44, 68))
    for yy in range(scy, scy + sch, 2):
        for xx in range(scx, scx + scw):
            shade(xx, yy, 0.92, (48, 96, 168), 0.14)
    for cx, cy in ((scx, scy), (scx + scw - 1, scy), (scx, scy + sch - 1), (scx + scw - 1, scy + sch - 1)):
        px(cx, cy, TV_COL[2])
    for dy in range(0, 14, 2):
        rect(tx + 40, ty + 9 + dy, 5, 1, TV_COL[3])
    px(tx + 41, ty + 26, (238, 88, 76))
    rect(tx + 40, ty + 29, 5, 2, TV_COL[0])
    rect(tx + 6, ty + 35, 36, 2, TV_COL[2])

    # Video cassettes stacked left of TV
    for i, tc in enumerate((RUG_RED[1], NAVY[1], BRASS[1], CURTAIN[1])):
        vx, vy = 115 + (i % 2), 76 - i * 3
        box(vx, vy, 17, 4, TV_COL[2], TV_COL[3])
        rect(vx + 3, vy + 1, 9, 2, tc)
        px(vx + 13, vy + 1, CREAM[0])

    # Game console right of TV + cord draping down
    gx, gy = 186, 71
    box(gx, gy, 18, 9, (194, 188, 198), TV_COL[3])
    rect(gx + 1, gy + 1, 16, 3, (224, 218, 226))
    rect(gx + 4, gy + 2, 10, 2, TV_COL[1])
    rect(gx + 6, gy + 1, 6, 2, NAVY[0])
    px(gx + 3, gy + 6, (238, 86, 76))
    rect(gx + 7, gy + 6, 3, 2, (118, 98, 168))
    rect(gx + 11, gy + 6, 3, 2, (118, 98, 168))
    for dy in range(28):
        px(192 - int(math.sin(dy * 0.16) * 5) - dy // 4, 80 + dy, TV_COL[3])


def draw_bookshelf():
    x, y, w, h = 26, 28, 34, 69
    shadow_rect(x + 2, y + h, w - 1, 4, 0.62)
    box(x, y, w, h, WOOD[1], WOOD[3])
    rect(x + 1, y + 1, w - 2, 5, WOOD[0])
    rect(x + 1, y + 6, w - 2, 1, WOOD[3])
    # Potted plant on top
    box(x + 19, y - 5, 8, 6, RUG_RED[1], WOOD[3])
    rect(x + 18, y - 5, 10, 2, RUG_RED[0])
    for lx, ly in ((21, -8), (23, -10), (25, -8), (22, -7), (24, -7)):
        rect(x + lx, y + ly, 3, 3, (88, 148, 92))
    px(x + 23, y - 9, (128, 184, 112))
    book_pal = (RUG_RED[0], NAVY[0], BRASS[1], CURTAIN[0], HOODIE[1], CREAM[1], (118, 152, 92))
    for s in range(4):
        sy = y + 8 + s * 14
        rect(x + 3, sy, w - 6, 12, (58, 40, 52))
        rect(x + 2, sy + 12, w - 4, 2, WOOD[0])
        bx = x + 4
        for bi in range(6):
            bw = 3 if (s + bi) % 3 else 4
            bh = 8 + ((s * 3 + bi * 5) % 4)
            if bx + bw > x + w - 4:
                break
            if s == 2 and bi == 4:
                rect(bx + 1, sy + 5, 6, 6, HOODIE[0])
                rect(bx + 2, sy + 6, 2, 2, BRASS[0])
                break
            rect(bx, sy + 12 - bh, bw, bh, book_pal[(s * 5 + bi * 2) % len(book_pal)])
            px(bx, sy + 12 - bh, WOOD[3])
            bx += bw + 1


def draw_desk_and_chair():
    x, y, w, h = 258, 72, 36, 30
    shadow_rect(x + 2, y + h - 2, w - 2, 5, 0.64)
    box(x + 1, y + 11, 4, 19, WOOD_LT[2], WOOD[3])
    box(x + w - 13, y + 11, 12, 19, WOOD_LT[1], WOOD[3])
    rect(x + w - 11, y + 14, 8, 5, WOOD_LT[2])
    rect(x + w - 11, y + 21, 8, 6, WOOD_LT[2])
    px(x + w - 7, y + 16, BRASS[0])
    px(x + w - 7, y + 23, BRASS[0])
    box(x, y, w, 12, WOOD_LT[0], WOOD[3])
    rect(x + 1, y + 9, w - 2, 2, WOOD_LT[1])
    box(x + 5, y + 2, 14, 7, CREAM[0], CREAM[3])
    rect(x + 11, y + 2, 1, 7, CREAM[2])
    rect(x + 7, y + 4, 3, 2, CURTAIN[0])
    rect(x + 14, y + 4, 3, 2, RUG_RED[0])
    box(x + 24, y + 1, 6, 6, CURTAIN[1], CURTAIN[3])
    for px_o, py_o, col in ((25, -1, BRASS[0]), (27, -2, RUG_RED[0]), (28, -1, HOODIE[0])):
        px(x + px_o, y + py_o, col)
    # Chair tucked slightly out in front
    cx, cy = 265, 91
    shadow_rect(cx + 1, cy + 20, 16, 4, 0.62)
    rect(cx + 2, cy + 12, 2, 10, WOOD[3])
    rect(cx + 13, cy + 12, 2, 10, WOOD[3])
    box(cx + 1, cy + 9, 15, 5, WOOD_LT[1], WOOD[3])
    rect(cx + 2, cy + 10, 13, 2, WOOD_LT[0])
    box(cx + 2, cy, 13, 10, WOOD_LT[0], WOOD[3])
    rect(cx + 4, cy + 3, 9, 4, WOOD_LT[1])


def draw_bed():
    x, y, w, h = 24, 104, 67, 35
    shadow_rect(x + 2, y + h, w - 1, 5, 0.60)
    box(x, y - 6, 8, h + 6, WOOD[1], WOOD[3])
    rect(x + 1, y - 5, 6, 4, WOOD[0])
    box(x + w - 6, y + 2, 6, h - 2, WOOD[1], WOOD[3])
    rect(x + w - 5, y + 3, 4, 3, WOOD[0])
    box(x + 6, y + h - 8, w - 11, 7, WOOD[2], WOOD[3])
    rect(x + 7, y + h - 7, w - 13, 2, WOOD[1])
    box(x + 7, y + 2, w - 12, h - 9, CREAM[1], NAVY[3])
    rect(x + 8, y + 3, 18, h - 13, CREAM[0])
    box(x + 9, y + 5, 13, 20, CREAM[0], CREAM[3])
    rect(x + 11, y + 7, 9, 15, (250, 240, 220))
    rect(x + 19, y + 7, 2, 16, CREAM[2])
    # Starry navy quilt
    qx, qy, qw, qh = x + 23, y + 2, w - 28, h - 8
    box(qx, qy, qw, qh, NAVY[1], NAVY[3])
    rect(qx + 1, qy + 1, qw - 2, 16, NAVY[0])
    rect(qx + 1, qy + 18, qw - 2, 2, NAVY[2])
    rect(qx + 1, qy + 20, qw - 2, qh - 22, NAVY[1])
    rect(qx - 2, qy + 2, 4, qh - 4, CREAM[0])
    rect(qx + 1, qy + 2, 1, qh - 4, CREAM[2])
    for sx, sy in ((30, 7), (41, 11), (52, 6), (35, 15), (48, 15), (32, 23), (44, 24), (55, 22)):
        px(x + sx, y + sy, BRASS[0])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(x + sx + dx, y + sy + dy, BRASS[1])
    # Teddy bear sitting by pillow
    bx, by = 34, 102
    shadow_rect(bx + 1, by + 13, 10, 2, 0.72)
    box(bx + 1, by, 4, 4, WOOD_LT[1], WOOD[3])
    box(bx + 7, by, 4, 4, WOOD_LT[1], WOOD[3])
    box(bx + 2, by + 2, 8, 7, WOOD_LT[0], WOOD[3])
    rect(bx + 4, by + 5, 4, 3, CREAM[1])
    for ex, ey in ((4, 4), (7, 4), (5, 6)):
        px(bx + ex, by + ey, WOOD[3])
    box(bx + 2, by + 8, 8, 6, WOOD_LT[1], WOOD[3])
    rect(bx + 4, by + 9, 4, 4, CREAM[1])
    box(bx, by + 9, 3, 4, WOOD_LT[0], WOOD[3])
    box(bx + 9, by + 9, 3, 4, WOOD_LT[0], WOOD[3])


def draw_nightstand_and_lamp():
    x, y, w, h = 25, 144, 20, 20
    shadow_rect(x + 2, y + h, w, 4, 0.62)
    box(x, y, w, h, WOOD[1], WOOD[3])
    rect(x + 1, y + 1, w - 2, 8, WOOD[0])
    rect(x + 1, y + 9, w - 2, 1, WOOD[3])
    rect(x + w - 5, y + 11, 4, 7, WOOD[2])
    px(x + w - 2, y + 14, BRASS[0])
    box(x + 13, y + 3, 5, 4, RUG_RED[0], WOOD[3])
    rect(x + 14, y + 4, 3, 2, CREAM[0])
    # Lamp on top of nightstand
    lx, ly = 28, 132
    box(lx + 4, ly + 11, 5, 6, CURTAIN[0], CURTAIN[3])
    rect(lx + 5, ly + 9, 3, 2, BRASS[1])
    for dy in range(9):
        shrink = (8 - dy) // 3
        sw = 13 - shrink * 2
        rect(lx + shrink, ly + dy, sw, 1, (254, 232, 166) if dy > 2 else (246, 206, 126))
        px(lx + shrink, ly + dy, (166, 114, 70))
        px(lx + shrink + sw - 1, ly + dy, (166, 114, 70))
    rect(lx + 2, ly, 9, 1, (166, 114, 70))
    rect(lx + 1, ly + 9, 11, 1, (255, 244, 198))


def draw_toy_chest():
    x, y, w, h = 270, 122, 24, 36
    shadow_rect(x - 3, y + 4, 4, h - 2, 0.64)
    shadow_rect(x - 2, y + h, w + 2, 4, 0.60)
    box(x, y, w, h, CHEST[1], CHEST[3])
    rect(x + 1, y + 2, 7, h - 4, CHEST[2])
    rect(x + 8, y + 1, 1, h - 2, CHEST[3])
    rect(x + 9, y + 1, w - 10, h - 2, CHEST[0])
    for po in range(6, h - 2, 6):
        rect(x + 9, y + po, w - 10, 1, CHEST[1])
        rect(x + 1, y + po, 7, 1, CHEST[3])
    for by in (y + 5, y + h - 9):
        rect(x + 1, by, w - 2, 3, BRASS[1])
        rect(x + 9, by, w - 10, 1, BRASS[0])
        rect(x + 1, by + 2, 7, 1, BRASS[2])
        px(x + 12, by + 1, BRASS[3])
        px(x + 20, by + 1, BRASS[3])
    box(x + 2, y + h // 2 - 3, 5, 6, BRASS[0], BRASS[3])
    px(x + 4, y + h // 2, BRASS[3])


def draw_rug_and_cushions():
    rx, ry, rw, rh = 108, 110, 104, 48
    shadow_rect(rx + 2, ry + rh, rw - 2, 2, 0.78)
    for dy in range(2, rh - 1, 3):
        rect(rx - 3, ry + dy, 3, 2, CREAM[1])
        rect(rx + rw, ry + dy, 3, 2, CREAM[1])
    box(rx, ry, rw, rh, RUG_RED[1], RUG_RED[3])
    box(rx + 4, ry + 4, rw - 8, rh - 8, NAVY[1], CREAM[1])
    box(rx + 8, ry + 8, rw - 16, rh - 16, RUG_RED[0], BRASS[1])
    rect(rx + 12, ry + 12, rw - 24, rh - 24, RUG_RED[1])
    cx, cy = rx + rw // 2, ry + rh // 2
    for d in range(-10, 11):
        span = 10 - abs(d)
        px(cx - span * 2, cy + d, BRASS[1])
        px(cx + span * 2, cy + d, BRASS[1])
    for qx, qy, qw, qh, pal in ((132, 126, 26, 16, CURTAIN), (168, 130, 26, 16, BRASS)):
        shadow_rect(qx + 1, qy + qh, qw - 1, 3, 0.65)
        box(qx, qy, qw, qh, pal[1], pal[3])
        rect(qx + 2, qy + 2, qw - 4, qh - 6, pal[0])
        rect(qx + 3, qy + qh - 4, qw - 6, 2, pal[2])
        px(qx + qw // 2, qy + qh // 2 - 1, pal[2])
        px(qx + qw // 2 - 1, qy + qh // 2 - 1, pal[3])


def draw_floor_clutter():
    for bx, by, col in ((254, 146, RUG_RED[0]), (260, 150, BRASS[0]), (257, 142, CURTAIN[0])):
        shadow_rect(bx, by + 6, 6, 2, 0.70)
        box(bx, by, 6, 6, col, WOOD[3])
        rect(bx + 1, by + 1, 4, 2, CREAM[0])
    shadow_rect(244, 163, 12, 2, 0.70)
    box(244, 157, 12, 6, RUG_RED[0], RUG_RED[3])
    rect(247, 155, 6, 3, CREAM[0])
    rect(245, 161, 3, 2, TV_COL[3])
    rect(252, 161, 3, 2, TV_COL[3])
    shadow_rect(54, 154, 14, 3, 0.72)
    box(54, 147, 13, 8, CURTAIN[0], CURTAIN[3])
    rect(56, 149, 7, 4, CURTAIN[1])
    box(71, 152, 5, 4, CREAM[0], CREAM[3])
    px(74, 153, RUG_RED[0])
    shadow_rect(100, 148, 13, 2, 0.72)
    box(100, 141, 12, 8, CREAM[0], NAVY[3])
    rect(106, 142, 1, 6, NAVY[2])
    rect(102, 143, 3, 3, HOODIE[0])
    rect(108, 144, 3, 2, CURTAIN[0])
    box(160, 114, 10, 5, TV_COL[0], TV_COL[3])
    px(162, 116, TV_COL[3])
    px(167, 116, RUG_RED[0])
    shadow_rect(64, 102, 7, 2, 0.72)
    box(64, 96, 7, 7, BRASS[0], WOOD[3])
    rect(65, 98, 5, 2, RUG_RED[0])


def draw_child():
    # Child: 16x24 px (x=137..152, y=113..136), 13 px wide head, brown hair, orange hoodie
    x, y = 137, 113
    shadow_rect(x + 1, y + 23, 14, 3, 0.65)
    box(x + 1, y + 18, 14, 6, NAVY[1], NAVY[3])
    rect(x + 2, y + 19, 5, 4, NAVY[0])
    rect(x + 9, y + 19, 5, 4, NAVY[2])
    rect(x + 1, y + 21, 3, 2, CREAM[1])
    rect(x + 12, y + 21, 3, 2, CREAM[1])
    # Orange hoodie torso, sleeves & draped hood
    box(x + 1, y + 10, 14, 10, HOODIE[1], HOODIE[3])
    rect(x + 3, y + 11, 10, 7, HOODIE[0])
    rect(x + 2, y + 17, 12, 2, HOODIE[2])
    box(x, y + 12, 3, 7, HOODIE[1], HOODIE[3])
    box(x + 13, y + 12, 3, 7, HOODIE[2], HOODIE[3])
    px(x + 1, y + 13, HOODIE[0])
    box(x + 3, y + 10, 10, 4, HOODIE[2], HOODIE[3])
    rect(x + 4, y + 11, 8, 2, HOODIE[1])
    # 13 px wide head (x+1..x+13 => 138..150), brown hair & ears
    hx, hy = x + 1, y
    rect(hx + 4, hy + 9, 5, 2, SKIN[1])
    rect(hx + 2, hy, 9, 1, HAIR[3])
    rect(hx + 1, hy + 1, 11, 1, HAIR[3])
    rect(hx, hy + 2, 13, 6, HAIR[3])
    rect(hx + 1, hy + 8, 11, 2, HAIR[3])
    rect(hx + 2, hy + 1, 9, 8, HAIR[1])
    rect(hx + 1, hy + 2, 11, 6, HAIR[1])
    rect(hx + 3, hy + 2, 7, 3, HAIR[0])
    rect(hx + 2, hy + 6, 9, 2, HAIR[2])
    for ex in (hx, hx + 12):
        px(ex, hy + 6, SKIN[1])
        px(ex, hy + 7, SKIN[2])
    for nx in (3, 6, 9):
        px(hx + nx, hy + 9, HAIR[2])


def apply_lighting():
    for y in range(H):
        for x in range(W):
            if not in_room(x, y):
                continue
            # 1. Gentle evening ambient (cool violet shift toward outer corners, stays colourful)
            vign = min(1.0, math.hypot((x - 160) / 140.0, (y - 108) / 96.0))
            shade(x, y, 0.94 - 0.10 * vign, (52, 42, 92), 0.14)
            # 2. Slanted orange sunset window panes on the floor
            if in_floor(x, y) and 92 <= y <= 136:
                dy = y - 92
                slant = int(dy * 0.48)
                for wx in (68, 222):
                    lx0 = wx + slant
                    if lx0 <= x < lx0 + 30:
                        if not (abs(x - (lx0 + 15)) <= 1 or 19 <= dy <= 21):
                            fall = 1.0 - (dy / 46.0) * 0.45
                            shade(x, y, 1.0 + 0.22 * fall, (255, 168, 78), 0.26 * fall)
            # 3. Cool cyan-blue CRT TV glow across stand, rug, cushions & child
            tv_d = math.hypot((x - 160) / 62.0, (y - 108) / 46.0)
            if tv_d < 1.0 and y >= 72:
                g = (1.0 - tv_d) ** 1.5
                shade(x, y, 1.0 + 0.18 * g, (96, 186, 250), 0.24 * g)
            # 4. Warm golden pool from the nightstand lamp
            lamp_d = math.hypot((x - 34) / 62.0, (y - 140) / 52.0)
            if lamp_d < 1.0:
                g = (1.0 - lamp_d) ** 1.4
                shade(x, y, 1.0 + 0.30 * g, (255, 206, 114), 0.30 * g)


def write_png(path):
    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw = bytearray()
    for y in range(H):
        line = bytearray([0])
        for x in range(W):
            r, g, b = canvas[y][x]
            line.extend(bytes((r, g, b)) * SCALE)
        for _ in range(SCALE):
            raw.extend(line)
    ihdr = struct.pack(">IIBBBBB", W * SCALE, H * SCALE, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def main():
    for fn in (
        draw_room_shell, draw_wall_drawings, draw_windows, draw_wall_cabinet,
        draw_bookshelf, draw_tv_and_stand, draw_desk_and_chair, draw_rug_and_cushions,
        draw_bed, draw_nightstand_and_lamp, draw_toy_chest, draw_floor_clutter,
        draw_child, apply_lighting,
    ):
        fn()
    write_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "oda_gemini.png"))


if __name__ == "__main__":
    main()
