using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Çekirdek'in sarı aşaması (GDD 11.2): yarış kasedi. Zemin akan bir yola döner ve oyuncuyu aşağı taşır; alt kenar yakar, hep koşmak gerekir.
// Trafik (şeritler yanar, arabalar iner), lastikler (yan duvarlardan sekerek akar), dalış (üstüne iner, motoru boğulur: yol durur ve açık kalır).
public partial class BossCore
{
    const int RoadLanes = 8, RoadFrames = 18;
    const float RoadScroll = 13f, RoadPush = 2.2f, RoadPushHalf = 2.8f, EdgeHeight = 1.6f, EdgeTick = 0.6f;
    const float TrafficWarn = 1.15f, CarSpeed = 27f, CarHalfWidth = 1.45f, CarHalfLength = 2.1f;
    const float TireDrop = 7.5f, TireSide = 7f, TireSize = 1.5f, TireRadius = 1.05f;
    const float DiveFollow = 0.6f, DiveLock = 0.4f, DiveSpeed = 32f, DiveRadius = 2.7f, StallOpen = 2.6f;

    private SpriteRenderer road, edge;
    private float roadSpeed, roadGoal, roadAt, edgeTick;

    private IEnumerator YellowRound()
    {
        if (road == null) LayRoad();
        roadGoal = 1f;
        CurrentAttack = "traffic";
        int waves = Half ? 4 : 3;
        for (int i = 0; i < waves; i++) yield return Traffic();

        CurrentAttack = "tires";
        yield return Tires(Half ? 8 : 6);
        if (Half) yield return Traffic();
        yield return new WaitForSeconds(0.6f);

        CurrentAttack = "dive";
        yield return Dive();
        yield return Glide(Home);
        yield return new WaitForSeconds(0.4f);
    }

    private void LayRoad()
    {
        road = MakePiece("CoreRoad", Cells("CoreRoad", 72)[0], Color.clear, -9);
        road.drawMode = SpriteDrawMode.Tiled;
        road.size = arenaHalf * 2f;
        boardFx.Add(road.gameObject);
        edge = Row(ColorType.ToColor(), EdgeHeight);
        float y = -arenaHalf.y + EdgeHeight / 2f;
        ArenaFx.PlaceLine(edge, new Vector2(-arenaHalf.x, y), new Vector2(arenaHalf.x, y), EdgeHeight);
        roadSpeed = roadAt = 0f;
    }

    private void StopRoad()
    {
        road = edge = null; // nesneleri ClearLines siler
        roadSpeed = roadGoal = 0f;
        Flow = Vector2.zero;
    }

    private void UpdateRoad()
    {
        if (road == null) return;
        roadSpeed = Mathf.MoveTowards(roadSpeed, roadGoal, Time.deltaTime * (roadGoal > roadSpeed ? 0.9f : 2.5f));
        roadAt += roadSpeed * RoadScroll * Time.deltaTime;
        road.sprite = Cells("CoreRoad", 72)[Mathf.FloorToInt(roadAt * 4f) % RoadFrames]; // kare başına çeyrek birim
        road.color = new Color(1f, 0.97f, 0.86f, Mathf.MoveTowards(road.color.a, 1f, Time.deltaTime * 1.5f));
        Flow = Vector2.down * roadSpeed * (Half ? RoadPushHalf : RoadPush);

        edge.color = Fade(ColorType.ToColor(), roadSpeed * (0.28f + 0.1f * Mathf.Sin(Time.time * 9f)));
        edgeTick -= Time.deltaTime;
        if (roadSpeed > 0.6f && edgeTick <= 0f && PlayerPos.y < -arenaHalf.y + EdgeHeight)
        {
            edgeTick = EdgeTick;
            HurtPlayer(PlayerHealth.AcidHp, PlayerPos + Vector2.down);
        }
    }

