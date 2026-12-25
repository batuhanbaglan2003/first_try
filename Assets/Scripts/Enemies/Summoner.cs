using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Çağıran: oyuncudan 8 birim uzakta durur, 6 sn'de bir 0,5 sn parlar ve yanına 2 küçük koşucu çıkarır (GDD 8).
// Aynı anda en fazla 3 küçük koşucusu olur: hepsi yaşıyorsa yenisini çıkarmaz (GDD 0.28, ekran çorbaya dönmesin).
public class Summoner : Enemy
{
    const float KeepDistance = 8f, Band = 0.6f;
    const float Every = 6f, Warn = 0.5f;
    const int MaxMinions = 3;
    // Güçlü tür (GDD 0.44): 4 sn'de bir çağırır, en fazla 5 yavru
    const float EliteEvery = 4f;
    const int EliteMaxMinions = 5;
    private float Interval => IsGuardian ? GuardianEvery : IsElite ? EliteEvery : Every;
    private int MaxLive => IsGuardian ? GuardianRing : IsElite ? EliteMaxMinions : MaxMinions;
    // Bekçi numarası (GDD 9.4): 6 yavruyu halka hâlinde çağırır, yavrular etrafında dönüp kalkan olur.
    // Halka 2 yavrunun altına inince 8 sn'de bir yenilenir; Bekçi yavaşça oyuncuya yürür.
    const int GuardianRing = 6;
    const float GuardianEvery = 8f, RingRadius = 1.9f;

    private float timer;
    private readonly List<Enemy> minions = new List<Enemy>();

    protected override void OnSpawn()
    {
        timer = IsGuardian ? 1.5f : Interval * Random.Range(0.5f, 1f);
        minions.Clear();
    }

    // Büyük hareketi: halkadan üç yavruyu sırayla fırlatır; sıradaki yanıp söner, fırlamadan vurulursa atış boşa gider
    const int ThrowCount = 3, ThrowNeeds = 3;
    const float ThrowWarn = 0.8f, ThrowLock = 0.2f, ThrowGap = 0.25f, ThrowSpeed = 13f, ThrowTime = 0.9f;
    private SpriteRenderer throwLine;
    private Enemy throwing;

    protected override bool HasBigMove => true;
    protected override bool CanStartBig
    {
        get
        {
            if (timer <= Warn) return false;
            int ready = 0;
            foreach (var m in minions) if (Ready(m)) ready++;
            return ready >= ThrowNeeds;
        }
    }
    private bool Ready(Enemy m) => m != null && m.IsAlive && m.InOrbitOf(this);

    protected override IEnumerator BigMove()
    {
        for (int i = 0; i < ThrowCount; i++)
        {
            // Halkada oyuncuya en yakın olan
            throwing = null;
            float best = float.MaxValue;
            foreach (var m in minions)
            {
                if (!Ready(m)) continue;
                float d = (m.transform.position - target.position).sqrMagnitude;
                if (d < best) { best = d; throwing = m; }
            }
            if (throwing == null) yield break;
            Sfx.Warn(0.5f);
            int serial = throwing.SpawnSerial;
            Vector2 dir = Vector2.right;
            for (float t = 0f; t < ThrowWarn; t += Time.fixedDeltaTime)
            {
                if (!Ready(throwing) || throwing.SpawnSerial != serial) { throwing = null; break; }
                bigWarn = t / ThrowWarn;
                Vector2 at = throwing.transform.position;
                if (t < ThrowWarn - ThrowLock) dir = ((Vector2)target.position - at).normalized;
                bool white = Mathf.FloorToInt(t * Mathf.Lerp(8f, 20f, bigWarn)) % 2 == 0;
                throwing.BodySprite.color = white ? Color.white : throwing.RestColor();
                ShowLine(at, dir, white);
                yield return Step;
            }
            bigWarn = -1f;
            HideLine();
            if (throwing != null)
            {
                throwing.BodySprite.color = throwing.RestColor();
                throwing.Fling(dir * ThrowSpeed, ThrowTime);
                Sfx.Play(Sfx.Lib?.dash, 0.6f);
                throwing = null;
            }
            for (float t = 0f; t < ThrowGap; t += Time.fixedDeltaTime) yield return Step;
        }
    }

