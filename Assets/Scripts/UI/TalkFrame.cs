using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

// Konuşma kutusunun ve balonların çizimi (taslaklar: konusma.py A, boss_bar.py balon). Yazı ve yüz GuideTalk'ta;
// burası yalnız zemini, istenen boyda ve piksel piksel çizer.
public class TalkFrame
{
    // Televizyon kutusunun ölçüleri: üstte Top kadar yer isim bandınındır
    public const int Top = 7, BoxHeight = Top + 55, Around = 86;
    public static int FaceX(int width, bool right) => right ? width - 49 : 7;
    public static int TextX(bool faceRight) => faceRight ? 7 : 53;
    public static int TextWidth(int width) => width - 60;
    public static int TapeX(int width, int tape, bool right) => right ? FaceX(width, true) + 44 - tape : 5;

    public const float TailOverlap = 4f; // boss balonunun ucu gövdenin içinden başlar

    private const int Margin = 24;
    static readonly Color32 Dark = PixelCanvas.Hex(0x10121E), Case = PixelCanvas.Hex(0x4A4658), CaseLight = PixelCanvas.Hex(0x8A86A0),
        Screen = PixelCanvas.Hex(0x141A2E), ScreenEdge = PixelCanvas.Hex(0x2A3350), Shine = PixelCanvas.Hex(0x6A7AA8), BossInk = PixelCanvas.Hex(0x151A2B);

    private readonly RectTransform rect;
    private readonly RawImage image;
    private PixelCanvas canvas;

    public TalkFrame(RectTransform parent)
    {
        rect = Ui.Rect(parent, "Frame", new Vector2(0f, 1f), Vector2.zero, Vector2.one);
        rect.SetAsFirstSibling();
        image = PixelCanvas.Image(rect);
    }

    public void Release() => canvas?.Release();

    // (x, y): tuvalin sol üst köşesinin kutuya göre yeri
    private PixelCanvas New(int w, int h, float x, float y)
    {
        canvas?.Release();
        canvas = new PixelCanvas(w, h);
        rect.anchoredPosition = new Vector2(x, -y);
        rect.sizeDelta = new Vector2(w, h);
        return canvas;
    }

    // ---- Ara sahnedeki kutu: iki camlı küçük televizyon
    public void Television(int width, int tape, bool faceRight)
    {
        const int h = 54;
        int w = width - 2;
        var c = New(width, BoxHeight, 0f, 0f);
        c.Round(0, Top - 1, w + 2, h + 2, Dark, 3);
        c.Round(1, Top, w, h, Case, 3);
        c.Fill(4, Top, w - 6, 1, CaseLight);
        c.Fill(4, Top + 1, w - 6, 1, PixelCanvas.Hex(0x5E5A70));
        c.Fill(3, Top + h - 3, w - 4, 2, PixelCanvas.Hex(0x2E2B3A));
        foreach (var (x, wide) in new[] { (FaceX(width, faceRight), 42), (TextX(faceRight), TextWidth(width)) })
        {
            c.Round(x, Top + 5, wide, 40, Dark, 3);
            c.Round(x + 1, Top + 6, wide - 2, 38, ScreenEdge, 3);
            c.Round(x + 3, Top + 8, wide - 6, 34, Screen, 3);
            c.Scanlines(x + 3, Top + 9, wide - 6, 33, 0.22f);
            c.Fill(x + 5, Top + 8, 7, 1, Shine);
            c.Fill(x + 4, Top + 9, 1, 4, Shine);
        }
        for (int i = 0; i < 18; i++) c.Fill(w / 2 - 36 + i * 4, Top + h - 5, 2, 2, PixelCanvas.Hex(0x1C1A26)); // hoparlör
        c.Fill(w - 11, Top + h - 6, 4, 3, PixelCanvas.Hex(0xE8505A));

        // Maskeleme bandı: hafif eğri, uçları tırtıklı
        Color32 paper = PixelCanvas.Hex(0xE8DFC4), light = PixelCanvas.Hex(0xF1ECDC), low = PixelCanvas.Hex(0xAEA793), torn = PixelCanvas.Hex(0xC5BEA7);
        int left = TapeX(width, tape, faceRight);
        for (int i = 0; i < tape; i++)
        {
            int d = i * 2 / tape;
            c.Fill(left + i, Top - 6 + d, 1, 11, paper);
            c.Dot(left + i, Top - 6 + d, light);
            c.Dot(left + i, Top + 4 + d, low);
        }
        for (int j = 1; j < 10; j += 2) { c.Dot(left, Top - 6 + j, torn); c.Dot(left + tape - 1, Top - 6 + j, torn); }
        c.Show(image);
    }

    // Yüzün üstünden geçen ekran çizgileri
    public static void Glass(RectTransform rt)
    {
        var c = new PixelCanvas(36, 34);
        for (int j = 1; j < 34; j += 2) c.Fill(0, j, 36, 1, new Color32(0, 0, 0, 56));
        c.Show(PixelCanvas.Image(rt));
    }