    private float LaneX(int lane) => -arenaHalf.x + arenaHalf.x * 2f / RoadLanes * (lane + 0.5f);
    private int LaneOf(float x) => Mathf.Clamp(Mathf.FloorToInt((x + arenaHalf.x) / (arenaHalf.x * 2f / RoadLanes)), 0, RoadLanes - 1);

    // Senin şeridin hep yanar; yanındakilerden biri ve başka iki şerit boş kalır
    private IEnumerator Traffic()
    {
        Color c = ColorType.ToColor();
        int mine = LaneOf(PlayerPos.x);
        int beside = mine == 0 ? 1 : mine == RoadLanes - 1 ? mine - 1 : mine + (Random.value < 0.5f ? 1 : -1);
        var free = new HashSet<int> { beside };
        while (free.Count < 3)
        {
            int k = Random.Range(0, RoadLanes);
            if (k != mine) free.Add(k);
        }
        var tints = new List<SpriteRenderer>();
        var cars = new List<SpriteRenderer>();
        float width = arenaHalf.x * 2f / RoadLanes;
        for (int k = 0; k < RoadLanes; k++)
        {
            if (free.Contains(k)) continue;
            var tint = Row(c, width);
            ArenaFx.PlaceLine(tint, new Vector2(LaneX(k), -arenaHalf.y), new Vector2(LaneX(k), arenaHalf.y), width - 0.3f);
            tints.Add(tint);
            var car = MakePiece("CoreCar", Cells("CoreCars", 72)[k % 2], Color.clear, 4);
            car.transform.position = new Vector2(LaneX(k), arenaHalf.y + 2f + Random.Range(0f, 3f));
            boardFx.Add(car.gameObject);
            cars.Add(car);
        }
        AttackPose(TrafficWarn);
        Sfx.Warn(0.5f);
        for (float t = 0f; t < TrafficWarn; t += Time.deltaTime)
        {
            foreach (var s in tints) s.color = Fade(c, 0.07f + 0.14f * t / TrafficWarn + 0.03f * Mathf.Sin(t * 13f));
            yield return null;
        }
        foreach (var s in tints) Drop(s);
        Sfx.Play(Sfx.Lib?.dash, 0.8f);
        CameraShake.Shake(0.08f, 0.3f);
        bool any = true;
        while (any)
        {
            any = false;
            foreach (var car in cars)
            {
                if (car == null) continue;
                Vector2 p = (Vector2)car.transform.position + Vector2.down * CarSpeed * Time.deltaTime;
                car.transform.position = p;
                // Duvarın üstünde görünmesin: arenaya girerken belirir, çıkarken söner
                car.color = new Color(1f, 1f, 1f, Mathf.Clamp01((arenaHalf.y - Mathf.Abs(p.y)) / 1.5f));
                if (Mathf.Abs(PlayerPos.x - p.x) < CarHalfWidth + 0.3f && Mathf.Abs(PlayerPos.y - p.y) < CarHalfLength)
                    HurtPlayer(PlayerHealth.ExplosionHp, p);
                if (p.y > -arenaHalf.y - 1f) any = true;
            }
            yield return null;
        }
        foreach (var car in cars) Drop(car);
        yield return new WaitForSeconds(0.2f);
    }

    private IEnumerator Tires(int count)
    {
        AttackPose(count * 0.4f);
        for (int i = 0; i < count; i++)
        {
            StartCoroutine(Tire(i % 2 == 0 ? -1f : 1f));
            Sfx.Play(Sfx.Lib?.dash, 0.35f);
            yield return new WaitForSeconds(0.4f);
        }
        yield return new WaitForSeconds(0.8f);
    }

