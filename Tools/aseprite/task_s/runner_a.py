# Ağır zırhlı asker: Runner.aseprite'in 33 karesi. FR = kare listesi (dosyadaki sırayla)
import sys
from draw import new, put, lean, ccw
H_SIDE = """
.........####.........
.......##WWLL##.......
......#WWWWLLLL#......
.....#WWWWWLLLLG#.....
....#WWLWWWWLLLGG#....
....#WLWWWWWWLLGG#....
...#GGGGGGGGGGGGGG#...
...#DDDDDDDDDDDDDD##..
..##LL###########LG#..
.#GL#L#D##WW##WW#LG#..
.#GG#L####WW##WW#LG#..
.##D#LG##########GG#..
..###GLLD#D#D#DLLG#...
...###GGGGGGGGGGG##..."""
H_FRONT = """
.........####.........
.......##WWWW##.......
......#WWWWWLLL#......
.....#WWLWWWWLLG#.....
....#WWLWWWWWLLGG#....
....#WLWWWWWWLLGG#....
...#GGGGGGGGGGGGGG#...
...#DDDDDDDDDDDDDD#...
.###LL##########LG###.
#GL#L#D#WW##WW###LG#G#
#GD#L###WW##WW###LG#D#
.###LG##########LGG##.
...#GLLD#D##D#DLLG#...
....##GGGGGGGGGG##...."""
H_BACK = """
.........####.........
.......##WWWW##.......
......#WWWWWLLL#......
.....#WWLWWWWLLG#.....
....#WWLWWWWWLLGG#....
....#WLWWWWWWLLGG#....
...#GGGGGGGGGGGGGG#...
...#WWLLLLLLLLLLGG#...
.###WLLGGGGGGGGLGG###.
#GL#WLG#D#DD#D#GGG#LG#
#GD#WLG#D#DD#D#GGG#GD#
.###LLLGGGGGGGGGGD###.
...#GGLLLLLLGGGGGD#...
....##DDDDDDDDDD##...."""
def art(t): return t.strip('\n').split('\n')
def eyes(h, on, off): # göz piksellerini değiştirir
    h = art(h) if isinstance(h, str) else list(h)
    for j, r in off:
        h[j] = h[j].replace('##WW##WW#', r) if '##WW##WW#' in h[j] else h[j].replace('#WW##WW##', r)
    return h
HURT = eyes(H_SIDE, 0, [(9, '##W###W##'), (10, '###W###W#')])
HURT_F = eyes(H_FRONT, 0, [(9, '#W####W##'), (10, '##W##W###')])
DEAD = eyes(H_SIDE, 0, [(9, '##L######'), (10, '###LL#D##')]); DEAD[11] = '.##D#LG####L#####GG#..'
ARM_L = "\n.#####.\n#WWWLG#\n#WLLGG#\n##GGD##\n#WWLG#.\n#LLGG#.\n.####.."
ARM_R = "\n.####.\n#WLLG#\n#LGGD#\n##GD##\n#WLLG#\n#LGGD#\n.####."
PAD_L = "\n.#####.\n#WWWLG#\n#WLLGG#\n.#GGD#."
TORSO = "\n##########\n#WWLLLWLG#\n#WWLDDWLG#\n#WLDWWDLG#\n#LLDDDDGG#\n#DDDWWDDD#"
PACK = "\n##########\n#WDDDDDDG#\n#WDWLLGDG#\n#LDLLGGDG#\n#LDGGGDDG#\n#DDDDDDDD#"
LEG = [
"""
..#LGG#..#WLLG#.
.#LGD##..##WLLG#
.#DDDD#...#GGGD#
..####.....####.""", """
...#LGG##WLG#...
...##DD##WLLG#..
....####.#GGGD#.
..........####..""", """
..#WLG#..#LGGD#.
.#WLG##..##LGGD#
.#GGGD#...#DDDD#
..####.....####.""", """
...#WLG##LGG#...
...#WLLG#DDD#...
...#GGGD#####...
....####........"""]
LEG_F = [
"..#WLLG##WLLG#..\n..#WLLG##GGGD#..\n..#GGGD#.####...\n...####.........",
"..#WLLG##WLLG#..\n..#WLLG##WLLG#..\n..#GGGD##GGGD#..\n...####..####...",
"..#WLLG##WLLG#..\n..#GGGD##WLLG#..\n...####.#GGGD#..\n.........####...",
"..#WLLG##WLLG#..\n..#WLLG##WLLG#..\n..#GGGD##GGGD#..\n...####..####..."]
FIST = "\n.#####.\n#WWWWL#\n#WLWLL#\n#WLWLG#\n#LLLLG#\n#GGGGD#\n.#####."
BIGFIST = "\n.########.\n##WWWWWL##\n#WWWWWWLL#\n#W#LW#LW##\n#W#LW#LWL#\n#WWWWWLLG#\n#LLLLLLGG#\n##GGGGGD##\n.########."
CROUCH = "\n.##LLG#..#LLG##..\n#WLLG##..##WLLG#.\n#GGGD#....#GGGD#.\n.####......####.."
STRIDE = "\n.....##LLG####LLG##...\n...##WLGD#..#WLLG#....\n..#WLGD##....#WLLG##..\n..#GGD#.......#GGGD#..\n...###.........####..."
def P(q, a, x, y): return put(q, art(a) if isinstance(a, str) else a, x, y)
def side(leg, dy, la, ra, head=H_SIDE, hx=1):
    q = new(); P(q, leg, 4, 20); P(q, TORSO, 7, 14 + dy)
    P(q, ARM_R, 17 + ra[0], 14 + dy + ra[1]); P(q, ARM_L, 1 + la[0], 14 + dy + la[1]); return P(q, head, hx, dy)
