using UnityEngine;
using UnityEngine.UI;

// Kodla çizilen arayüz parçaları için küçük tuval (konuşma kutusu, balonlar, boss barı). Sol üst köşe (0,0), y aşağı doğru.
public class PixelCanvas
{
    public readonly int W, H;
    public readonly Color32[] Pixels;
    private readonly Texture2D texture;

    public PixelCanvas(int w, int h)
    {
        W = w;
        H = h;
        Pixels = new Color32[w * h];
        texture = new Texture2D(w, h, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
    }

    public static Color32 Hex(int rgb) => new Color32((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb, 255);

    public void Dot(int x, int y, Color32 c)
    {
        if (x >= 0 && y >= 0 && x < W && y < H) Pixels[(H - 1 - y) * W + x] = c;
    }

    public void Fill(int x, int y, int w, int h, Color32 c)
    {
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) Dot(x + i, y + j, c);
    }

    // Köşeleri r piksel kırpılmış dolgu
    public void Round(int x, int y, int w, int h, Color32 c, int r)
    {
        for (int j = 0; j < h; j++)
        {
            int i = Mathf.Max(0, r - Mathf.Min(j, h - 1 - j));
            Fill(x + i, y + j, w - 2 * i, 1, c);
        }
    }

    // Tüp ekranın yatay çizgileri: iki satırda bir koyulaşır
    public void Scanlines(int x, int y, int w, int h, float dark)
    {
        for (int j = 0; j < h; j += 2)
            for (int i = 0; i < w; i++)
            {
                int at = (H - 1 - y - j) * W + x + i;
                Pixels[at] = Color32.Lerp(Pixels[at], new Color32(0, 0, 0, 255), dark);
            }
    }

    // Resme basar; boyu resmin boyu olur
    public void Show(RawImage image)
    {
        texture.SetPixels32(Pixels);
        texture.Apply(false);
        image.texture = texture;
    }

    public void Release() => Object.Destroy(texture);

    public static RawImage Image(RectTransform rt)
    {
        var image = rt.gameObject.AddComponent<RawImage>();
        image.raycastTarget = false;
        return image;
    }
}
