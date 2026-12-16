# 4 Dalga Sonu Bekçisi (Mini-Boss) çizimleri (36x36):
# Oyunda Bekçiler 2x ölçekle doğduğu için Unity'de 32 PPU ile içe aktarılır -> tam 16 PPU piksel uyumu!
# - GuardianRunner   36x36  Body       walk (4)
# - GuardianShooter  36x36  Body, Gun  idle (2), fire (1)
# - GuardianExploder 36x36  Body       walk (4), swell (3)
# - GuardianDasher   36x36  Body       idle (2), dash (1)
# Kullanım: python guardians_gen.py [önizleme.png]
import sys
from common import compose, write_aseprite, preview, ellipse
from enemies2_gen import rect, disc, poly, put, shade_left, volume


def g_runner(step):
    px = {}
    bob = 1 if step in (1, 3) else 0
    lean = 1 if step in (0, 2) else 0
    cape = {}
    sw = [-1, 0, 1, 0][step]
    poly(cape, [(8 + lean, 18 + bob), (14 + lean, 18 + bob), (6 + sw, 31), (2 + sw, 29)], 'S')
    put(cape, [(5 + sw, 26), (4 + sw, 28)], 'L')
    fx, fl, bx, bl = [(21, 2, 11, 0), (16, 0, 15, 0), (11, 0, 21, 2), (15, 0, 16, 0)][step]
    rect(px, bx, 27 + bob, bx + 3, 33 - bl, 'S')
    rect(px, bx, 33 - bl, bx + 4, 33 - bl, 'S')
    rect(px, fx, 27 + bob, fx + 3, 33 - fl, 'W')
    rect(px, fx, 33 - fl, fx + 4, 33 - fl, 'S')
    x0 = 12 + lean
    rect(px, x0, 18 + bob, x0 + 12, 27 + bob, 'W')
    rect(px, x0, 25 + bob, x0 + 12, 26 + bob, 'S')
    rect(px, x0 + 5, 25 + bob, x0 + 7, 26 + bob, 'W')
    rect(px, x0 + 5, 19 + bob, x0 + 6, 24 + bob, 'L')
    disc(px, x0 + 1, 19 + bob, 3.2, 'W')
    put(px, [(x0 - 2, 17 + bob), (x0 - 1, 16 + bob)], 'L')
    ax = [10, 12, 14, 12][step]
    rect(px, x0 + ax - 2, 21 + bob, x0 + ax + 2, 23 + bob, 'W')
    rect(px, x0 + ax + 2, 20 + bob, x0 + ax + 3, 24 + bob, 'L')
    shade_left(px, 2)
    hx, hy = 18 + lean, 11 + bob
    for y in range(hy - 5, hy + 2):
        for x in range(hx - 8, hx + 9):
            if ((x + 0.5 - hx) / 8.2) ** 2 + ((y + 0.5 - hy - 1) / 6.0) ** 2 <= 1:
                px[(x, y)] = 'W'
    rect(px, hx - 8, hy + 1, hx - 6, hy + 7, 'W')
    rect(px, hx + 6, hy + 1, hx + 8, hy + 7, 'W')
    rect(px, hx - 8, hy + 1, hx + 8, hy + 2, 'S')
    rect(px, hx - 5, hy + 3, hx + 5, hy + 7, 'E')
    put(px, [(hx - 1, hy + 4), (hx, hy + 5), (hx + 1, hy + 5), (hx + 3, hy + 5), (hx + 4, hy + 4)], 'W')
    cy = hy - 9 + (1 if step in (1, 2) else 0)
    crown = {}
    rect(crown, hx - 5, cy + 2, hx + 5, cy + 3, 'W')
    rect(crown, hx - 5, cy + 3, hx + 5, cy + 3, 'L')
    put(crown, [(hx - 5, cy), (hx - 5, cy + 1), (hx, cy - 1), (hx, cy), (hx, cy + 1), (hx + 5, cy), (hx + 5, cy + 1)], 'W')
    return volume(compose(36, 36, cape, px, crown))