def facing(leg, dy, la, ra, head, body):
    q = new(); P(q, leg, 4, 20); P(q, body, 7, 14 + dy)
    P(q, ARM_R, 17, 14 + dy + ra); P(q, ARM_L, 1, 14 + dy + la); return P(q, head, 1, dy)
walk = [side(LEG[0], 1, (0, 0), (0, 1)), side(LEG[1], 0, (0, 1), (0, 1)), side(LEG[2], 1, (0, 1), (0, 0)), side(LEG[3], 0, (0, 1), (0, 1))]
walk_d = [facing(LEG_F[i], [1, 0, 1, 0][i], [1, 0, 0, 0][i], [0, 0, 1, 0][i], H_FRONT, TORSO) for i in range(4)]
walk_u = [facing(LEG_F[i], [1, 0, 1, 0][i], [1, 0, 0, 0][i], [0, 0, 1, 0][i], H_BACK, PACK) for i in range(4)]
# vurulma: geri yaslanır, gözleri kısılır, kolları açılır
def hurt(head, body, k):
    q = new(); P(q, CROUCH, 4, 20); P(q, body, 7, 15); P(q, ARM_R, 18, 13); P(q, ARM_L, 0, 14)
    return P(q, lean(head if isinstance(head, list) else art(head), k), -1 if k else 1, 2)
hit, hit_d, hit_u = hurt(HURT, TORSO, -.12), hurt(HURT_F, TORSO, 0), hurt(H_BACK, PACK, 0)
# yumruk, yan: çömelip yumruğu geri çeker, sonra bütün gövdeyle vurur
a = new(); P(a, CROUCH, 5, 20); P(a, TORSO, 8, 15); P(a, ARM_R, 18, 14); P(a, H_SIDE, 2, 3); P(a, PAD_L, 3, 15); P(a, FIST, 0, 16)
b = new(); P(b, STRIDE, 0, 19); P(b, PAD_L, 0, 14); P(b, TORSO, 5, 14); P(b, "\n.##.\n#LG#\n#GD#\n.##.", 0, 17); P(b, H_SIDE, -1, 0)
P(b, "\n##########\nWWWLLWWLLG\nLLLGGLLGGD\n##########", 9, 16); P(b, FIST, 17, 14)
# ön
c = new(); P(c, LEG_F[1], 4, 20); P(c, TORSO, 7, 15); P(c, ARM_R, 17, 15); P(c, H_FRONT, 1, 3); P(c, FIST, 0, 15); P(c, FIST, 17, 15)
d = new(); P(d, LEG_F[0], 3, 20); P(d, TORSO, 6, 14); P(d, ARM_L, 0, 14); P(d, H_FRONT, 0, 0); P(d, BIGFIST, 13, 13)
# arka: yumruk ileri (yukarı) gider, başın arkasında kalır
e = new(); P(e, LEG_F[1], 4, 20); P(e, PACK, 7, 15); P(e, ARM_L, 1, 15); P(e, H_BACK, 1, 3); P(e, FIST, 17, 16)
g = new(); P(g, FIST, 17, 1); P(g, LEG_F[2], 3, 20); P(g, PACK, 6, 15); P(g, ARM_L, 0, 15); P(g, H_BACK, -1, 1)
P(g, "\n#LLG#\n#WLG#\n#WLG#\n#WLG#\n#WLG#\n#WLG#\n#WLG#\n#WLGD#\n#LGGD#\n.####.", 18, 8)
# ölüm
k1 = new(); P(k1, "\n.#LLG#..#WLG##..\n#WLGD#...#WLLG#.\n#GGD#.....#GGGD#\n.###.......####.", 4, 20); P(k1, TORSO, 7, 15)
P(k1, ARM_L, 0, 12); P(k1, ARM_R, 18, 12); P(k1, "W.L..W.L\n.W.WL.W.", 8, 13); P(k1, lean(DEAD, -.15), 0, -1)
k2 = new(); P(k2, "\n.#LLG####LLG##..\n#WLLG#DD#WLLGG#.\n#GGGD####GGGGD#.\n.####....#####..", 5, 20)
P(k2, "\n.##........##..\n#WL##D##D##LG#.\n#LGWLLDDWLG#GD#\n.##LWDWWDLG###.\n..#DDDWWDDD#...", 5, 15)
P(k2, "W..L\n.WG.\nL.W.", 11, 12); P(k2, ccw(DEAD), 1, -5); P(k2, "L...\n..W.\n...G\n.W..", 18, 5)
k3 = new(); P(k3, "\n....#####.....\n..##WLDWL###..\n##WLLDWWDLGG##\n#WLGGGDDGGGDD#\n.############.", 10, 19)
P(k3, ccw(DEAD), 0, 2); P(k3, "L.W\n.G.", 0, 21); P(k3, "W....\n...G.\n.L..W", 17, 12)
k4 = new(); P(k4, "\n....##....\n.##LWG##..\n#WLGDDGG#.\n#GGDDDDDD#\n.########.", 15, 19)
P(k4, lean(DEAD, -.1), -2, 10); P(k4, "W..\n...\n..L\n.G.", 19, 14)
death = [k1, k2, k3, k4]
FR = walk + walk_d + walk_u + [hit] + death + [a, b] + [hit_d] + death + [c, d] + [hit_u] + death + [e, g]
assert len(FR) == 33
