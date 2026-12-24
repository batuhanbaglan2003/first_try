using System.Collections;
using UnityEngine;
using UnityEngine.UI;

// Bozulan yayın: ekranın o anki görüntüsünü alır, satır satır dalgalandırır, renklerini ayırır ve yukarı kaydırır.
// Gerçek evden öbür boyuta geçerken (HomePull → HomeGuide). Karıncalanması TvFeel.Static'te.
[RequireComponent(typeof(CanvasRenderer))]
public class ScreenWave : MaskableGraphic
{
    private const int Rows = 135;        // 270 satırlık görüntüde ikişer satır
    private const float Seam = 0.05f;    // kayan görüntünün iki ucu arasındaki koyu bant

    private static ScreenWave current;

    private Texture2D picture;
    private Rect area;                   // görüntünün ekrandaki yeri, piksel
    private float power, roll, alpha = 1f;

    public override Texture mainTexture => picture != null ? picture : base.mainTexture;

    // Görüntüyü alır; kare çizilince biter
    public static IEnumerator Take()
    {
        yield return new WaitForEndOfFrame();
        Hide();
        var go = new GameObject("ScreenWave");
        var canvas = go.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 998; // karıncalanmanın ve TV kasasının altında
        var rt = new GameObject("Picture", typeof(RectTransform)).GetComponent<RectTransform>();
        rt.SetParent(go.transform, false);
        rt.anchorMin = Vector2.zero;
        rt.anchorMax = Vector2.one;
        rt.offsetMin = rt.offsetMax = Vector2.zero;
        current = rt.gameObject.AddComponent<ScreenWave>();
        current.raycastTarget = false;
        bool glass = CrtEffect.Instance != null && CrtEffect.Instance.isActiveAndEnabled;
        Rect o = glass ? CrtEffect.Opening : new Rect(0f, 0f, 1f, 1f);
        int x = Mathf.RoundToInt(o.xMin * Screen.width), y = Mathf.RoundToInt(o.yMin * Screen.height);
        int w = Mathf.Min(Screen.width - x, Mathf.RoundToInt(o.width * Screen.width)), h = Mathf.Min(Screen.height - y, Mathf.RoundToInt(o.height * Screen.height));
        current.area = new Rect(x, y, w, h);
        current.picture = new Texture2D(w, h, TextureFormat.RGB24, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
        current.picture.ReadPixels(current.area, 0, 0);
        current.picture.Apply(false);
        current.SetMaterialDirty();
    }

    // power 0-1: dalganın gücü; roll: görüntü kaç ekran boyu kaydı
    public static void Set(float power, float roll)
    {
        if (current == null) return;
        current.power = Mathf.Clamp01(power);
        current.roll = roll;
    }

    // Alınan görüntü alttaki sahnenin üstünde erir
    public static void Fade(float alpha)
    {
        if (current != null) current.alpha = Mathf.Clamp01(alpha);
    }

    public static void Hide()
    {
        if (current != null) Destroy(current.transform.parent.gameObject);
        current = null;
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        if (picture != null) Destroy(picture);
    }

    private void Update()
    {
        canvasRenderer.SetAlpha(GamePause.IsPaused ? 0f : alpha); // duraklatma menüsünü örtmesin
        SetVerticesDirty();
    }

    protected override void OnPopulateMesh(VertexHelper vh)
    {
        vh.Clear();
        if (picture == null) return;
        Layer(vh, 0f, Color.white);
        if (power < 0.02f) return;
        Layer(vh, 1f, new Color(1f, 0.25f, 0.3f, 0.4f * power));
        Layer(vh, -1f, new Color(0.25f, 0.85f, 1f, 0.4f * power));
    }

    // side: renk kaymasının yönü (0 asıl görüntü)
    private void Layer(VertexHelper vh, float side, Color tint)
    {
        Vector2 zero = rectTransform.rect.min;
        Vector2 unit = new Vector2(rectTransform.rect.width / Screen.width, rectTransform.rect.height / Screen.height);
        float pixel = Mathf.Max(1f, Mathf.Round(Screen.height / 270f)), time = Time.time;
        for (int i = 0; i < Rows; i++)
        {
            float y0 = (float)i / Rows, y1 = (float)(i + 1) / Rows;
            float wave = 11f * Mathf.Sin(y0 * 9f + time * 7f) + 5f * Mathf.Sin(y0 * 31f - time * 13f);
            if (Mathf.PerlinNoise(y0 * 14f, time * 5f) > 0.72f) wave += 16f; // arada kopan satırlar
            float off = Mathf.Round(wave * power + side * 5f * power) * pixel / area.width;
            float v0 = y0 - roll, v1 = y1 - roll;
            Color c = tint;
            if (roll != 0f && Mathf.Repeat(v0, 1f) > 1f - Seam) c = new Color(c.r * 0.15f, c.g * 0.15f, c.b * 0.18f, c.a);
            int n = vh.currentVertCount;
            float left = zero.x + area.xMin * unit.x, right = zero.x + area.xMax * unit.x;
            float low = zero.y + (area.yMin + y0 * area.height) * unit.y, high = zero.y + (area.yMin + y1 * area.height) * unit.y;
            vh.AddVert(new Vector3(left, low), c, new Vector2(-off, v0));
            vh.AddVert(new Vector3(left, high), c, new Vector2(-off, v1));
            vh.AddVert(new Vector3(right, high), c, new Vector2(1f - off, v1));
            vh.AddVert(new Vector3(right, low), c, new Vector2(1f - off, v0));
            vh.AddTriangle(n, n + 1, n + 2);
            vh.AddTriangle(n, n + 2, n + 3);
        }
    }
}
