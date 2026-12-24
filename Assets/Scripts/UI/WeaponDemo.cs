using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

// Silah menüsündeki canlı gösterim: çocuk seçili silahla iki düşmana ateş eder. Hasar, hız, yelpaze, patlama
// WeaponData'dan okunur; görüntü oyunun kendi mermi ve isabet kareleridir. Oyuna etkisi yoktur.
public class WeaponDemo : MonoBehaviour
{
    private class Shot
    {
        public RectTransform rt;
        public Image image;
        public Vector2 pos, velocity;
        public float age;
        public bool back, burst;
        public int hits;
        public float mark = -1f; // Dolan Top: atıldığı, Yapışkan Bomba: yapıştığı an
        public int bounces;
        public Image lamp;
    }

    const float Unit = 16f, SpeedScale = 0.55f, W = 122f, H = 52f;
    static readonly Vector2 Hero = new Vector2(16f, -28f), Muzzle = new Vector2(32f, -30f);
    static readonly Vector2[] EnemyAt = { new Vector2(84f, -30f), new Vector2(106f, -20f) };

    private readonly List<Shot> shots = new List<Shot>();
    private readonly Image[] enemies = new Image[2];
    private readonly float[] flash = new float[2];
    private readonly Image[] line = new Image[8];
    private RectTransform layer;
    private Image gun;
    private Sprite[] enemyFrames;
    private WeaponData weapon;
    private float cooldown, time, lineTime;
    private float mineWalk;

    public void Build(Sprite hero, Sprite[] enemy)
    {
        enemyFrames = enemy;
        gameObject.AddComponent<RectMask2D>();
        for (int i = 0; i < 2; i++) enemies[i] = Add(transform, enemy[0], EnemyAt[i]);
        layer = Ui.Stretch(transform, "Shots");
        for (int i = 0; i < line.Length; i++) { line[i] = Add(layer, null, Vector2.zero); line[i].enabled = false; }
        Add(transform, hero, Hero);
        gun = Add(transform, null, Muzzle);
    }

    private static Image Add(Transform parent, Sprite sprite, Vector2 at)
    {
        var rt = Ui.Rect(parent, "Part", new Vector2(0f, 1f), at, sprite != null ? sprite.rect.size : Vector2.one);
        rt.pivot = new Vector2(0.5f, 0.5f);
        var image = Ui.Image(rt, sprite, Color.white);
        SetSprite(image, sprite);
        return image;
    }

    private static void SetSprite(Image image, Sprite s)
    {
        image.sprite = s;
        if (s == null) return;
        image.rectTransform.sizeDelta = s.rect.size;
        image.rectTransform.pivot = s.pivot / s.rect.size; // kareler farklı boyda kesilir, sabit nokta pivottur
    }

    public void Show(WeaponData w)
    {
        if (weapon == w) return;
        weapon = w;
        foreach (var s in shots) Destroy(s.rt.gameObject);
        shots.Clear();
        foreach (var l in line) l.enabled = false;
        SetSprite(gun, w.heldSprite);
        gun.color = w.DisplayColor;
        gun.rectTransform.anchoredPosition = Hero + new Vector2(11f, -2f);
        cooldown = 0.25f;
        time = lineTime = mineWalk = 0f;
    }

    private void Update()
    {
        if (weapon == null) return;
        float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
        time += dt;
        cooldown -= dt;
        for (int i = 0; i < 2; i++)
        {
            flash[i] = Mathf.Max(0f, flash[i] - dt);
            SetSprite(enemies[i], enemyFrames[(int)(time * 4f + i) % enemyFrames.Length]);
            enemies[i].color = flash[i] > 0f ? Color.white : weapon.colored ? weapon.DisplayColor : new Color(0.72f, 0.72f, 0.8f);
            float shake = flash[i] > 0f ? Mathf.Sin(time * 60f + i) * 1.5f : 0f;
            enemies[i].rectTransform.anchoredPosition = EnemyAt[i] + new Vector2(Mathf.Round(shake) - (weapon.kind == WeaponKind.Mine && i == 0 ? mineWalk : 0f), 0f);
        }
        switch (weapon.kind)
        {
            case WeaponKind.Beam: Beam(); break;
            case WeaponKind.Arc: Arc(dt); break;
            case WeaponKind.Mine: Mine(dt); break;
            default: if (cooldown <= 0f) Fire(); break;
        }
        if (weapon.zapRange > 0f && (lineTime -= dt) <= 0.1f) foreach (var l in line) l.enabled = false;
        for (int i = shots.Count - 1; i >= 0; i--)
            if (!Step(shots[i], dt)) { Destroy(shots[i].rt.gameObject); shots.RemoveAt(i); }
    }