    // Yolla birlikte aşağı akar, yan duvarlardan seker
    private IEnumerator Tire(float side)
    {
        Color c = ColorType.ToColor();
        var tire = MakePiece("CoreTire", Bit(2), Color.Lerp(c, Color.white, 0.25f), 6);
        tire.transform.localScale = Vector3.one * TireSize;
        boardFx.Add(tire.gameObject);
        Vector2 pos = body.position + new Vector2(side * 1.5f, -2f);
        // İlk lastikler oyuncunun yanından geçecek açıyla iner, kalanı saçılır
        float fall = Mathf.Max(0.3f, (pos.y - PlayerPos.y) / TireDrop);
        float vx = Mathf.Clamp((PlayerPos.x - pos.x) / fall + Random.Range(-3f, 3f), -TireSide, TireSide);
        float room = arenaHalf.x - TireRadius;
        while (pos.y > -arenaHalf.y + 0.6f)
        {
            pos += new Vector2(vx, -TireDrop) * Time.deltaTime;
            if (Mathf.Abs(pos.x) > room && pos.x * vx > 0f)
            {
                vx = -vx;
                ArenaFx.Instance?.Sparks(pos, 5, c, 4f, 0.2f, 0.12f);
            }
            tire.transform.position = pos;
            tire.transform.Rotate(0f, 0f, -420f * Time.deltaTime * Mathf.Sign(vx));
            if (Vector2.Distance(PlayerPos, pos) < TireRadius + 0.25f) HurtPlayer(PlayerHealth.MineHp, pos);
            yield return null;
        }
        ArenaFx.Instance?.Sparks(pos, 8, c, 4f, 0.25f, 0.12f);
        Drop(tire);
    }

    // Üstüne dalar; dibe varınca motoru boğulur, yol durur
    private IEnumerator Dive()
    {
        Color c = ColorType.ToColor();
        var lane = Row(c, DiveRadius * 2f);
        AttackPose(2f);
        Sfx.Warn(0.6f);
        float total = DiveFollow + DiveLock, x = PlayerPos.x, limit = arenaHalf.x - DiveRadius;
        for (float t = 0f; t < total; t += Time.deltaTime)
        {
            if (t < DiveFollow) x = Mathf.Clamp(PlayerPos.x, -limit, limit);
            // Hizalanırken geri çekilip hız alır
            moveVelocity = Vector2.ClampMagnitude((new Vector2(x, Home.y + 2f * t / total) - body.position) * 9f, 30f);
            ArenaFx.PlaceLine(lane, new Vector2(x, -arenaHalf.y), new Vector2(x, arenaHalf.y), DiveRadius * 2f);
            lane.color = Fade(c, 0.1f + 0.16f * t / total + 0.04f * Mathf.Sin(t * 14f));
            sprite.color = Mathf.FloorToInt(t * 14f) % 2 == 0 ? Color.white : c;
            yield return null;
        }
        sprite.color = c;
        Drop(lane);
        Sfx.Play(Sfx.Lib?.dash, 1f);
        float bottom = -arenaHalf.y + 4.2f;
        for (float t = 0f; t < 1f && body.position.y > bottom; t += Time.deltaTime)
        {
            moveVelocity = Vector2.down * DiveSpeed;
            if (Vector2.Distance(PlayerPos, body.position) < DiveRadius) HurtPlayer(PlayerHealth.BossContactHp, body.position);
            yield return null;
        }
        moveVelocity = Vector2.zero;
        ArenaFx.Instance?.Explosion(body.position + Vector2.down * 2f, 2f, c, 0.3f);
        Sfx.Play(Sfx.Lib?.explosion, 0.5f);

        roadGoal = 0f;
        BeginOpen(StallOpen);
        float puff = 0f;
        while (IsOpen)
        {
            puff -= Time.deltaTime;
            if (puff <= 0f)
            {
                puff = 0.18f;
                ArenaFx.Instance?.Puff(body.position + new Vector2(Random.Range(-1.5f, 1.5f), 2.4f), new Vector2(Random.Range(-0.6f, 0.6f), 2.2f), new Color(0.6f, 0.6f, 0.66f), 0.5f, 1.4f, 0.8f, 0.45f);
            }
            yield return null;
        }
        EndOpen();
    }
}
