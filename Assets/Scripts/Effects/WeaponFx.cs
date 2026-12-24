using System.Collections.Generic;
using UnityEngine;

// Silaha özel atış, isabet, öldürme ve patlama imzaları (GDD 0.41-0.42, tasarım: docs/superpowers/specs/2026-12-15-oynanis-derinlesme-design.md 5.1).
// Hangi silahın vurduğunu Enemy.LastHitWeapon söyler; efekt WeaponData.feel'e göre seçilir.
// Silah efekti düşmanın kendi parçalanmasının (ArenaFx.DeathBurst) üstüne eklenir. Boss'ta ve Bekçi'de öldürme efekti yok.
[RequireComponent(typeof(ArenaFx))]
public class WeaponFx : MonoBehaviour
{
    static readonly Color IceWhite = new Color32(0xD8, 0xEC, 0xFF, 0xFF);
    static readonly Color FlameWhite = new Color32(0xFF, 0xE6, 0xB0, 0xFF);
    static readonly Color Casing = new Color32(0xCC, 0xCC, 0xC4, 0xFF); // Taramalı kovanı (açık gri)
    static readonly Color Smoke = new Color(0.62f, 0.62f, 0.62f);

    public static WeaponFx Instance { get; private set; }
    private int enemyMask;

    const float TripleWindow = 0.15f; // Üçlü Atış: 3 mermi bu sürede aynı düşmana değerse tok vuruş

    private ArenaFx fx;
    private readonly Dictionary<Enemy, (int shot, int count, float time)> triple = new Dictionary<Enemy, (int, int, float)>();

    private void Awake()
    {
        fx = GetComponent<ArenaFx>();
        Instance = this;
        enemyMask = LayerMask.GetMask("Enemy");
        Enemy.Hit += OnHit;
        Enemy.Died += OnKill;
    }

    private void OnDestroy()
    {
        Enemy.Hit -= OnHit;
        Enemy.Died -= OnKill;
        if (Instance == this) Instance = null;
    }

    // ---------- Atış anı (WeaponController.Fire çağırır) ----------

    public void OnFire(WeaponData w, Vector2 muzzle, Vector2 aim, Vector2 player)
    {
        if (w == null || fx == null) return;
        switch (w.feel)
        {
            case WeaponFeel.Rapid:
            {
                // Kovan: namlunun gerisinden yana (hep yukarı tarafa) sıçrar, dönerek düşer
                Vector2 side = new Vector2(-aim.y, aim.x);
                if (side.y < 0f) side = -side;
                Vector2 v = side * Random.Range(3f, 5f) - aim * Random.Range(0.5f, 1.5f);
                fx.Chunk(muzzle - aim * 0.35f, v, Casing, 0.07f, 0.35f, 900f, 4f, 13);
                break;
            }
            case WeaponFeel.Mine:
                // Kurulma tıkı: küçük beyaz halka ve kıvılcım
                fx.Ring(player, Color.white, 0.2f, 0.9f, 0.18f, 4);
                fx.Sparks(player, 3, Color.white, 3f, 0.12f, 0.06f);
                break;
            case WeaponFeel.Charge:
                fx.SparksDir(muzzle, aim, 50f, 6, Color.Lerp(w.DisplayColor, Color.white, 0.5f), 8f, 0.18f, 0.08f);
                break;
            case WeaponFeel.Bomb:
            case WeaponFeel.Rocket:
            case WeaponFeel.Sticky:
                // Ağır atış: namludan duman
                fx.Puff(muzzle, aim * 1.5f, Smoke, 0.2f, 0.7f, 0.3f, 0.55f);
                fx.Puff(muzzle - aim * 0.2f, aim * 0.6f + Random.insideUnitCircle * 0.5f, Smoke, 0.15f, 0.5f, 0.35f, 0.4f);
                break;
        }
    }

    // ---------- Patlama (Bullet.Explode, hasardan sonra çağırır) ----------

    public void Explosion(Vector2 center, float radius, Color color, int hits, WeaponData w)
    {
        if (w == null || fx == null) return;
        float knock, shake;
        bool scorch;
        switch (w.feel)
        {
            case WeaponFeel.Bomb: knock = 2.5f; shake = 0.3f; scorch = true; break;
            case WeaponFeel.Sticky: knock = 2.5f; shake = 0.3f; scorch = true; break;
            case WeaponFeel.Mine: knock = 2.5f; shake = 0.25f; scorch = false; break;
            case WeaponFeel.Rocket: knock = 3f; shake = 0.35f; scorch = true; break;
            default: return;
        }
        // 0.68: patlama kareleri (HitBomb/HitRocket/HitMines 32x32, I paketi)
        if (w.hitFrames != null && w.hitFrames.Length > 0)
            fx.PlayFrames(center, w.hitFrames, color, w.hitFrameTime, radius);
        // Şok dalgası: patlamadan dışarı büyüyen halka
        fx.Ring(center, Color.Lerp(color, Color.white, 0.5f), radius * 0.4f, radius * 2.6f, 0.28f);
        if (w.feel == WeaponFeel.Rocket)
        {
            fx.Ring(center, Color.white, radius * 0.2f, radius * 1.8f, 0.18f, 12);
            fx.Sparks(center, 12, Color.Lerp(color, Color.white, 0.3f), 9f, 0.3f, 0.12f);
        }
        if (scorch) fx.Scorch(center, radius * 1.1f, 4f);
        // Yarıçapın 1,5 katındaki düşmanlar dışarı savrulur (hasar almayanlar da). Boss ve Bekçi savrulmaz (Knock bakar).
        foreach (var col in Physics2D.OverlapCircleAll(center, radius * 1.5f, enemyMask))
            if (col.TryGetComponent(out Enemy e) && e.IsAlive)
                e.Knock((Vector2)e.transform.position - center, knock);
        CameraShake.Shake(shake, 0.22f);
    }

