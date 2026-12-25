using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Çekirdek'in sonu (GDD 11.2). Yeşil bitince görüntüyü kaset gibi geri sarar: ilk oda döner, barı dolar, yeniden "Hoş geldin!" der.
// Oyuncunun topladığı dört parça tüplerine saplanıp kaseti durdurur, bar boşalır ve kendi yüzü kalır.
// Son aşama: renksizdir, bütün silahlar vurur. Kanal değiştirir gibi dört oyundan kısa hareketler yapar.
// Canı çok azalınca saldırmayı bırakır, sözünü söyler ve bekler; son atışı oyuncu yapar.
public partial class BossCore
{
    const int Own = 4;               // son aşamanın sırası, odası ve bardaki satırı
    const float WaveTime = 1.9f, PieceRise = 0.7f, PieceFly = 0.3f, PieceOrbit = 2.3f, DrainStep = 0.35f;
    const float SnowIn = 0.12f, SnowOut = 0.22f, Snow = 0.65f; // kanal değişirken
    const float OwnOpen = 2.2f, LastAt = 0.12f, LastTalk = 3.6f;

    // Sahnenin geldiği yer, sözleri BossSpeech söyler: 1 geri sarmadan önce, 2 ilk oda döndü, 3 parçalar durdurdu, 4 saldırmayı bıraktı
    public int Story { get; private set; }
    public bool Colorless => Phase == Own || Story == 3;
    // Geri sararken barın dolan tüpleri (0-4), yoksa -1
    public override float Rewound => rewound;
    public override int PhaseTotal => Own + 1;

    private float rewound = -1f;
    private int mask = -1;           // sahnede takınılan yüz
    private bool lastStand, lastReady;

    private void ResetStory()
    {
        Story = 0;
        rewound = -1f;
        mask = -1;
        lastStand = lastReady = false;
    }

    protected override IEnumerator Transition() => Phase == Own - 1 ? Rewind() : base.Transition();

    // ---------- Geri sarma ----------

    private IEnumerator Rewind()
    {
        Transitioning = true;
        rewound = 0f;
        mask = FaceBlank;
        sprite.color = ColorType.ToColor();
        CameraShake.Shake(0.3f, 0.25f);
        HitStop.Freeze(0.1f, ignoreGap: true);
        Sfx.Play(Sfx.Lib?.enemyDeath);
        if (AudioManager.Instance != null) AudioManager.Instance.FadeMusic(0f);
        bool safe = playerHealth != null && playerHealth.Invulnerable;
        if (playerHealth != null) playerHealth.Invulnerable = true; // sahne sırasında kalan mermi vurmasın
        yield return Glide(Home);
        Story = 1;
        yield return new WaitForSeconds(2.2f);

        // Görüntü geri akar, altında ilk oda döner; görüntü erirken tüplerin dolduğu görünür
        yield return ScreenWave.Take();
        SetColorType(EnemyColor.Red);
        sprite.color = ColorType.ToColor();
        Teleport(Home);
        mask = 0;
        ShowRoom(0);
        Sfx.Play(Sfx.Lib?.tapeRewind);
        const float Melt = 0.75f, Fill = 0.55f;
        for (float t = 0f; t < WaveTime; t += Time.deltaTime)
        {
            float k = t / WaveTime;
            ScreenWave.Set(0.35f + 0.5f * Mathf.Sin(k * Mathf.PI), -5f * k * k); // görüntü aşağı, gittikçe hızlı
            ScreenWave.Fade(1f - Mathf.InverseLerp(Melt - 0.2f, 1f, k));
            TvFeel.Static(0.25f * Mathf.Sin(k * Mathf.PI));
            rewound = 4f * Mathf.InverseLerp(Fill, 1f, k);
            yield return null;
        }
        ScreenWave.Hide();
        TvFeel.Static(0f);
        rewound = 4f;
        yield return new WaitForSeconds(0.3f);
        Story = 2;
        yield return new WaitForSeconds(1.7f);

        yield return Pieces();

        mask = FaceOwn;
        ShowRoom(Own);
        Story = 3;
        ArenaFx.Instance?.Ring(body.position, Color.white, 2f, 14f, 0.6f);
        CameraShake.Shake(0.4f, 0.5f);
        Sfx.Play(Sfx.Lib?.explosion, 0.7f);
        yield return new WaitForSeconds(2.4f);
        if (playerHealth != null) playerHealth.Invulnerable = safe;
        mask = -1;
        rewound = -1f;
        NextPhase();
    }

