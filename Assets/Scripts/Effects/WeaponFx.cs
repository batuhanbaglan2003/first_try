using System.Collections.Generic;
using UnityEngine;

// Silaha özel isabet ve öldürme imzaları (GDD 0.41, tasarım: docs/superpowers/specs/2026-12-15-oynanis-derinlesme-design.md 5.1).
// Hangi silahın vurduğunu Enemy.LastHitWeapon söyler; efekt WeaponData.feel'e göre seçilir.
// Silah efekti düşmanın kendi parçalanmasının (ArenaFx.DeathBurst) üstüne eklenir. Boss'ta ve Bekçi'de öldürme efekti yok.
[RequireComponent(typeof(ArenaFx))]
public class WeaponFx : MonoBehaviour
{
    static readonly Color IceWhite = new Color32(0xD8, 0xEC, 0xFF, 0xFF);
    static readonly Color FlameWhite = new Color32(0xFF, 0xE6, 0xB0, 0xFF);

    const float TripleWindow = 0.15f; // Üçlü Atış: 3 mermi bu sürede aynı düşmana değerse tok vuruş

    private ArenaFx fx;
    private readonly Dictionary<Enemy, (int shot, int count, float time)> triple = new Dictionary<Enemy, (int, int, float)>();

    private void Awake()
    {
        fx = GetComponent<ArenaFx>();
        Enemy.Hit += OnHit;
        Enemy.Died += OnKill;
    }

    private void OnDestroy()
    {
        Enemy.Hit -= OnHit;
        Enemy.Died -= OnKill;
    }

    private static Vector2 Dir(Enemy e)
    {
        Vector2 d = e.LastHitDirection;
        return d.sqrMagnitude > 0.0001f ? d.normalized : Random.insideUnitCircle.normalized;
    }

    private void OnHit(Enemy e)
    {
        WeaponData w = e != null ? e.LastHitWeapon : null;
        if (w == null || fx == null) return;
        Vector2 pos = e.transform.position;
        Color c = e.ColorType.ToColor();
        Vector2 dir = Dir(e);

        switch (w.feel)
        {
            case WeaponFeel.Triple:
                TripleHit(e, pos, dir);
                break;
            case WeaponFeel.Flame:
                // Yanma: düşmanın üstünden yukarı süzülen kıvılcımlar
                fx.SparksDir(pos, Vector2.up, 70f, 2, Color.Lerp(c, FlameWhite, 0.55f), 3f, 0.35f, 0.08f);
                break;
            case WeaponFeel.Sniper:
                fx.SparksDir(pos, dir, 30f, 6, Color.white, 11f, 0.15f, 0.08f);
                break;
            case WeaponFeel.Laser:
                fx.Sparks(pos, 2, Color.Lerp(c, Color.white, 0.5f), 5f, 0.12f, 0.07f);
                break;
            case WeaponFeel.Ice:
                fx.Sparks(pos, 3, IceWhite, 4f, 0.2f, 0.08f);
                break;
        }
    }

    // Aynı atışın 3 mermisi kısa sürede aynı düşmana değerse: kısa donma, güçlü savurma, beyaz halka
    private void TripleHit(Enemy e, Vector2 pos, Vector2 dir)
    {
        int shot = e.LastHitShot;
        float now = Time.time;
        if (triple.TryGetValue(e, out var t) && t.shot == shot && now - t.time <= TripleWindow) t.count++;
        else t = (shot, 1, now);
        triple[e] = t;
        if (t.count != 3) return;
        triple.Remove(e);
        HitStop.Freeze(0.03f);
        e.Knock(dir, 2f);
        fx.Sparks(pos, 8, Color.white, 6f, 0.18f, 0.1f);
        if (triple.Count > 64) triple.Clear(); // ölen düşmanlar birikmesin
    }