    // Seken Disk duvardan sekince: duvardan dışarı saçılan kıvılcım
    public void DiscBounce(Vector2 pos, Vector2 normal, WeaponData w)
    {
        if (fx == null) return;
        fx.SparksDir(pos, normal, 70f, 6, Color.Lerp(w.DisplayColor, Color.white, 0.6f), 7f, 0.18f, 0.08f);
        fx.Ring(pos, Color.Lerp(w.DisplayColor, Color.white, 0.4f), 0.2f, 0.9f, 0.14f, 12);
        Sfx.Play(Sfx.Lib?.hit, 0.3f);
    }

    // ---------- Bumerang ----------

    // Oyuncunun eline dönünce küçük parlama
    public void BoomerangCatch(Vector2 pos, WeaponData w)
    {
        if (w == null || fx == null) return;
        fx.Ring(pos, Color.Lerp(w.DisplayColor, Color.white, 0.5f), 0.3f, 1f, 0.15f, 13);
        fx.Sparks(pos, 4, Color.white, 3f, 0.12f, 0.06f);
    }

    // Dönüşte, gidişte vurduğu düşmana ikinci kez değince tok vuruş
    public void BoomerangDouble(Enemy e, Vector2 dir)
    {
        if (e == null) return;
        HitStop.Freeze(0.035f);
        e.Knock(dir, 2.2f);
        if (fx != null) fx.Sparks(e.transform.position, 8, Color.white, 6f, 0.18f, 0.1f);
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

        // 0.68: isabet kareleri (Hit*.aseprite). Patlayan silahların efekti Explosion'da oynar.
        if (w.explosionRadius <= 0f && w.hitFrames != null && w.hitFrames.Length > 0)
            fx.PlayFrames(pos, w.hitFrames, w.DisplayColor, w.hitFrameTime);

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
            case WeaponFeel.Charge:
                fx.SparksDir(pos, dir, 60f, 6, Color.Lerp(c, Color.white, 0.5f), 9f, 0.2f, 0.1f);
                break;
            case WeaponFeel.Disc:
                fx.SparksDir(pos, dir, 40f, 4, Color.white, 8f, 0.14f, 0.07f);
                break;
            case WeaponFeel.Orb:
                fx.Sparks(pos, 2, Color.white, 6f, 0.1f, 0.06f);
                break;
            case WeaponFeel.Lightning:
                // Cızırtı: beyaz ve silah renginde kısa, hızlı kıvılcımlar
                fx.Sparks(pos, 4, Color.white, 7f, 0.1f, 0.06f);
                fx.Sparks(pos, 3, Color.Lerp(w.DisplayColor, Color.white, 0.3f), 5f, 0.14f, 0.07f);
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

            case WeaponFeel.Charge:
                // Topun önünde savrulan iri parçalar
                for (int i = -1; i <= 1; i++)
                    fx.Chunk(pos, Rotate(dir, i * 30f) * Random.Range(7f, 10f), c, 0.32f, 0.45f);
                fx.SparksDir(pos, dir, 50f, 10, Color.Lerp(c, Color.white, 0.4f), 10f, 0.3f, 0.11f);
                break;

            case WeaponFeel.Laser:
            case WeaponFeel.Disc:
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

            case WeaponFeel.Basic:
                // Hafif: atış yönünde birkaç kıvılcım ve küçük beyaz parça
                fx.SparksDir(pos, dir, 35f, 6, c, 7f, 0.2f, 0.08f);
                fx.Chunk(pos, dir * 5f, Color.white, 0.18f, 0.3f);
                break;

            case WeaponFeel.Rapid:
                // Delik deşik: çok sayıda küçük parça her yöne, atış yönünde beyaz kıvılcım
                for (int i = 0; i < 10; i++)
                    fx.Chunk(pos + Random.insideUnitCircle * 0.2f, Random.insideUnitCircle.normalized * Random.Range(3f, 6f),
                        c, Random.Range(0.08f, 0.14f), 0.4f, 540f, 6f);
                fx.SparksDir(pos, dir, 50f, 8, Color.white, 9f, 0.2f, 0.06f);
                break;

            case WeaponFeel.Lightning:
            case WeaponFeel.Orb:
                // Kömürleşip dağılır
                fx.Char(e.BodySprite, 0.22f);
                fx.Sparks(pos, 6, Color.Lerp(w.DisplayColor, Color.white, 0.4f), 6f, 0.15f, 0.07f);
                break;

            case WeaponFeel.Boomerang:
                // Bıçağın dönme yönünde iki parça savrulur
                fx.Chunk(pos, Rotate(dir, 20f) * 7f, c, 0.3f, 0.45f, 900f);
                fx.Chunk(pos, Rotate(dir, -20f) * 7f, c, 0.3f, 0.45f, 900f);
                fx.SparksDir(pos, dir, 40f, 6, Color.white, 7f, 0.2f, 0.07f);
                break;

            case WeaponFeel.Bomb:
            case WeaponFeel.Mine:
            case WeaponFeel.Rocket:
            case WeaponFeel.Sticky:
            {
                // Patlamadan dışarı savrulan parçalar (yön: patlama merkezinden düşmana)
                bool big = w.feel == WeaponFeel.Rocket;
                for (int i = 0; i < 3; i++)
                    fx.Chunk(pos, Rotate(dir, Random.Range(-35f, 35f)) * Random.Range(6f, 9f) * (big ? 1.3f : 1f), c, big ? 0.35f : 0.3f, 0.5f);
                fx.SparksDir(pos, dir, 60f, big ? 12 : 8, Color.Lerp(c, Color.white, 0.4f), 9f, 0.3f, 0.1f);
                break;
            }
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
