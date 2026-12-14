using System.Collections.Generic;
using UnityEngine;

// Tüpten boss kapısına yerde uzanan kablo (GDD 12): tüp doldukça kendi renginde kapıya doğru yanar.
// Dört kablo da kapıya ulaşınca kapı açıktır. Dolu kablonun üstünden ışık atımları akar.
public class TubeCable : MonoBehaviour
{
    const float Width = 2f / 16f;          // 2 piksel
    const float PulseEvery = 1.2f, PulseLength = 0.6f, PulseSpeed = 9f;

    [SerializeField] private Tube tube;
    [SerializeField] private Vector2[] points;  // dünya koordinatı, tüpten kapıya
    [SerializeField] private Sprite square;
    [SerializeField] private Material litMaterial;

    private readonly List<SpriteRenderer> lit = new List<SpriteRenderer>();
    private readonly List<float> segStart = new List<float>();
    private readonly List<float> segLength = new List<float>();
    private SpriteRenderer pulse;
    private float total, shownLength, pulseT;

    private void Start()
    {
        Color c = tube.Color.ToColor();
        for (int i = 0; i + 1 < points.Length; i++)
        {
            float len = Vector2.Distance(points[i], points[i + 1]);
            segStart.Add(total);
            segLength.Add(len);
            total += len;
            // Sönük taban: rengin koyusu
            var dim = Segment("Dim" + i, Color.Lerp(new Color(0.06f, 0.07f, 0.1f), c, 0.22f), -6, null);
            Place(dim.transform, points[i], points[i + 1], 1f);
            lit.Add(Segment("Lit" + i, c, -5, litMaterial));
        }
        pulse = Segment("Pulse", Color.Lerp(c, Color.white, 0.6f), -4, litMaterial);
        pulse.enabled = false;
        shownLength = total * tube.ShownRatio;
    }

    private SpriteRenderer Segment(string name, Color color, int order, Material mat)
    {
        var go = new GameObject(name);
        go.transform.SetParent(transform, false);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = square;
        sr.color = color;
        sr.sortingOrder = order;
        if (mat != null) sr.sharedMaterial = mat;
        return sr;
    }

    // a'dan b'ye k oranında uzanan çizgi (köşelerde boşluk kalmasın diye yarım genişlik uzatılır)
    private static void Place(Transform t, Vector2 a, Vector2 b, float k)
    {
        Vector2 d = b - a;
        float len = d.magnitude * k;
        if (len <= 0.0001f) { t.localScale = Vector3.zero; return; }
        Vector2 dir = d.normalized;
        t.position = a + dir * len / 2f;
        t.rotation = Quaternion.Euler(0, 0, Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg);
        t.localScale = new Vector3(len + Width, Width, 1f);
    }

    private void Update()
    {
        // Doluluk yüklenirken kablo da akarak ilerler
        float goal = total * tube.ShownRatio;
        shownLength = Mathf.MoveTowards(shownLength, goal, total * 1.5f * Time.deltaTime);
        for (int i = 0; i < lit.Count; i++)
        {
            float k = Mathf.Clamp01((shownLength - segStart[i]) / segLength[i]);
            lit[i].enabled = k > 0f;
            if (k > 0f) Place(lit[i].transform, points[i], points[i + 1], k);
        }

        // Yanan kısımda kapıya doğru akan kısa parlak atım
        pulseT += Time.deltaTime;
        float head = (pulseT % PulseEvery) * PulseSpeed;
        bool show = shownLength > 0.5f && head < shownLength + PulseLength;
        pulse.enabled = show;
        if (!show) return;
        float from = Mathf.Max(0f, head - PulseLength), to = Mathf.Min(head, shownLength);
        if (to <= from) { pulse.enabled = false; return; }
        Vector2 a = PointAt(from), b = PointAt(to);
        // Atım bir köşeyi dönüyorsa sadece baştaki parçası çizilir
        int sa = SegmentOf(from), sb = SegmentOf(to);
        if (sa != sb) b = points[sa + 1];
        Place(pulse.transform, a, b, 1f);
    }

    private int SegmentOf(float dist)
    {
        for (int i = 0; i < segStart.Count; i++)
            if (dist <= segStart[i] + segLength[i]) return i;
        return segStart.Count - 1;
    }

    private Vector2 PointAt(float dist)
    {
        int i = SegmentOf(dist);
        float k = segLength[i] > 0f ? Mathf.Clamp01((dist - segStart[i]) / segLength[i]) : 0f;
        return Vector2.Lerp(points[i], points[i + 1], k);
    }
}