    private void OnKill(Enemy e)
    {
        if (e == null) return;
        triple.Remove(e);
        WeaponData w = e.LastHitWeapon;
        if (w == null || fx == null || e is FinalBoss || e.IsGuardian) return;
        Vector2 pos = e.transform.position;
        Color c = e.ColorType.ToColor();
        Vector2 dir = Dir(e);

        // Buzla yavaşlamış düşman hangi silahla ölürse ölsün buz gibi kırılır (buz birikintisi dahil)
        if (e.IsSlowed && w.feel != WeaponFeel.Ice) IceShatter(pos);

        switch (w.feel)
        {
            case WeaponFeel.Triple:
                // Üç parça atış yönüne yelpaze gibi savrulur
                for (int i = -1; i <= 1; i++)
                    fx.Chunk(pos, Rotate(dir, i * 25f) * Random.Range(5f, 7f), c, 0.3f, 0.45f);
                break;

            case WeaponFeel.Shotgun:
                // Saçmanın yönünde parçalanarak uçar
                fx.SparksDir(pos, dir, 40f, 14, c, 11f, 0.3f, 0.12f);
                fx.Chunk(pos, Rotate(dir, Random.Range(-15f, 15f)) * 9f, c, 0.35f, 0.4f);
                fx.Chunk(pos, Rotate(dir, Random.Range(-15f, 15f)) * 7f, Color.white, 0.25f, 0.35f);
                break;

            case WeaponFeel.Flame:
                // Yanarak erir, yerde kısa süre kor kalır
                fx.Melt(e.BodySprite, Color.Lerp(c, FlameWhite, 0.4f), 0.25f);
                fx.Chunk(pos + Vector2.down * 0.3f, Vector2.zero, Color.Lerp(c, FlameWhite, 0.3f), 0.55f, 1.5f, 0f, 0f, 1, 0.55f);
                fx.SparksDir(pos, Vector2.up, 60f, 6, FlameWhite, 4f, 0.5f, 0.09f);
                break;

            case WeaponFeel.Sniper:
            {
                // Deldikçe büyüyen patlama: 1. düşman küçük, 3. düşman büyük
                int p = Mathf.Clamp(e.LastHitPierce, 0, 2);
                fx.SparksDir(pos, dir, 50f, 8 + 6 * p, c, 9f + 3f * p, 0.3f, 0.1f + 0.03f * p);
                fx.Sparks(pos, 4 + 3 * p, Color.white, 5f + 2f * p, 0.2f, 0.1f);
                if (p >= 2) CameraShake.Shake(0.15f, 0.12f);
                break;
            }

            case WeaponFeel.Laser:
            {
                // Işından ikiye ayrılır: iki parça ışına dik yönde açılır
                Vector2 perp = new Vector2(-dir.y, dir.x);
                fx.Chunk(pos + perp * 0.15f, (perp * 4f + dir * 2f), c, 0.4f, 0.4f, 300f);
                fx.Chunk(pos - perp * 0.15f, (-perp * 4f + dir * 2f), c, 0.4f, 0.4f, 300f);
                fx.SparksDir(pos, dir, 20f, 6, Color.white, 8f, 0.2f, 0.07f);
                break;
            }

            case WeaponFeel.Ice:
                // Buz Tüfeği'yle ölen düşman her zaman kırılır (tek atışta ölse de)
                IceShatter(pos);
                break;
        }
    }

    private void IceShatter(Vector2 pos)
    {
        fx.Sparks(pos, 12, IceWhite, 6f, 0.35f, 0.08f);
        for (int i = 0; i < 3; i++)
            fx.Chunk(pos, Random.insideUnitCircle.normalized * Random.Range(3f, 5f), IceWhite, 0.22f, 0.5f);
    }

    private static Vector2 Rotate(Vector2 v, float deg)
    {
        float r = deg * Mathf.Deg2Rad, cs = Mathf.Cos(r), sn = Mathf.Sin(r);
        return new Vector2(v.x * cs - v.y * sn, v.x * sn + v.y * cs);
    }
}