    protected override void OnBigEnd()
    {
        HideLine();
        if (throwing != null && throwing.IsAlive) throwing.BodySprite.color = throwing.RestColor();
        throwing = null;
    }

    private void ShowLine(Vector2 from, Vector2 dir, bool bright)
    {
        if (ArenaFx.Instance == null) return;
        if (throwLine == null) throwLine = ArenaFx.Instance.MakeLine(Color.white, 0.1f, 3);
        throwLine.gameObject.SetActive(true);
        Color c = ColorType.ToColor();
        c.a = bright ? 0.8f : 0.4f;
        throwLine.color = c;
        ArenaFx.PlaceLine(throwLine, from, from + dir * ThrowSpeed * ThrowTime, 0.1f);
    }

    private void HideLine() { if (throwLine != null) throwLine.gameObject.SetActive(false); }
    private void OnDestroy() { if (throwLine != null) Destroy(throwLine.gameObject); }

    // Çizim: parlarken ekran karlanır, sonra Koşucu "yayınlar"; açık kalan Bekçinin ekranı da karlanır
    public override float ActionProgress => IsOpen ? Mathf.Repeat(Time.time * 6f, 1f) : timer < Warn && timer > 0f ? 1f - timer / Warn
        : bigWarn >= 0f ? Mathf.Repeat(Time.time * 4f, 1f) : -1f; // yavru fırlatırken de ekranı yayında

    private int LiveMinions()
    {
        minions.RemoveAll(m => m == null || !m.IsAlive);
        return minions.Count;
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        float distance = toPlayer.magnitude;
        Vector2 dir = toPlayer / Mathf.Max(distance, 0.001f);
        float speed = data.moveSpeed * SpeedMultiplier;
        if (IsGuardian) body.linearVelocity = distance > 3f ? Steer(dir) * speed * 0.6f : Vector2.zero;
        else if (distance > KeepDistance + Band) body.linearVelocity = Steer(dir) * speed;
        else if (distance < KeepDistance - Band) body.linearVelocity = Steer(-dir) * speed;
        else body.linearVelocity = Vector2.zero;

        // Sınır doluysa sayaç parlamadan önce bekler
        if (timer > Warn || (IsGuardian ? LiveMinions() < 2 : LiveMinions() < MaxLive)) timer -= Time.fixedDeltaTime;
        if (timer < Warn && timer > 0f)
        {
            // Parlama: büyüyüp yanıp söner
            transform.localScale = BaseSize * (1f + 0.25f * (1f - timer / Warn));
            sprite.color = Mathf.FloorToInt(timer * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
        }
        if (timer <= 0f)
        {
            timer = Interval;
            transform.localScale = BaseSize;
            sprite.color = ColorType.ToColor();
            var spawner = WaveSpawner.Instance;
            if (spawner != null && IsGuardian)
            {
                // Halka: yavrular etrafında eşit aralıkla belirir ve döner
                float a0 = Random.Range(0f, 360f);
                int need = GuardianRing - LiveMinions();
                for (int i = 0; i < need; i++)
                {
                    float a = a0 + i * 360f / GuardianRing;
                    Vector2 at = body.position + (Vector2)(Quaternion.Euler(0f, 0f, a) * Vector2.right) * RingRadius;
                    var m = spawner.SpawnMinion(at, ColorType);
                    if (m == null) continue;
                    m.SetOrbit(this, a, RingRadius);
                    minions.Add(m);
                }
                Sfx.Warn(0.5f);
            }
            else if (spawner != null)
            {
                Vector2 side = Vector2.Perpendicular(dir) * 0.8f;
                int room = MaxLive - LiveMinions();
                if (room >= 1) minions.Add(spawner.SpawnMinion(body.position + side, ColorType));
                if (room >= 2) minions.Add(spawner.SpawnMinion(body.position - side, ColorType));
                Sfx.Warn(0.4f);
            }
        }
    }
}
