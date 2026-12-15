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
    private float Interval => IsElite ? EliteEvery : Every;
    private int MaxLive => IsElite ? EliteMaxMinions : MaxMinions;

    private float timer;
    private readonly List<Enemy> minions = new List<Enemy>();

    protected override void OnSpawn()
    {
        timer = Interval * Random.Range(0.5f, 1f);
        minions.Clear();
    }

    // Çizim: parlarken ekran karlanır, sonra Koşucu "yayınlar"
    public override float ActionProgress => timer < Warn && timer > 0f ? 1f - timer / Warn : -1f;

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
        if (distance > KeepDistance + Band) body.linearVelocity = Steer(dir) * speed;
        else if (distance < KeepDistance - Band) body.linearVelocity = Steer(-dir) * speed;
        else body.linearVelocity = Vector2.zero;

        // Sınır doluysa sayaç parlamadan önce bekler
        if (timer > Warn || LiveMinions() < MaxLive) timer -= Time.fixedDeltaTime;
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
            if (spawner != null)
            {
                Vector2 side = Vector2.Perpendicular(dir) * 0.8f;
                int room = MaxLive - LiveMinions();
                if (room >= 1) minions.Add(spawner.SpawnMinion(body.position + side, ColorType));
                if (room >= 2) minions.Add(spawner.SpawnMinion(body.position - side, ColorType));
                Sfx.Play(Sfx.Lib?.dashWarning, 0.4f);
            }
        }
    }
}
