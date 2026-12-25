using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Koşucu: düz oyuncuya koşar (GDD 8).
// Bekçi hâli (GDD 8.1): 3,5 sn'de bir arkasına yavru Koşucu bırakır (aynı anda en fazla 4).
// Büyük hareketi: geri çekilir, yavrularını yanına dizer, yol çizgileri çıkar, hep birlikte hücum ederler.
public class Runner : Enemy
{
    const float BackTime = 0.5f, BackSpeed = 1.8f;
    const float ChargeWarn = 1f, ChargeLock = 0.35f, ChargeSpeed = 13f, ChargeMax = 13f;
    static readonly float[] Lanes = { 0f, 3.2f, -3.2f, 5.4f, -5.4f }; // ortada kendisi; aralarında kaçacak boşluk kalır

    private float trailTimer; // güçlü tür: arkasında hasar veren iz (GDD 0.44)
    const float BroodEvery = 3.5f; const int BroodMax = 4;
    private float broodTimer;
    private readonly List<Enemy> brood = new List<Enemy>();
    private readonly SpriteRenderer[] lines = new SpriteRenderer[5];
    private static int solidMask;

    protected override void OnSpawn()
    {
        broodTimer = BroodEvery * 0.5f;
        brood.Clear();
    }

    private void DropBrood(Vector2 dir)
    {
        broodTimer -= Time.fixedDeltaTime;
        if (broodTimer > 0f) return;
        broodTimer = BroodEvery;
        AddBrood(body.position - dir * 0.9f * BodyScale);
    }

    private void AddBrood(Vector2 at)
    {
        brood.RemoveAll(m => m == null || !m.IsAlive);
        if (brood.Count >= BroodMax || WaveSpawner.Instance == null) return;
        var m = WaveSpawner.Instance.SpawnMinion(at, ColorType);
        if (m == null) return;
        brood.Add(m);
        ArenaFx.Instance?.Sparks(at, 6, ColorType.ToColor(), 3f, 0.3f, 0.15f);
    }

    protected override void Move()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
        // Oyuncuya çok yaklaşınca atılma çizimi
        if (!IsGuardian && ((Vector2)target.position - body.position).sqrMagnitude < 2.2f * 2.2f) SpecialFor(0.12f);
        float speed = data.moveSpeed * SpeedMultiplier;
        if (IsElite)
        {
            trailTimer -= Time.fixedDeltaTime;
            if (trailTimer <= 0f && ArenaFx.Instance != null)
            {
                trailTimer = 0.12f;
                ArenaFx.Instance.Hazard(body.position, 0.3f, 1f, ColorType.ToColor());
            }
        }
        if (IsGuardian) DropBrood(dir);
        body.linearVelocity = ChaseVelocity(speed);
    }

    // ---------- Büyük hareket: sürü hücumu ----------

    protected override bool HasBigMove => true;

    // Arada duvar varken hücum etmez
    protected override bool CanStartBig
    {
        get
        {
            if (solidMask == 0) solidMask = LayerMask.GetMask("Wall", "Pit");
            return !Physics2D.Linecast(body.position, target.position, solidMask);
        }
    }

    protected override IEnumerator BigMove()
    {
        Vector2 dir = Aim();
        for (float t = 0f; t < BackTime; t += Time.fixedDeltaTime)
        {
            dir = Aim();
            bigVelocity = Steer(-dir) * data.moveSpeed * BackSpeed;
            yield return Step;
        }
        bigVelocity = Vector2.zero;

        // Eksik yavrular iki yandan çıkar, hepsi sıraya girer
        for (int i = 0; i < BroodMax; i++) AddBrood(body.position + Vector2.Perpendicular(dir) * (i % 2 == 0 ? 1.8f : -1.8f));
        Sfx.Warn(0.7f);
        float length = 0f;
        for (float t = 0f; t < ChargeWarn; t += Time.fixedDeltaTime)
        {
            bigWarn = t / ChargeWarn;
            if (t < ChargeWarn - ChargeLock) dir = Aim();
            Vector2 side = Vector2.Perpendicular(dir);
            float alpha = Mathf.FloorToInt(t * Mathf.Lerp(6f, 16f, bigWarn)) % 2 == 0 ? 0.3f : 0.12f;
            length = PathLength(body.position, dir, HitRadius);
            ShowLane(0, body.position, dir, length, HitRadius * 2f, alpha);
            for (int i = 0; i < BroodMax; i++)
            {
                bool there = i < brood.Count && brood[i] != null && brood[i].IsAlive;
                if (there) brood[i].SetLane(this, side * Lanes[i + 1]);
                Vector2 from = body.position + side * Lanes[i + 1];
                if (there) ShowLane(i + 1, from, dir, PathLength(from, dir, 0.3f), 0.7f, alpha);
                else HideLane(i + 1);
            }
            yield return Step;
        }
        bigWarn = -1f;
        HideLanes();

        Sfx.Play(Sfx.Lib?.dash, 0.9f);
        SpecialFor(length / ChargeSpeed);
        Vector2 start = body.position;
        for (float t = 0f; t < length / ChargeSpeed + 0.2f && Vector2.Distance(start, body.position) < length; t += Time.fixedDeltaTime)
        {
            bigVelocity = dir * ChargeSpeed;
            yield return Step;
        }
        bigVelocity = Vector2.zero;
        if (length < ChargeMax - 0.1f)
        {
            CameraShake.Shake(0.2f, 0.3f);
            ArenaFx.Instance?.Explosion(body.position + dir * HitRadius, 1.3f, ColorType.ToColor(), 0f);
        }
        else ArenaFx.Instance?.Sparks(body.position, 10, ColorType.ToColor(), 4f, 0.3f, 0.15f);
    }

    protected override void OnBigEnd()
    {
        HideLanes();
        foreach (var m in brood) if (m != null && m.IsAlive) m.LeaveFormation();
    }

    private float HitRadius => 0.45f * BodyScale * GuardianScale;

    private Vector2 Aim()
    {
        Vector2 d = (Vector2)target.position - body.position;
        return d.sqrMagnitude > 0.001f ? d.normalized : Vector2.right;
    }

    private static float PathLength(Vector2 from, Vector2 dir, float radius)
    {
        RaycastHit2D hit = Physics2D.CircleCast(from, radius * 0.9f, dir, ChargeMax, solidMask);
        return hit ? Mathf.Max(0f, hit.distance - 0.05f) : ChargeMax;
    }

    private void ShowLane(int i, Vector2 from, Vector2 dir, float length, float width, float alpha)
    {
        if (ArenaFx.Instance == null) return;
        if (lines[i] == null) lines[i] = ArenaFx.Instance.MakeLine(Color.white, width, 2);
        lines[i].gameObject.SetActive(true);
        Color c = ColorType.ToColor();
        c.a = alpha;
        lines[i].color = c;
        ArenaFx.PlaceLine(lines[i], from, from + dir * length, width);
    }

    private void HideLane(int i) { if (lines[i] != null) lines[i].gameObject.SetActive(false); }
    private void HideLanes() { for (int i = 0; i < lines.Length; i++) HideLane(i); }

    private void OnDestroy()
    {
        foreach (var l in lines) if (l != null) Destroy(l.gameObject);
    }

    protected override bool CanDodge => !IsGuardian;
}