    // Dört parça oyuncudan çıkar, etrafında döner, sonra sırayla tüplere saplanır; her biri bir tüpü boşaltır
    private IEnumerator Pieces()
    {
        var art = new SpriteRenderer[4];
        var halo = new SpriteRenderer[4];
        for (int i = 0; i < 4; i++)
        {
            Color c = ((EnemyColor)i).ToColor();
            halo[i] = Marker(false, c, 0.9f);
            halo[i].sortingOrder = 14;
            art[i] = MakePiece("CorePiece", Cells("CorePieces", 32)[i], Color.white, 15);
            boardFx.Add(art[i].gameObject);
        }
        void Put(int i, Vector2 at, float glow)
        {
            art[i].transform.position = halo[i].transform.position = at;
            halo[i].color = Fade(((EnemyColor)i).ToColor(), glow);
        }
        float spin = 45f;
        Vector2 Orbit(int i, float r) => PlayerPos + Rotate(Vector2.right * r, spin + i * 90f);

        Sfx.Play(Sfx.Lib?.tubeFull, 0.7f);
        for (float t = 0f; t < PieceRise + 0.6f; t += Time.deltaTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / PieceRise);
            spin += 150f * Time.deltaTime;
            for (int i = 0; i < 4; i++)
            {
                Put(i, Orbit(i, PieceOrbit * k), 0.25f + 0.12f * Mathf.Sin(Time.time * 8f + i));
                art[i].transform.localScale = Vector3.one * (1f + k); // uzaktan da seçilsin
            }
            yield return null;
        }
        for (int i = 0; i < 4; i++)
        {
            Color c = ((EnemyColor)i).ToColor();
            Vector2 from = Orbit(i, PieceOrbit);
            Sfx.Play(Sfx.Lib?.dash, 0.4f);
            for (float t = 0f; t < PieceFly; t += Time.deltaTime)
            {
                float k = t / PieceFly;
                Vector2 p = Vector2.Lerp(from, Tube(i), k * k);
                if (Random.value < 0.5f) ArenaFx.Instance?.Sparks(p, 1, c, 1f, 0.25f, 0.12f);
                Put(i, p, 0.4f);
                spin += 150f * Time.deltaTime;
                for (int o = i + 1; o < 4; o++) Put(o, Orbit(o, PieceOrbit), 0.3f);
                yield return null;
            }
            Drop(art[i]);
            Drop(halo[i]);
            ArenaFx.Instance?.Sparks(Tube(i), 14, c, 7f, 0.4f, 0.16f);
            ArenaFx.Instance?.Ring(Tube(i), c, 0.5f, 4f, 0.3f);
            CameraShake.Shake(0.15f, 0.2f);
            Sfx.Play(Sfx.Lib?.piecePlace, 0.8f);
            mask = i == 3 ? FaceOwn : FaceShock;
            for (float t = 0f; t < DrainStep; t += Time.deltaTime)
            {
                rewound = 4f - i - t / DrainStep;
                Vector2 shake = Random.insideUnitCircle * 0.08f;
                Teleport(Home + shake);
                spin += 150f * Time.deltaTime;
                for (int o = i + 1; o < 4; o++) Put(o, Orbit(o, PieceOrbit), 0.3f);
                yield return null;
            }
            Teleport(Home);
            rewound = 3f - i;
        }
    }

    // Başının üstündeki tüplerin yeri
    private Vector2 Tube(int i) => (Vector2)view.transform.position + new Vector2(-1.5f + i, 2.5f);

    private static void ShowRoom(int room)
    {
        var walls = WallNeon.Instance;
        if (walls == null) return;
        walls.SetRoom(room);
        if (room == Own) walls.SetPlain();
        else walls.SetColor((EnemyColor)room, withFlash: false);
    }

    // ---------- Kendi yüzü ----------

    // Dört oyundan sırayla kısa hareketler (yarıya kadar ikişer, sonra üçer), ardından kendi odasında açık kalır
    private IEnumerator OwnLoop()
    {
        yield return new WaitForSeconds(0.8f);
        var deck = new List<int>();
        int last = -1;
        while (true)
        {
            int moves = Half ? 3 : 2;
            for (int m = 0; m < moves; m++)
            {
                if (deck.Count == 0) deck.AddRange(new[] { 0, 1, 2, 3 });
                int pick = Random.Range(0, deck.Count);
                if (deck[pick] == last) pick = (pick + 1) % deck.Count;
                last = deck[pick];
                deck.RemoveAt(pick);
                yield return Tune(last);
                yield return Rerun(last);
            }
            yield return Tune(Own);
            CurrentAttack = "own";
            yield return Open(OwnOpen);
        }
    }

    // Kanal değişir: kısa karıncalanma, altında oda değişir ve önceki oyundan kalanlar kalkar
    private IEnumerator Tune(int channel)
    {
        CurrentAttack = "static";
        Sfx.Play(Sfx.Lib?.tvStatic, 0.5f);
        for (float t = 0f; t < SnowIn; t += Time.deltaTime)
        {
            TvFeel.Static(Snow * t / SnowIn);
            yield return null;
        }
        ClearLines();
        Settle();
        handsOut = false;
        moveVelocity = Vector2.zero;
        Teleport(Home);
        if (channel != Own) SetColorType((EnemyColor)channel); // uyarılar ve mermiler o oyunun renginde
        sprite.color = ColorType.ToColor();
        ShowRoom(channel);
        for (float t = 0f; t < SnowOut; t += Time.deltaTime)
        {
            TvFeel.Static(Snow * (1f - t / SnowOut));
            yield return null;
        }
        TvFeel.Static(0f);
    }

    private IEnumerator Rerun(int channel)
    {
        switch (channel)
        {
            case 0:
                CurrentAttack = "punch";
                ShowHands();
                yield return Punch(hands[0], false);
                yield return Punch(hands[1], false);
                yield return Clap();
                break;
            case 1:
                CurrentAttack = "rooks";
                yield return Rooks(4);
                yield return Lanes(2);
                break;
            case 2:
                CurrentAttack = "traffic";
                LayRoad();
                road.color = Color.white;
                roadSpeed = 0.7f;
                roadGoal = 1f;
                yield return Traffic();
                yield return Traffic();
                break;
            default:
                CurrentAttack = "leap";
                for (int i = 0; i < 2; i++)
                {
                    yield return Leap();
                    yield return new WaitForSeconds(0.4f);
                }
                break;
        }
        yield return new WaitForSeconds(0.25f);
    }

    // ---------- Son atış ----------

    protected override bool SurviveLethalHit()
    {
        if (Phase != Own) return base.SurviveLethalHit();
        if (lastReady) return false;
        if (!lastStand) BeginLastStand();
        return true;
    }

    private void BeginLastStand()
    {
        lastStand = true;
        StopAllCoroutines();
        ClearLines();
        if (Airborne) Airborne = false;
        OnPhaseEnd();
        TvFeel.Static(0f);
        moveVelocity = Vector2.zero;
        SetHealth(MaxHealth * LastAt * 0.5f);
        if (playerHealth != null) playerHealth.Invulnerable = true; // artık saldırmıyor, havada kalan mermiler de vurmasın
        StartCoroutine(LastStand());
    }

    private IEnumerator LastStand()
    {
        CurrentAttack = "last";
        sprite.color = ColorType.ToColor();
        ShowRoom(Own);
        CameraShake.Shake(0.3f, 0.3f);
        yield return Glide(Home);
        Story = 4;
        yield return new WaitForSeconds(LastTalk);
        SetHealth(1f); // bir isabet yeter
        lastReady = true;
        while (true) // bekler
        {
            ArenaFx.Instance?.Sparks((Vector2)view.transform.position + new Vector2(Random.Range(-1.5f, 1.5f), Random.Range(-1f, 2f)), 3, Color.white, 3f, 0.3f, 0.1f);
            yield return new WaitForSeconds(Random.Range(0.4f, 1.1f));
        }
    }
}
