using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Evdeki küçük etkileşim (5d): E ile eşya kare kare kıpırdar. Ödülü yoktur.
// Sıra: start kareleri → loop (loopTime kadar, 0 ise yeniden E'ye basılana kadar) → end kareleri → bekleme karesi.
public class HomeToy : Interactable
{
    [System.Serializable]
    public class Layer
    {
        public SpriteRenderer body, glow;
        public Sprite[] frames, glowFrames;
        public int offset; // yarış arabası: turun içinde biraz geri kalıp yetişir

        public void Show(int i)
        {
            if (offset != 0 && i >= 0) i = (i + Mathf.RoundToInt(offset * Mathf.Sin(i * 2f * Mathf.PI / frames.Length)) + frames.Length) % frames.Length;
            Set(body, frames, i);
            Set(glow, glowFrames, i);
        }

        private static void Set(SpriteRenderer sr, Sprite[] list, int i)
        {
            if (sr != null) sr.sprite = i >= 0 && i < list.Length ? list[i] : null;
        }
    }

    // Eşyadan çıkan buhar, köpük, nota, su, toz
    [System.Serializable]
    public class Puff
    {
        public Sprite[] frames;
        public Vector2 at, speed;
        public float spread;
        public float every;  // döngü sürerken bu aralıkla; 0: yalnız "frame" karesinde
        public int frame, count;
    }

    [SerializeField] private Rect zone;            // eşyanın yerdeki alanı (dünya)
    [SerializeField] private Layer[] layers;
    [SerializeField] private Puff[] puffs;
    [SerializeField] private Material puffMaterial;
    [SerializeField] private int idle;             // bekleme karesi (-1: görünmez)
    [SerializeField] private int[] start, loop, end;
    [SerializeField] private int[] rest;           // beklerken dönen kareler (rüzgâr, uyuyan kedi)
    [SerializeField] private float restFps = 5f;
    [SerializeField] private float puffLife = HomePuff.Life; // saniye
    [SerializeField] private float fps = 12f, loopFps = 12f, loopTime;
    [SerializeField] private bool stays;           // E'ye yeniden basılana kadar öyle kalır
    [SerializeField] private bool closeOnLeave;    // çocuk uzaklaşınca kendiliğinden kapanır
    [SerializeField] private bool ramp;            // döngü yavaş başlar, yavaş biter
    [SerializeField] private Light2D[] lights;     // ilk karede yanar, "darkFrame" karesinde söner
    [SerializeField] private int darkFrame = 2;
    [SerializeField] private AudioClip sound;
    [SerializeField] private float soundEvery;     // döngü sürerken bu aralıkla yeniden çalar; 0: yalnız E'de

    private enum State { Idle, Busy, On }
    private State state;
    private bool stop;
    private float[] full;

    public static Vector3 Closest(Rect r, Vector3 p) => new Vector3(Mathf.Clamp(p.x, r.xMin, r.xMax), Mathf.Clamp(p.y, r.yMin, r.yMax), p.z);

    protected override Vector3 ClosestPoint(Vector3 from) => Closest(zone, from);
    protected override bool WorksAlone => true;
    protected override bool CanReach() => !HomeCargo.Carrying && (stays || state == State.Idle);

    private void Start()
    {
        full = new float[lights.Length];
        for (int i = 0; i < full.Length; i++) full[i] = lights[i].intensity;
        Show(idle);
    }

    protected override void Interact()
    {
        if (state == State.Busy) return;
        Sfx.Play(sound);
        if (state == State.On) stop = true;
        else StartCoroutine(Run());
    }

    protected override void NearChanged(bool near)
    {
        if (!near && closeOnLeave && state != State.Idle) stop = true;
    }

    // Beklerken kendi hâlinde kıpırdar; herkes başka yerinden başlar
    private void LateUpdate()
    {
        if (state != State.Idle || rest.Length == 0) return;
        int i = rest[(int)(Time.time * restFps + Mathf.Abs(transform.position.x) * 1.7f) % rest.Length];
        foreach (var l in layers) l.Show(i);
    }

    private void Show(int frame)
    {
        foreach (var l in layers) l.Show(frame);
        for (int i = 0; i < lights.Length; i++) lights[i].intensity = full[i] * (1f - Mathf.Clamp01(frame / (float)darkFrame));
        foreach (var p in puffs)
            if (p.every <= 0f && p.frame == frame) Emit(p);
    }

    private IEnumerator Run()
    {
        stop = false;
        state = State.Busy;
        yield return Play(start);
        if (stays) state = State.On;
        if (loop.Length > 0) yield return Loop();
        else if (stays) yield return new WaitUntil(() => stop);
        state = State.Busy;
        yield return Play(end);
        Show(idle);
        state = State.Idle;
    }

    private IEnumerator Play(int[] frames)
    {
        foreach (int f in frames)
        {
            Show(f);
            yield return new WaitForSeconds(1f / fps);
        }
    }

    private IEnumerator Loop()
    {
        var next = new float[puffs.Length];
        float t = 0f, step = 0f;
        int shown = -1;
        float again = start.Length > 0 ? 0f : soundEvery;
        while (true)
        {
            int n = (int)step;
            if (n != shown)
            {
                // Süre dolunca turun sonunu bekler: hareket yarıda kesilmez
                if (n % loop.Length == 0 && n > 0 && !stays && t >= loopTime) yield break;
                shown = n;
                Show(loop[n % loop.Length]);
            }
            if (stays && stop) yield break;
            if (soundEvery > 0f && t >= again && (stays || t < loopTime - 0.1f)) { again = t + soundEvery; Sfx.Play(sound); }
            for (int i = 0; i < puffs.Length; i++)
            {
                if (puffs[i].every <= 0f || t < next[i]) continue;
                next[i] = t + puffs[i].every * Random.Range(0.7f, 1.3f);
                Emit(puffs[i]);
            }
            yield return null;
            t += Time.deltaTime;
            float speed = ramp ? Mathf.Clamp(Mathf.Min(t, loopTime - t) / 1.2f, 0.3f, 1f) : 1f;
            step = Mathf.Min(step + Time.deltaTime * loopFps * speed, n + 1); // takılmada kare atlamaz
        }
    }

    private void Emit(Puff p)
    {
        for (int i = 0; i < Mathf.Max(1, p.count); i++)
            HomePuff.Spawn(transform, p.frames, puffMaterial, p.at + new Vector2(Random.Range(-p.spread, p.spread), 0f),
                p.speed + new Vector2(Random.Range(-0.5f, 0.5f), Random.Range(-0.25f, 0.25f)) * p.speed.magnitude, puffLife);
    }
}