    private Shot Spawn(Vector2 at, Vector2 velocity, Sprite sprite, bool burst = false)
    {
        var image = Add(layer, sprite, at);
        image.color = weapon.DisplayColor;
        if (sprite == null) image.rectTransform.sizeDelta = weapon.bulletSize;
        var s = new Shot { image = image, rt = image.rectTransform, pos = at, velocity = velocity, burst = burst };
        shots.Add(s);
        return s;
    }

    private void Fire()
    {
        cooldown = Mathf.Max(0.07f, weapon.fireInterval) * 1.3f;
        if (weapon.chargeTime > 0f) cooldown = weapon.chargeTime + 1.1f;
        else if (weapon.zapRange > 0f) cooldown = 3.4f;
        else if (weapon.stickTime > 0f) cooldown = weapon.stickTime + 1.3f;
        else if (weapon.bounces > 0) cooldown = 1.7f;
        int n = Mathf.Max(1, weapon.projectiles);
        for (int i = 0; i < n; i++)
        {
            float angle = (i - (n - 1) / 2f) * weapon.spreadAngle + Random.Range(-weapon.randomSpread, weapon.randomSpread);
            if (weapon.homingTurn > 0f) angle += 50f; // roket yukarı çıkar, hedefe döner
            if (weapon.bounces > 0) angle -= 24f;     // disk duvara doğru
            float speed = weapon.bulletSpeed * Unit * (weapon.zapRange > 0f ? 0.75f : SpeedScale) * (1f + Random.Range(-weapon.speedJitter, weapon.speedJitter));
            Spawn(Muzzle, Quaternion.Euler(0, 0, angle) * Vector3.right * speed, weapon.bulletFrames.Length > 0 ? weapon.bulletFrames[0] : weapon.bulletSprite);
        }
        gun.rectTransform.anchoredPosition = Hero + new Vector2(9f, -2f);
    }