    // ---- Oynarken: aynı kasanın küçüğü
    public Vector2 Bubble(int w, int h)
    {
        var c = New(w + 2, h + 2, -1f, -1f);
        c.Round(0, 0, w + 2, h + 2, Dark, 3);
        c.Round(1, 1, w, h, Case, 3);
        c.Fill(4, 1, w - 6, 1, CaseLight);
        c.Round(3, 3, w - 4, h - 4, Screen, 2);
        c.Scanlines(3, 4, w - 4, h - 5, 0.22f);
        c.Show(image);
        return new Vector2(w, h);
    }

    public void Tail()
    {
        var c = New(13, 6, 0f, 0f);
        for (int j = 0; j < 5; j++)
        {
            int v = 4 - j;
            c.Fill(6 - v - 1, j, 2 * v + 3, 1, Dark);
            c.Fill(6 - v, j, 2 * v + 1, 1, Case);
        }
        c.Show(image);
    }

    // ---- Boss balonları: Dev'in çığlığı, Vezir'in çentikli karesi, Yarışçı'nın eğik hızı, Mantar'ın dalgası, Çekirdek'in bozuk yayını
    public Vector2 BossBubble(int boss, Color color, int w, int h)
    {
        var body = new HashSet<(int x, int y)>();
        void Add(int x, int y) => body.Add((x + Margin, y + Margin));
        for (int j = -5; j < h + 5; j++)
            for (int i = -6; i < w + 6; i++)
            {
                bool inside = i >= 0 && i < w && j >= 0 && j < h;
                int a = Mathf.Min(i, w - 1 - i), b = Mathf.Min(j, h - 1 - j);
                switch (boss)
                {
                    case 0:
                        int outX = Mathf.Max(0, -a), outY = Mathf.Max(0, -b);
                        int u = Mathf.Abs((i + 60) % 10 - 5), v = Mathf.Abs((j + 60) % 8 - 4);
                        if ((outY <= u && outX == 0) || (outX <= v && outY == 0)) Add(i, j);
                        break;
                    case 1:
                        if (inside && !(a < 3 && b < 3)) Add(i, j);
                        break;
                    case 2:
                        if (inside) Add(i + (h - j) / 3 - h / 6, j);
                        break;
                    case 3:
                        if (a >= 0 && b >= -2 && a + b >= 5 - (b > 2 ? 9 : 0) && b >= 1.6f * Mathf.Sin(i * 0.42f) - 1f) Add(i, j);
                        break;
                    default:
                        if (inside) Add(i + (j == 3 || j == 4 ? 3 : j >= h - 6 && j <= h - 4 ? -4 : 0), j);
                        break;
                }
            }
        var c = New(w + Margin * 2, h + Margin * 2, -Margin, -Margin);
        Color32 edge = Color.Lerp(color, Color.white, 0.38f);
        Outline(c, body, edge, boss == 4);
        if (boss == 1)
            foreach (int x in new[] { 4, w - 5 }) foreach (int y in new[] { 4, h - 5 }) c.Dot(Margin + x, Margin + y, edge);
        if (boss == 2) // arkasında hız çizgileri
            for (int i = 0; i < h / 5 - 1; i++) c.Fill(Margin - 14 - 5 * (i % 2), Margin + 5 + i * 5, 10 + 5 * (i % 2), 1, edge);
        c.Show(image);
        return new Vector2(w, h);
    }

    private static void Outline(PixelCanvas c, HashSet<(int x, int y)> body, Color32 edge, bool ghosts)
    {
        var rim = new HashSet<(int x, int y)>();
        foreach (var (x, y) in body)
            for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++)
                if (!body.Contains((x + i, y + j))) rim.Add((x + i, y + j));
        foreach (var (x, y) in rim)
            foreach (var (i, j) in new[] { (-1, 0), (1, 0), (0, -1), (0, 1) }) c.Dot(x + i, y + j, Dark);
        if (ghosts)
        {
            foreach (var (x, y) in rim) c.Dot(x - 2, y, PixelCanvas.Hex(0xE8505A));
            foreach (var (x, y) in rim) c.Dot(x + 2, y, PixelCanvas.Hex(0x4E8CF0));
        }
        foreach (var (x, y) in body) c.Dot(x, y, BossInk);
        foreach (var (x, y) in rim) c.Dot(x, y, edge);
    }

    // Boss balonunun ucu: üst satırları gövdenin içinde kalır ve kenarını örter
    public void BossTail(Color color)
    {
        const int inBody = (int)TailOverlap;
        var c = New(13, inBody + 11, 0f, 0f);
        Color32 edge = Color.Lerp(color, Color.white, 0.38f);
        for (int j = 0; j < inBody + 9; j++)
        {
            int v = Mathf.Min(3, (inBody + 8 - j) / 2);
            if (j > inBody)
            {
                c.Fill(6 - v - 2, j, 2 * v + 5, 1, Dark);
                c.Fill(6 - v - 1, j, 2 * v + 3, 1, edge);
            }
            if (j < inBody + 8) c.Fill(6 - v, j, 2 * v + 1, 1, BossInk);
        }
        c.Dot(6, inBody + 9, Dark);
        c.Show(image);
    }
}