def g_shooter_body(kind):
    px = {}
    bob = 1 if kind == 'idle1' else 0
    fire = (kind == 'fire')
    dy = 1 if (bob or fire) else 0
    dx = -1 if fire else 0
    for lx in (8, 17, 25):
        rect(px, lx, 27, lx + 2, 32, 'S')
        rect(px, lx - 1, 32, lx + 3, 33, 'S')
    for y in range(11 + dy, 28 + dy):
        for x in range(5 + dx, 31 + dx):
            if ((x + 0.5 - (18 + dx)) / 12.2) ** 2 + ((y + 0.5 - (20 + dy)) / 9.0) ** 2 <= 1:
                px[(x, y)] = 'W'
    rect(px, 6 + dx, 25 + dy, 29 + dx, 27 + dy, 'S')
    shade_left(px, 2)
    rect(px, 10 + dx, 19 + dy, 26 + dx, 23 + dy, 'E')
    if fire:
        rect(px, 11 + dx, 20 + dy, 25 + dx, 22 + dy, 'W')
    else:
        for ex in (13, 18, 23):
            rect(px, ex + dx, 20 + dy, ex + 1 + dx, 21 + dy, 'W')
    disc(px, 18 + dx, 18 + dy, 3.2, 'S')
    put(px, [(17 + dx, 17 + dy)], 'W' if fire else 'L')
    for ax in (11, 24):
        rect(px, ax + dx, 7 + dy, ax + dx, 11 + dy, 'S')
        put(px, [(ax + dx, 6 + dy)], 'W' if (bob == 0 or fire) else 'L')
    rect(px, 15 + dx, 9 + dy, 20 + dx, 10 + dy, 'L')
    put(px, [(17 + dx, 7 + dy), (18 + dx, 7 + dy), (17 + dx, 8 + dy), (18 + dx, 8 + dy)], 'W')
    return volume(compose(36, 36, px))


def g_shooter_gun():
    """Çok namlulu yelpaze topu: kanvasın ortasından (18,18) sağa uzanır."""
    px = {}
    rect(px, 18, 15, 33, 20, 'W')
    rect(px, 18, 19, 33, 20, 'S')
    rect(px, 25, 15, 26, 20, 'S')
    rect(px, 32, 14, 34, 21, 'L')
    put(px, [(34, 16), (34, 18), (34, 19)], 'E')
    return compose(36, 36, px)


def g_exploder(kind):
    if kind.startswith('walk'):
        step = int(kind[-1])
        bob = 1 if step in (1, 3) else 0
        cy = 20.0 + bob
        body = ellipse(18.0, cy, 11.5, 10.5)
        rect(body, 7, int(cy) + 2, 29, int(cy) + 4, 'S')
        for rx in (10, 15, 21, 26): put(body, [(rx, int(cy) + 3)], 'L')
        ey = int(cy) - 4
        rect(body, 14, ey, 15, ey + 3, 'E'); rect(body, 22, ey, 23, ey + 3, 'E')
        put(body, [(15, ey + 1), (23, ey + 1)], 'W')
        rect(body, 14, ey + 5, 23, ey + 6, 'E')
        for tx in (15, 18, 21): put(body, [(tx, ey + 5)], 'W')
        put(body, [(11, int(cy) - 6), (12, int(cy) - 7), (13, int(cy) - 7)], 'W')
        cap = {}
        rect(cap, 15, int(cy - 11.5), 21, int(cy - 9.5), 'S')
        rect(cap, 16, int(cy - 11.5), 20, int(cy - 11.5), 'L')
        fdx = [-1, 0, 1, 0][step]
        fuse = {
            (18, int(cy - 12.5)): 'S', (18 + fdx, int(cy - 13.5)): 'S', (19 + fdx, int(cy - 14.5)): 'S',
            (20 + fdx, int(cy - 15.5)): 'W', (18 + fdx, int(cy - 15.5)): 'W', (21 + fdx, int(cy - 14.5)): 'L',
        }
        feet = {}
        fpos = [((11, 0), (22, 2)), ((13, 0), (20, 0)), ((22, 0), (11, 2)), ((20, 0), (13, 0))][step]
        for fx, lift in fpos:
            rect(feet, fx, int(cy + 9), fx + 3, int(cy + 12) - lift, 'S')
        return volume(compose(36, 36, {**feet, **body}, cap, fuse))
    idx = int(kind[-1])
    swell = [1.0, 2.2, 3.4][idx]
    cy = 20.0
    body = ellipse(18.0 + ([-1, 1, 0][idx] * 0.5), cy, 11.5 + swell, 10.5 + swell)
    ey = int(cy) - 4
    rect(body, 14, ey + 1, 16, ey + 2, 'E'); rect(body, 21, ey + 1, 23, ey + 2, 'E')
    rect(body, 14, ey + 5, 23, ey + 7, 'E')
    for tx in (15, 18, 21): put(body, [(tx, ey + 5)], 'W')
    top = int(cy - 10.5 - swell)
    spark = {(18, max(1, top - 2)): 'W', (16, max(1, top - 3)): 'W', (20, max(1, top - 3)): 'W', (18, max(1, top - 4)): 'W'}
    return volume(compose(36, 36, body, spark))


