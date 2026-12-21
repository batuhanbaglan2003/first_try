"""Görev M (Tur 2): TV kasası B seçeneğinin iki rafine sürümü (B1, B2).

Kullanım:
  python Tools/aseprite/task_m_tv_b2.py
  python Tools/aseprite/task_m_tv_b2.py <oyun_karesi.png> <cikti.png>

Varsayılan girdi : docs/mockups/CRT/oyun_karesi.png
Varsayılan çıktı : docs/mockups/M/tv_kasasi_b2.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, png  # noqa: E402
from crt_mockup import curved, fit_scale, read_png  # noqa: E402
from task_m_tv_mockup import (  # noqa: E402
    GRN,
    H,
    PH,
    PW,
    PX,
    PX1,
    PY,
    PY1,
    SCH,
    SCW,
    SX,
    SX1,
    SY,
    SY1,
    W,
    WHITE,
    blit,
    build_screen_mask,
    canvas,
    draw_sample_hud,
    mix,
    put,
    rect,
    rrect,
    scale_col,
    text,
)

# ---------------------------------------------------------------------------
# Paletler: B1 (düz mat antrasit) ve B2 (hafif sıcak gri + yan hoparlör)
# ---------------------------------------------------------------------------
PAL_B1 = {
    "body_top": (42, 44, 53),
    "body_mid": (36, 38, 46),
    "body_bot": (30, 32, 39),
    "edge_hi": (58, 61, 74),
    "edge_hi2": (48, 51, 62),
    "edge_lo2": (24, 26, 32),
    "edge_lo": (16, 17, 22),
    "groove": (18, 19, 25),
    "groove_hi": (48, 51, 62),
    "bev_black": (10, 11, 15),
    "bev_dark": (15, 16, 22),
    "bev_mid_dark": (22, 24, 30),
    "bev_mid": (31, 33, 41),
    "bev_light": (46, 49, 60),
    "bev_hi": (66, 70, 84),
    "panel_bg": (14, 15, 20),
    "panel_inner_sh": (10, 11, 15),
    "panel_div_hi": (24, 26, 34),
    "panel_div_lo": (11, 12, 16),
    "screw_well": (16, 17, 23),
    "screw_body": (64, 68, 80),
    "screw_hi": (108, 114, 130),
    "screw_slot": (24, 26, 34),
    "badge_hi": (166, 172, 186),
    "badge_mid": (112, 118, 132),
    "badge_lo": (62, 66, 76),
    "btn_body": (44, 47, 57),
    "btn_hi": (62, 66, 80),
    "btn_lo": (22, 24, 31),
    "btn_mark": (88, 93, 110),
}

PAL_B2 = {
    "body_top": (49, 47, 46),
    "body_mid": (43, 41, 40),
    "body_bot": (37, 35, 34),
    "edge_hi": (68, 65, 63),
    "edge_hi2": (56, 54, 52),
    "edge_lo2": (30, 28, 28),
    "edge_lo": (20, 19, 19),
    "groove": (19, 18, 18),
    "groove_hi": (56, 54, 52),
    "bev_black": (11, 10, 12),
    "bev_dark": (18, 17, 18),
    "bev_mid_dark": (26, 25, 25),
    "bev_mid": (36, 35, 34),
    "bev_light": (54, 52, 50),
    "bev_hi": (76, 73, 70),
    "panel_bg": (15, 15, 17),
    "panel_inner_sh": (10, 10, 12),
    "panel_div_hi": (27, 26, 28),
    "panel_div_lo": (11, 11, 13),
    "screw_well": (19, 18, 18),
    "screw_body": (74, 71, 69),
    "screw_hi": (120, 116, 112),
    "screw_slot": (27, 26, 26),
    "badge_hi": (176, 173, 168),
    "badge_mid": (120, 117, 113),
    "badge_lo": (68, 66, 64),
    "btn_body": (51, 49, 48),
    "btn_hi": (72, 69, 67),
    "btn_lo": (26, 25, 25),
    "btn_mark": (98, 94, 90),
}


# ---------------------------------------------------------------------------
# Kasa yüzeyleri ve temiz detay yardımcıları
# ---------------------------------------------------------------------------
def fill_body_gradient(img, pal):
    """3 tonlu çok hafif dikey ışık geçişi (üst açık, orta baz, alt koyu)."""
    for y in range(H):
        if y < 120:
            col = pal["body_top"]
        elif y < 240:
            col = pal["body_mid"]
        else:
            col = pal["body_bot"]
        row = img[y]
        for x in range(W):
            row[x] = col


def draw_outer_bevel(img, pal):
    """2 px temiz dış kalıp pahı ve yumuşatılmış dış köşeler."""
    rect(img, 0, 0, W, 1, pal["edge_hi"])
    rect(img, 0, 1, W, 1, pal["edge_hi2"])
    rect(img, 0, 0, 1, H, pal["edge_hi2"])
    rect(img, 1, 1, 1, H - 2, pal["body_top"])

    rect(img, 0, H - 2, W, 1, pal["edge_lo2"])
    rect(img, 0, H - 1, W, 1, pal["edge_lo"])
    rect(img, W - 2, 1, 1, H - 2, pal["edge_lo2"])
    rect(img, W - 1, 0, 1, H, pal["edge_lo"])

    # Köşe noktalarında 1 px yumuşak kalıp kıvrımı
    for cx, cy in ((0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)):
        put(img, cx, cy, pal["edge_lo"])


def draw_top_vents(img, pal):
    """Üst kenarda simetrik, eşit aralıklı ince havalandırma olukları."""
    # Sol: 10 oluk (x = 120..197), Sağ: tam ayna (x = 443..520)
    for i in range(10):
        lx = 120 + i * 8
        rx = W - lx - 5
        for x0 in (lx, rx):
            rect(img, x0, 3, 5, 2, pal["groove"])
            rect(img, x0, 5, 5, 1, pal["groove_hi"])


def draw_side_speakers(img, pal):
    """B2 için sol ve sağ yanaklarda simetrik ince dikey hoparlör ızgarası."""
    # Ekran yüksekliğine (y=13..298, orta=155.5) dikey ortalı: çerçeve y=70..240 (171 px)
    frame_y, frame_h = 70, 171
    for gx in (5, W - 11):  # Sol: x=5..10, Sağ: x=629..634 (tam ayna)
        # İnce gömülü yuva çerçevesi (üst/alt iç boşluk eşit: 1 px)
        rect(img, gx - 1, frame_y, 8, frame_h, pal["bev_mid_dark"])
        rect(img, gx - 1, frame_y, 8, 1, pal["groove"])
        rect(img, gx - 1, frame_y, 1, frame_h, pal["groove"])
        rect(img, gx - 1, frame_y + frame_h - 1, 8, 1, pal["groove_hi"])
        rect(img, gx + 6, frame_y + 1, 1, frame_h - 1, pal["groove_hi"])
        # Eşit aralıklı 42 yatay hoparlör yarığı (y=72..238, adım: 4 px)
        for i in range(42):
            sy = 72 + i * 4
            rect(img, gx, sy, 6, 1, pal["groove"])
            rect(img, gx, sy + 1, 6, 1, pal["bev_dark"])
            rect(img, gx, sy + 2, 6, 1, pal["groove_hi"])


def draw_screw_refined(dst, cx, cy, pal):
    """7x7 gömülü yuva + 5x5 yıldız başlı metal vida."""
    rrect(dst, cx - 3, cy - 3, 7, 7, 3, pal["screw_well"])
    rrect(dst, cx - 2, cy - 2, 5, 5, 2, pal["screw_body"])
    put(dst, cx - 1, cy - 1, pal["screw_hi"])
    rect(dst, cx - 1, cy, 3, 1, pal["screw_slot"])
    rect(dst, cx, cy - 1, 1, 3, pal["screw_slot"])


def draw_corner_screws(img, pal):
    """Dört köşede aynı ölçü ve hizada, kasa kenarından eşit (9 px) uzaklıkta vidalar."""
    for cx, cy in ((9, 9), (W - 10, 9), (9, H - 10), (W - 10, H - 10)):
        draw_screw_refined(img, cx, cy, pal)


def blit_deep_crt_screen(dst, scr, mask, pal):
    """Ekran ağzı: 5-6 px kademeli pahlı yuvarlak yuva + derin gömülü bombeli cam."""
    r = 16
    cx0, cx1 = SX + r, SX1 - 1 - r
    cy0, cy1 = SY + r, SY1 - 1 - r

    # 1) 5 px kademeli pahlı yuva (sol-üst koyu gölge, sağ-alt ince açık kenar)
    pad = 6
    y_min = max(0, SY - pad)
    y_max = min(H - 1, SY1 - 1 + pad)
    x_min = max(0, SX - pad)
    x_max = min(W - 1, SX1 - 1 + pad)
    for y in range(y_min, y_max + 1):
        qy = cy0 if y < cy0 else (cy1 if y > cy1 else y)
        vy = y - qy
        drow = dst[y]
        for x in range(x_min, x_max + 1):
            qx = cx0 if x < cx0 else (cx1 if x > cx1 else x)
            vx = x - qx
            dist = math.hypot(vx, vy) - r
            if dist <= 0.0 or dist > 5.5:
                continue
            inv = 1.0 / math.hypot(vx, vy)
            lit = (vx + vy) * inv * 0.7071
            if dist <= 1.2:
                col = pal["bev_black"]
            elif dist <= 2.4:
                col = pal["bev_mid_dark"] if lit > 0.25 else pal["bev_dark"]
            elif dist <= 3.6:
                if lit > 0.25:
                    col = pal["bev_mid"]
                elif lit < -0.25:
                    col = pal["bev_mid_dark"]
                else:
                    col = pal["bev_dark"]
            elif dist <= 4.7:
                if lit > 0.25:
                    col = pal["bev_light"]
                elif lit < -0.25:
                    col = pal["bev_mid"]
                else:
                    col = pal["bev_mid_dark"]
            else:
                if lit > 0.20:
                    col = pal["bev_hi"]
                elif lit < -0.20:
                    col = pal["bev_dark"]
                else:
                    col = pal["bev_mid_dark"]
            drow[x] = col

    # 2) Ekran camı boşluğu + bombeli görüntü + iç gölge
    rrect(dst, SX, SY, SCW, SCH, r, pal["bev_black"])
    for y in range(SCH):
        mrow = mask[y]
        srow = scr[y]
        drow = dst[SY + y]
        for x in range(SCW):
            if not mrow[x]:
                continue
            col = srow[x]
            top_edge = y < 3 or not mask[y - 3][x]
            left_edge = x < 3 or not mask[y][x - 3]
            near1 = (
                y == 0 or y == SCH - 1 or x == 0 or x == SCW - 1
                or not mask[y - 1][x] or not mask[y + 1][x]
                or not mask[y][x - 1] or not mask[y][x + 1]
            )
            near2 = (
                y < 2 or y >= SCH - 2 or x < 2 or x >= SCW - 2
                or not mask[y - 2][x] or not mask[y + 2][x]
                or not mask[y][x - 2] or not mask[y][x + 2]
            )
            if near1:
                col = scale_col(col, 0.38 if (top_edge or left_edge) else 0.58)
            elif near2:
                col = scale_col(col, 0.68 if (top_edge or left_edge) else 0.84)
            elif top_edge or left_edge:
                col = scale_col(col, 0.88)

            # Sol-üst cam köşesinde hafif yansıma parıltısı
            if 5 <= y <= 13 and 8 <= x <= 26 and abs((x - 8) + (y - 5) * 2 - 14) <= 1:
                col = mix(col, (220, 232, 255), 0.12)

            drow[SX + x] = col


def draw_recessed_panel(img, pal):
    """Kasaya gömülü tek parça koyu alt panel + ince pah + çok silik üç bölge ayırıcısı."""
    # Dış pah (2 px: üst-sol koyu gölge, alt-sağ ince açık kenar)
    rect(img, PX - 2, PY - 2, PW + 4, 1, pal["bev_dark"])
    rect(img, PX - 2, PY - 2, 1, PH + 4, pal["bev_dark"])
    rect(img, PX - 1, PY - 1, PW + 2, 1, pal["bev_black"])
    rect(img, PX - 1, PY - 1, 1, PH + 2, pal["bev_black"])

    rect(img, PX - 1, PY1, PW + 2, 1, pal["bev_light"])
    rect(img, PX1, PY - 1, 1, PH + 2, pal["bev_light"])
    rect(img, PX - 2, PY1 + 1, PW + 4, 1, pal["bev_hi"])
    rect(img, PX1 + 1, PY - 2, 1, PH + 4, pal["bev_hi"])

    # Köşe nötr geçişleri (sağ-üst ve sol-alt gönyeli pah)
    put(img, PX1 + 1, PY - 2, pal["bev_mid_dark"])
    put(img, PX - 2, PY1 + 1, pal["bev_mid_dark"])
    put(img, PX1, PY - 1, pal["bev_mid_dark"])
    put(img, PX - 1, PY1, pal["bev_mid_dark"])

    # Tek parça koyu panel içi + 1 px iç derinlik gölgesi
    rect(img, PX, PY, PW, PH, pal["panel_bg"])
    rect(img, PX, PY, PW, 1, pal["panel_inner_sh"])
    rect(img, PX, PY, 1, PH, pal["panel_inner_sh"])

    # Üç bölge arası (can+atılma | sayaçlar | kartlar) çok silik ayırıcılar
    for dx in (200, 448):
        rect(img, dx, PY + 8, 1, PH - 16, pal["panel_div_lo"])
        rect(img, dx + 1, PY + 8, 1, PH - 16, pal["panel_div_hi"])


def draw_brand_badge(img, pal):
    """Panelin üstünde ortada yazısız, ince gümüş marka plakası."""
    bw = 36
    bx = (W - bw) // 2
    by = 303
    # Gömülü ince çerçeve
    rect(img, bx - 1, by, bw + 2, 3, pal["groove"])
    # Üst fırçalanmış gümüş şerit
    rect(img, bx, by + 1, bw, 1, pal["badge_mid"])
    rect(img, bx + 3, by + 1, bw - 6, 1, pal["badge_hi"])
    # Alt gölgeli metal kenar
    rect(img, bx, by + 2, bw, 1, pal["badge_lo"])


def draw_power_controls(img, pal):
    """Sağ altta, panelin dışında, sağ vidalarla (x=630) aynı dikey eksende güç düğmesi ve ışığı."""
    cx = W - 10  # 630

    # 1) Gömülü güç düğmesi (7x9 kapak + 1 px yuva, y=309..319)
    rect(img, cx - 4, 309, 9, 11, pal["groove"])
    rect(img, cx - 3, 310, 7, 9, pal["btn_body"])
    rect(img, cx - 3, 310, 7, 1, pal["btn_hi"])
    rect(img, cx - 3, 310, 1, 9, pal["btn_hi"])
    rect(img, cx - 3, 318, 7, 1, pal["btn_lo"])
    rect(img, cx + 3, 310, 1, 9, pal["btn_lo"])
    # İnce kabartma çizgi (güç tuşu işareti)
    rect(img, cx, 313, 1, 3, pal["btn_mark"])

    # 2) Yeşil güç LED'i (5x5 + 1 px yuva, y=325..331)
    rect(img, cx - 3, 325, 7, 7, pal["groove"])
    rect(img, cx - 2, 326, 5, 5, (20, 48, 30))
    rect(img, cx - 1, 327, 3, 3, GRN)
    put(img, cx - 1, 327, (204, 255, 218))


def render_variant(scr, mask, pal, has_speakers):
    img = canvas(W, H, pal["body_mid"])
    fill_body_gradient(img, pal)
    draw_outer_bevel(img, pal)
    draw_top_vents(img, pal)
    if has_speakers:
        draw_side_speakers(img, pal)
    draw_corner_screws(img, pal)
    draw_recessed_panel(img, pal)
    blit_deep_crt_screen(img, scr, mask, pal)
    draw_brand_badge(img, pal)
    draw_power_controls(img, pal)
    draw_sample_hud(img)
    return img


def main():
    default_src = os.path.join(ROOT, "docs", "mockups", "CRT", "oyun_karesi.png")
    default_out = os.path.join(ROOT, "docs", "mockups", "M", "tv_kasasi_b2.png")
    src_path = sys.argv[1] if len(sys.argv) > 1 else default_src
    out_path = sys.argv[2] if len(sys.argv) > 2 else default_out

    sw, sh, src = read_png(src_path)
    scr = curved(src, sw, sh, SCW, SCH, fit_scale())
    mask = build_screen_mask(scr)

    panels = [
        ("B1) DUZ MAT ANTRASIT (TEMIZ KASA + DERIN CAM + HIZALI DETAY)", render_variant(scr, mask, PAL_B1, False)),
        ("B2) SICAK GRI + YAN HOPARLOR IZGARASI", render_variant(scr, mask, PAL_B2, True)),
    ]

    PAD, TITLE = 16, 20
    OW = W + PAD * 2
    OH = PAD + len(panels) * (TITLE + H + PAD)
    page = canvas(OW, OH, (14, 15, 22))

    y = PAD
    for title, p in panels:
        text(page, title, PAD, y + 2, WHITE, 2)
        blit(page, p, PAD, y + TITLE)
        y += TITLE + H + PAD

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    png(out_path, OW, OH, [[v for c in row for v in c] for row in page])
    print("OK", out_path, OW, OH)


if __name__ == "__main__":
    main()