    private bool Step(Shot s, float dt)
    {
        s.age += dt;
        if (s.burst)
        {
            int f = (int)(s.age / Mathf.Max(0.03f, weapon.hitFrameTime));
            if (f >= weapon.hitFrames.Length) return false;
            SetSprite(s.image, weapon.hitFrames[f]);
            return true;
        }
        if (weapon.stickTime > 0f && s.mark >= 0f) return Stuck(s);
        if (weapon.chargeTime > 0f && s.mark < 0f)
        {
            // Dolan Top: namluda büyür, dolunca gider
            float k = Mathf.Clamp01(s.age / weapon.chargeTime);
            SetSprite(s.image, weapon.bulletFrames[Bullet.ChargeSize(k) * 2 + (int)(s.age * 12f) % 2]);
            if (weapon.chargeFrames.Length > 0) SetSprite(gun, weapon.chargeFrames[Mathf.RoundToInt(k * (weapon.chargeFrames.Length - 1))]);
            gun.rectTransform.anchoredPosition = Hero + new Vector2(11f, -2f);
            s.rt.anchoredPosition = Muzzle + new Vector2(Mathf.Round(2f + 6f * k), 0f);
            if (k < 1f) return true;
            s.mark = s.age;
            s.pos = s.rt.anchoredPosition;
            SetSprite(gun, weapon.RestSprite);
            gun.rectTransform.anchoredPosition = Hero + new Vector2(8f, -2f);
            return true;
        }
        if (s.age > 0.05f + Mathf.Max(0f, s.mark)) gun.rectTransform.anchoredPosition = Hero + new Vector2(11f, -2f);
        if (weapon.homingTurn > 0f && s.age > 0.12f)
        {
            float want = Vector2.SignedAngle(Vector2.right, EnemyAt[1] - s.pos), now = Vector2.SignedAngle(Vector2.right, s.velocity);
            s.velocity = Quaternion.Euler(0, 0, Mathf.MoveTowardsAngle(now, want, 260f * dt)) * Vector3.right * s.velocity.magnitude;
        }
        if (weapon.returnDistance > 0f && !s.back && s.pos.x > W - 12f) { s.back = true; s.hits = 0; s.velocity = -s.velocity; }
        s.pos += s.velocity * dt;
        if (weapon.bounces > 0)
        {
            bool x = s.pos.x > W - 6f && s.velocity.x > 0f || s.pos.x < 6f && s.velocity.x < 0f;
            bool y = s.pos.y > -6f && s.velocity.y > 0f || s.pos.y < 6f - H && s.velocity.y < 0f;
            if (x || y)
            {
                if (s.bounces++ >= weapon.bounces) return false;
                s.velocity = new Vector2(x ? -s.velocity.x : s.velocity.x, y ? -s.velocity.y : s.velocity.y);
                s.hits = 0;
            }
        }
        s.rt.anchoredPosition = new Vector2(Mathf.Round(s.pos.x), Mathf.Round(s.pos.y));
        bool spin = weapon.returnDistance > 0f, upright = weapon.chargeTime > 0f || weapon.bounces > 0 || weapon.zapRange > 0f || weapon.stickTime > 0f;
        s.rt.localRotation = Quaternion.Euler(0, 0, upright ? 0f : spin ? s.age * 900f : Vector2.SignedAngle(Vector2.right, s.velocity));
        if (weapon.bulletFrames.Length > 0)
        {
            int f = (int)(s.age / Mathf.Max(0.02f, weapon.bulletFrameTime)), all = weapon.bulletFrames.Length;
            SetSprite(s.image, weapon.bulletFrames[weapon.chargeTime > 0f ? all - 2 + f % 2 : weapon.stickTime > 0f ? f % 2 : f % all]);
        }
        if (weapon.zapRange > 0f) return Zap(s);
        if (weapon.fadeOut) s.image.color = new Color(s.image.color.r, s.image.color.g, s.image.color.b, 1f - Mathf.Clamp01(s.age / (weapon.lifetime / SpeedScale)));
        for (int i = 0; i < 2; i++)
        {
            if ((s.hits & (1 << i)) != 0 || Mathf.Abs(s.pos.x - EnemyAt[i].x) > 8f || Mathf.Abs(s.pos.y - EnemyAt[i].y) > 13f) continue;
            s.hits |= 1 << i;
            if (weapon.stickTime > 0f)
            {
                s.mark = s.age;
                s.lamp = Add(s.rt, weapon.bulletFrames[3], Vector2.zero);
                return true;
            }
            Hit(i, s.pos);
            if (spin || weapon.maxHits > 1 || weapon.chargeTime > 0f || weapon.bounces > 0) continue;
            return false;
        }
        if (s.back && s.pos.x < Muzzle.x) return false;
        return s.pos.x < W + 10f && s.pos.x > -10f && (!weapon.fadeOut || s.age < weapon.lifetime / SpeedScale);
    }

    private void Hit(int enemy, Vector2 at)
    {
        flash[enemy] = 0.08f;
        if (weapon.explosionRadius > 0f) flash[1 - enemy] = 0.08f;
        if (weapon.hitFrames.Length > 0) Spawn(at, Vector2.zero, weapon.hitFrames[0], burst: true);
    }

    // Yapışkan Bomba: ilk düşmanda durur, lambası hızlanır, patlar
    private bool Stuck(Shot s)
    {
        float t = s.age - s.mark;
        SetSprite(s.image, weapon.bulletFrames[2]);
        SetSprite(s.lamp, weapon.bulletFrames[(int)(t * (5f + 9f * t)) % 2 == 0 ? 4 : 3]);
        var lamp = s.lamp.rectTransform; // iki çizimin tuvali ortak: lamba bombanın sabit noktasına oturur
        lamp.anchorMin = lamp.anchorMax = s.rt.pivot;
        lamp.anchoredPosition = Vector2.zero;
        if (t < weapon.stickTime) return true;
        Hit(0, s.pos);
        return false;
    }