def g_dasher(kind):
    px = {}
    dash = (kind == 'dash')
    p = 1 if kind == 'idle1' else 0
    rect(px, 6, 10, 19, 25, 'W')
    rect(px, 6, 22, 19, 25, 'S')
    rect(px, 6, 10, 8, 25, 'L')
    for sy in (5, 26):
        rect(px, 8, sy, 17, sy + 4, 'L' if sy == 5 else 'S')
        poly(px, [(18, sy), (25, sy + 2), (18, sy + 4)], 'W' if sy == 5 else 'L')
    rect(px, 9, 13, 16, 22, 'E')
    if dash:
        rect(px, 12, 14, 15, 21, 'W')
    else:
        put(px, [(12, 15 + p), (13, 16 + p), (14, 17 + p), (13, 18 + p), (12, 19 + p)], 'W')
    poly(px, [(20, 10), (35, 17.5), (20, 25)], 'W')
    off = 0 if dash else p
    for x in (22 + off, 26 + off, 30 + off):
        for y in range(11, 24):
            if (x, y) in px:
                px[(x, y)] = 'L' if dash else ('S' if (x + y) % 2 == 0 else 'L')
    jet = {}
    if dash:
        rect(jet, 0, 12, 5, 23, 'W')
        rect(jet, 0, 14, 2, 21, 'L')
        rect(jet, 3, 6, 7, 8, 'W'); rect(jet, 3, 27, 7, 29, 'W')
    else:
        rect(jet, 3, 13, 5, 22, 'S')
        put(jet, [(2, 14 + p), (2, 17), (2, 21 - p)], 'L')
    return volume(compose(36, 36, jet, px))


def main():
    r_fr = [g_runner(i) for i in range(4)]
    s_fr = [g_shooter_body(k) for k in ('idle0', 'idle1', 'fire')]
    s_gun = g_shooter_gun()
    e_fr = [g_exploder(f'walk{i}') for i in range(4)] + [g_exploder(f'swell{i}') for i in range(3)]
    d_fr = [g_dasher(k) for k in ('idle0', 'idle1', 'dash')]

    write_aseprite("GuardianRunner", 36, 36, ["Body"], [{"Body": f} for f in r_fr], [("walk", 0, 3, 120)])
    write_aseprite("GuardianShooter", 36, 36, ["Body", "Gun"], [{"Body": f, "Gun": s_gun} for f in s_fr],
                   [("idle", 0, 1, 400), ("fire", 2, 2, 100)])
    write_aseprite("GuardianExploder", 36, 36, ["Body"], [{"Body": f} for f in e_fr],
                   [("walk", 0, 3, 110), ("swell", 4, 6, 100)])
    write_aseprite("GuardianDasher", 36, 36, ["Body"], [{"Body": f} for f in d_fr],
                   [("idle", 0, 1, 400), ("dash", 2, 2, 100)])

    if len(sys.argv) > 1:
        preview(sys.argv[1], [(36, 36, r_fr), (36, 36, [{**f, **s_gun} for f in s_fr]), (36, 36, e_fr), (36, 36, d_fr)], scale=3)
    print("ok 4 guardians")


if __name__ == "__main__":
    main()
