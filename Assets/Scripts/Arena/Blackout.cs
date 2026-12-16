using System.Collections.Generic;
using UnityEngine;

// Elektrik kesintisi özel raundu (GDD 0.57): ekran kararır, sadece oyuncunun çevresi aydınlık kalır.
// Düşmanlar karanlıkta kendi renklerinde iki küçük göz gibi parlar. Mermiler ve oyuncu karartmanın üstündedir.
// Karartma oyuncuyu izleyen büyük bir sprite: ortası delik (yumuşak kenarlı), dışı neredeyse siyah.
public class Blackout : MonoBehaviour
{
    const int OverlayOrder = 6;       // düşmanların (5) üstünde, düşman mermisi (8) ve oyuncunun (10) altında
    const int EyeOrder = 7;
    const float Size = 64f;           // karartmanın kapladığı alan (birim)
    const float HoleRadius = 4.5f, HoleSoft = 2.2f, Darkness = 0.93f, Fade = 0.6f;

    public static bool Active { get; private set; }

    private SpriteRenderer overlay;
    private Sprite holeSprite;
    private Transform player;
    private float level, targetLevel;
    private readonly Dictionary<Enemy, (SpriteRenderer a, SpriteRenderer b)> eyes = new Dictionary<Enemy, (SpriteRenderer, SpriteRenderer)>();
    private readonly List<Enemy> gone = new List<Enemy>();

    public void Begin()
    {
        Active = true;
        targetLevel = 1f;
        var p = FindAnyObjectByType<PlayerHealth>();
        player = p != null ? p.transform : null;
        if (overlay == null) BuildOverlay();
    }

    public void End()
    {
        Active = false;
        targetLevel = 0f;
    }

    private void OnDestroy()
    {
        Active = false;
        if (holeSprite != null) Destroy(holeSprite.texture);
    }

    private void BuildOverlay()
    {
        var fx = ArenaFx.Instance;
        if (fx == null) return;
        const int res = 256;
        var tex = new Texture2D(res, res, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
        var px = new Color32[res * res];
        float unitsPerPx = Size / res;
        for (int y = 0; y < res; y++)
            for (int x = 0; x < res; x++)
            {
                float d = new Vector2(x - res / 2f + 0.5f, y - res / 2f + 0.5f).magnitude * unitsPerPx;
                float a = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((d - HoleRadius) / HoleSoft)) * Darkness;
                // Hafif tarama çizgisi: CRT hissi
                if (y % 4 == 0) a = Mathf.Min(1f, a + 0.03f);
                px[y * res + x] = new Color32(0, 0, 0, (byte)(a * 255));
            }
        tex.SetPixels32(px);
        tex.Apply();
        holeSprite = Sprite.Create(tex, new Rect(0, 0, res, res), new Vector2(0.5f, 0.5f), res / Size);
        overlay = fx.MakeMarker(false, Color.white, 0.5f, OverlayOrder); // ArenaFx'in malzemesi için
        overlay.sprite = holeSprite;
        overlay.transform.localScale = Vector3.one;
        overlay.gameObject.name = "Blackout";
        overlay.color = new Color(1f, 1f, 1f, 0f);
    }

    private void LateUpdate()
    {
        if (overlay == null) return;
        level = Mathf.MoveTowards(level, targetLevel, Time.deltaTime / Fade);
        overlay.enabled = level > 0f;
        overlay.color = new Color(1f, 1f, 1f, level);
        if (player != null) overlay.transform.position = player.position;
        UpdateEyes();
    }

    // Her düşmanın üstünde, kendi renginde iki küçük parlak nokta (karanlıkta da nereden geldikleri görülsün)
    private void UpdateEyes()
    {
        var fx = ArenaFx.Instance;
        if (level > 0f && fx != null)
            foreach (var e in Enemy.Active)
            {
                if (e == null || !e.IsAlive || eyes.ContainsKey(e)) continue;
                eyes[e] = (fx.MakeMarker(false, Color.white, 0.07f, EyeOrder), fx.MakeMarker(false, Color.white, 0.07f, EyeOrder));
            }
        gone.Clear();
        foreach (var kv in eyes)
        {
            Enemy e = kv.Key;
            var (a, b) = kv.Value;
            if (e == null || !e.IsAlive || !e.gameObject.activeInHierarchy || level <= 0f)
            {
                if (a != null) Destroy(a.gameObject);
                if (b != null) Destroy(b.gameObject);
                gone.Add(e);
                continue;
            }
            float s = e.BodyScale * (e.IsGuardian ? 2f : 1f);
            Vector2 pos = (Vector2)e.transform.position + new Vector2(0f, 0.12f * s);
            Color c = Color.Lerp(e.ColorType.ToColor(), Color.white, 0.35f);
            c.a = level * (0.75f + 0.25f * Mathf.Sin(Time.time * 6f + (e.GetHashCode() & 63)));
            a.transform.position = pos + new Vector2(-0.13f * s, 0f);
            b.transform.position = pos + new Vector2(0.13f * s, 0f);
            a.transform.localScale = b.transform.localScale = Vector3.one * 0.14f * s;
            a.color = b.color = c;
        }
        foreach (var e in gone) eyes.Remove(e);
    }
}