    // Elektrik Küresi: yakınındaki düşmanlara kısa arklar
    private bool Zap(Shot s)
    {
        if (lineTime <= 0f)
        {
            lineTime = 0.2f;
            for (int e = 0; e < 2; e++)
            {
                bool near = Vector2.Distance(s.pos, EnemyAt[e]) < weapon.zapRange * Unit;
                Vector2 from = s.pos;
                for (int i = 0; i < 4; i++)
                {
                    Vector2 to = Vector2.Lerp(s.pos, EnemyAt[e], (i + 1) / 4f) + (i < 3 ? new Vector2(Random.Range(-3f, 3f), Random.Range(-5f, 5f)) : Vector2.zero);
                    Segment(e * 4 + i, from, to, 2f, i % 2 == 0 ? Color.white : weapon.DisplayColor, near);
                    from = to;
                }
                if (near) flash[e] = 0.08f;
            }
        }
        return s.pos.x < W + 8f;
    }

    // Lazer: 1,2 sn yanar, 0,5 sn durur
    private void Beam()
    {
        bool on = time % 1.7f < 1.2f;
        Segment(0, Muzzle, new Vector2(W, Muzzle.y), 4f, weapon.DisplayColor, on);
        Segment(1, Muzzle, new Vector2(W, Muzzle.y), 2f, Color.white, on);
        if (!on || cooldown > 0f) return;
        cooldown = 0.16f;
        Hit(0, new Vector2(EnemyAt[0].x, Muzzle.y));
        Hit(1, new Vector2(EnemyAt[1].x, Muzzle.y));
    }

    // Şimşek: ilk düşmana, oradan ikinciye sıçrar
    private void Arc(float dt)
    {
        lineTime -= dt;
        if (cooldown <= 0f)
        {
            cooldown = weapon.fireInterval * 1.6f;
            lineTime = 0.14f;
            Vector2 from = Muzzle;
            for (int i = 0; i < 8; i++)
            {
                bool first = i < 5;
                Vector2 a = first ? Muzzle : EnemyAt[0], b = first ? EnemyAt[0] : EnemyAt[1];
                float t = first ? (i + 1) / 5f : (i - 4) / 3f;
                Vector2 to = Vector2.Lerp(a, b, t) + (t < 1f ? new Vector2(0f, Random.Range(-6f, 6f)) : Vector2.zero);
                Segment(i, from, to, 2f, i % 2 == 0 ? Color.white : weapon.DisplayColor, true);
                from = to;
            }
            Hit(0, EnemyAt[0]);
            Hit(1, EnemyAt[1]);
        }
        if (lineTime <= 0f) foreach (var l in line) l.enabled = false;
    }

    // Mayın: çocuk yere bırakır, düşman üstüne yürür
    private void Mine(float dt)
    {
        var mine = shots.Find(s => !s.burst);
        if (mine == null)
        {
            mineWalk = Mathf.MoveTowards(mineWalk, 0f, 90f * dt);
            if (cooldown <= 0f) Spawn(Muzzle + new Vector2(12f, -8f), Vector2.zero, weapon.bulletSprite);
            return;
        }
        if (mine.age < 0.35f) return;
        mineWalk += 34f * dt;
        if (EnemyAt[0].x - mineWalk > mine.pos.x + 8f) return;
        mine.age = 0f;
        mine.burst = true;
        flash[0] = 0.12f;
        cooldown = 0.7f;
    }

    private void Segment(int i, Vector2 a, Vector2 b, float width, Color color, bool on)
    {
        line[i].enabled = on;
        if (!on) return;
        var rt = line[i].rectTransform;
        rt.anchoredPosition = (a + b) / 2f;
        rt.sizeDelta = new Vector2(Vector2.Distance(a, b) + 1f, width);
        rt.localRotation = Quaternion.Euler(0, 0, Vector2.SignedAngle(Vector2.right, b - a));
        line[i].color = color;
    }
}
