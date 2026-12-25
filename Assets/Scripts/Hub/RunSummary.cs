using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

// Tur sonucu (GDD 10): eve dönünce kamera TV'ye yaklaşır, bu turun orb'ları ekrandaki dört kasete dolar.
// Kaçınca hepsi kalır; ölünce karıncalanma çoğunu yer. Sonra kalanlar TV'den cüzdana uçar.
// Kapılara bir şey akmaz: oyuncu elle yükler (TubeLoader). Yerler TvSonuc.aseprite (menu_oyun.py) pikselidir.
public class RunSummary : MonoBehaviour
{
    [Header("TV ekranı")]
    [SerializeField] private HomeCamera cam;
    [SerializeField] private GameObject screen;      // ekrandaki her şeyin kökü
    [SerializeField] private SpriteRenderer title, snow;
    [SerializeField] private Sprite[] cells;         // EnemyColor sırasıyla dolgu parçası
    [SerializeField] private Sprite[] noise, snows, digits;
    [SerializeField] private Sprite[] titles;        // kaçtın, koptu, boss yenildi; sonra İngilizceleri
    [SerializeField] private Sprite spark;
    [SerializeField] private Material material;
    [SerializeField] private float screenHeight = 1.625f;

    [Header("Cüzdana uçan orb'lar")]
    [SerializeField] private Transform source;
    [SerializeField] private SpriteRenderer orbPrefab;
    [SerializeField] private Sprite[] orbIcons;
    [SerializeField] private HubHud hud;
    [SerializeField] private int maxVisualOrbs = 30; // renk başına en fazla bu kadar orb uçar
    [SerializeField] private float flightTime = 0.8f;
    [SerializeField] private float stagger = 0.04f;

    // TV'deki sonuç oynarken çocuk yürümez, eşyalar tepki vermez
    public static bool Busy { get; private set; }

    private const float Ppu = 80f, FocusTime = 0.8f, FallTime = 0.28f, CellGap = 0.035f;
    private const int PerRow = 4, Full = 36; // bir kasete sığan parça

    private readonly SpriteRenderer[][] slots = new SpriteRenderer[4][];
    private readonly SpriteRenderer[][] numbers = new SpriteRenderer[4][];
    private bool won, skip;

    private void Awake()
    {
        var state = GameState.Instance;
        won = state.JustWon >= 0; // HomeReturn.Start sıfırlamadan önce
        Busy = state.HasRunResult;
        screen.SetActive(false);
    }

    private void OnDestroy() => Busy = false;

    private IEnumerator Start()
    {
        var state = GameState.Instance;
        if (!state.HasRunResult) yield break;

        int[] kept = new int[4], hand = new int[4];
        for (int i = 0; i < 4; i++)
        {
            kept[i] = state.GetLastRunKept((EnemyColor)i);
            hand[i] = state.GetLastRunHand((EnemyColor)i);
        }
        hud.SetPending(kept);
        while (HomeReturn.Busy) yield return null; // önce kaset dolaba girsin
        yield return new WaitForSeconds(0.5f);     // ekrandaki kar çekilsin
        yield return Show(state, hand, kept);
        Busy = false;
        yield return FlyAll(kept);
        hud.SetPending(new int[4]);
        state.ConsumeRunResult();
    }

    private IEnumerator Show(GameState state, int[] hand, int[] kept)
    {
        bool escaped = state.LastRunEscaped;
        cam.Focus(screen.transform.position, screenHeight * 1.35f, FocusTime);
        yield return new WaitForSeconds(FocusTime * 0.6f);
        Build();
        title.sprite = titles[(escaped ? won ? 2 : 0 : 1) + (Loc.En ? 3 : 0)];
        title.enabled = false;
        screen.SetActive(true);
        yield return Snow(0.18f, 1f);
        while (cam.Moving) yield return null;

        // Parça sayısı orb sayısıyla orantılı: en çok toplanan renk kaseti en fazla doldurur
        int most = Mathf.Max(hand[0], hand[1], hand[2], hand[3]);
        float per = Mathf.Max(1f, most / (float)Full);
        int[] filled = new int[4], stays = new int[4];
        int longest = 0;
        for (int c = 0; c < 4; c++)
        {
            filled[c] = Pieces(hand[c], per);
            stays[c] = Mathf.Min(filled[c], Pieces(kept[c], per));
            longest = Mathf.Max(longest, filled[c]);
        }

        // Dolma: parçalar yukarıdan düşer
        int landed = 0;
        for (float t = 0f; longest > 0 && !Skipped(); t += Time.deltaTime)
        {
            bool done = true;
            int before = landed;
            landed = 0;
            for (int c = 0; c < 4; c++)
            {
                int down = 0;
                for (int i = 0; i < filled[c]; i++)
                {
                    float k = (t - i * CellGap) / FallTime;
                    var cell = slots[c][i];
                    cell.enabled = k > 0f;
                    if (k < 1f) done = false; else down++;
                    k = Mathf.Clamp01(k);
                    Vector2 to = CellAt(c, i);
                    cell.transform.localPosition = new Vector3(to.x, Snap(Mathf.Lerp(0.76f, to.y, k * k)), 0f);
                }
                landed += down;
                Number(c, filled[c] == 0 ? 0 : Mathf.RoundToInt(hand[c] * down / (float)filled[c]));
            }
            if (landed != before) Sfx.Play(Sfx.Lib?.orbPickup, 0.25f);
            if (done) break;
            yield return null;
        }
        for (int c = 0; c < 4; c++)
        {
            for (int i = 0; i < filled[c]; i++) { slots[c][i].enabled = true; slots[c][i].transform.localPosition = CellAt(c, i); }
            Number(c, hand[c]);
        }

        if (escaped)
        {
            title.enabled = true;
            Sfx.Play(Sfx.Lib?.tubeFull, 0.6f);
            yield return Sparks(hand);
            yield return Hold(1.3f);
        }
        else
        {
            yield return Hold(0.4f);
            yield return Lose(hand, kept, filled, stays);
            yield return Hold(1.5f);
        }

        cam.Release(FocusTime);
        yield return new WaitForSeconds(0.2f);
        yield return Snow(0.15f, 1f);
        screen.SetActive(false);
        while (cam.Moving) yield return null;
    }

    private static int Pieces(int orbs, float per) => orbs <= 0 ? 0 : Mathf.Clamp(Mathf.RoundToInt(orbs / per), 1, Full);

    // Ölüm: görüntü bozulur, parçalar üstten karıncalanıp yok olur
    private IEnumerator Lose(int[] hand, int[] kept, int[] filled, int[] stays)
    {
        const float time = 1.5f;
        Vector3 home = screen.transform.localPosition;
        Sfx.Play(Sfx.Lib?.portalEnter, 0.5f);
        for (float t = 0f; t < time && !Skipped(); t += Time.deltaTime)
        {
            float k = t / time;
            int f = (int)(Time.time * 24f);
            for (int c = 0; c < 4; c++)
            {
                float lost = (filled[c] - stays[c]) * k * 1.25f;
                for (int i = stays[c]; i < filled[c]; i++)
                {
                    float over = lost - (filled[c] - 1 - i); // 0'ı geçince karıncalanır, biraz sonra söner
                    slots[c][i].enabled = over < 5f;
                    if (over > 0f) slots[c][i].sprite = noise[(f + i) % noise.Length];
                }
                Number(c, Mathf.RoundToInt(Mathf.Lerp(hand[c], kept[c], k)));
            }
            bool torn = f % 7 < 2;
            screen.transform.localPosition = home + new Vector3(torn ? (f % 2 == 0 ? 2f : -2f) / Ppu : 0f, 0f, 0f);
            SnowFrame(torn ? 0.55f : 0.16f);
            title.enabled = k > 0.5f && f % 5 != 0;
            yield return null;
        }
        screen.transform.localPosition = home;
        snow.enabled = false;
        title.enabled = true;
        for (int c = 0; c < 4; c++)
        {
            for (int i = stays[c]; i < Full; i++) slots[c][i].enabled = false;
            Number(c, kept[c]);
        }
    }

    // Kasetlerin üstünde kısa bir parıltı
    private IEnumerator Sparks(int[] hand)
    {
        var all = new List<SpriteRenderer>();
        for (int c = 0; c < 4; c++)
            if (hand[c] > 0) { var s = Add("Spark", spark, 632); s.transform.localPosition = At(25f + c * 37f, 23f); all.Add(s); }
        for (int i = 0; i < 4; i++)
        {
            foreach (var s in all) s.enabled = i % 2 == 0;
            yield return new WaitForSeconds(0.12f);
        }
        foreach (var s in all) Destroy(s.gameObject);
    }

    private IEnumerator Hold(float time)
    {
        for (float t = 0f; t < time && !Skipped(); t += Time.deltaTime) yield return null;
    }

    // E, boşluk ya da Enter kalanını hızlıca geçer
    private bool Skipped()
    {
        var k = Keyboard.current;
        if (k != null && !GamePause.IsPaused && (k.eKey.wasPressedThisFrame || k.spaceKey.wasPressedThisFrame || k.enterKey.wasPressedThisFrame)) skip = true;
        return skip;
    }

    private IEnumerator Snow(float time, float alpha)
    {
        for (float t = 0f; t < time; t += Time.deltaTime) { SnowFrame(alpha); yield return null; }
        snow.enabled = false;
    }

    private void SnowFrame(float alpha)
    {
        int s = (int)(Time.time * 30f);
        snow.enabled = true;
        snow.color = new Color(1f, 1f, 1f, alpha);
        snow.sprite = snows[s % snows.Length];
        snow.flipX = (s / 2) % 2 == 0;
        snow.flipY = (s / 4) % 2 == 0;
    }

    // ---- Ekran parçaları
    private void Build()
    {
        for (int c = 0; c < 4; c++)
        {
            slots[c] = new SpriteRenderer[Full];
            for (int i = 0; i < Full; i++) { slots[c][i] = Add("Cell", cells[c], 631); slots[c][i].enabled = false; }
            numbers[c] = new SpriteRenderer[4];
            for (int i = 0; i < 4; i++) numbers[c][i] = Add("Digit", digits[0], 631);
            Number(c, 0);
        }
    }

    private SpriteRenderer Add(string name, Sprite sprite, int order)
    {
        var sr = new GameObject(name).AddComponent<SpriteRenderer>();
        sr.transform.SetParent(screen.transform, false);
        sr.sprite = sprite;
        sr.sharedMaterial = material;
        sr.sortingOrder = order;
        return sr;
    }

    private static float Snap(float v) => Mathf.Round(v * Ppu) / Ppu;
    private static Vector3 At(float x, float y) => new Vector3((x - 80f) / Ppu, (65f - y) / Ppu, 0f);
    // Parça çizimi tuvalde (78, 63) köşesindedir
    private static Vector3 CellAt(int c, int i) => new Vector3((14 + c * 37 + i % PerRow * 6 - i / PerRow % 2 - 78) / Ppu, (63 - (90 - i / PerRow * 6)) / Ppu, 0f);

    // Kasetin altındaki sayı; rakam çizimi tuvalin (80, 62) ortasındadır
    private void Number(int c, int value)
    {
        string s = Mathf.Min(value, 9999).ToString();
        for (int i = 0; i < 4; i++)
        {
            var d = numbers[c][i];
            d.enabled = i < s.Length;
            if (!d.enabled) continue;
            d.sprite = digits[s[i] - '0'];
            d.transform.localPosition = new Vector3((25 + c * 37 - 80 + i * 6 - (s.Length - 1) * 3) / Ppu, -45f / Ppu, 0f);
        }
    }

    // ---- Cüzdana uçuş
    private IEnumerator FlyAll(int[] kept)
    {
        var view = Camera.main;
        int flying = 0;
        for (int c = 0; c < 4; c++)
        {
            var color = (EnemyColor)c;
            int amount = kept[c];
            if (amount <= 0) continue;

            // Çok orb varsa her uçan orb birkaç tanesini taşır.
            int visual = Mathf.Min(amount, maxVisualOrbs);
            for (int i = 0; i < visual; i++)
            {
                int part = amount / visual + (i < amount % visual ? 1 : 0);
                flying++;
                StartCoroutine(Fly(view, color, part, () => flying--));
                yield return new WaitForSeconds(stagger);
            }
        }
        while (flying > 0) yield return null;
    }

    private IEnumerator Fly(Camera view, EnemyColor color, int amount, System.Action done)
    {
        var orb = Instantiate(orbPrefab, source.position, Quaternion.identity);
        orb.sprite = orbIcons[(int)color];

        Vector3 start = source.position + (Vector3)(Random.insideUnitCircle * 0.5f);
        Vector3 control = start + Vector3.up * 2f + (Vector3)(Random.insideUnitCircle * 1.2f);

        for (float t = 0f; t < 1f; t += Time.deltaTime / flightTime)
        {
            // Hedef her karede yeniden hesaplanır: cüzdan yazısı genişleyince kayar
            Vector3 end = view.ScreenToWorldPoint(hud.WalletScreenPoint(color));
            end.z = 0f;
            float e = t * t * (3f - 2f * t);
            orb.transform.position = Vector3.Lerp(Vector3.Lerp(start, control, e), Vector3.Lerp(control, end, e), e);
            yield return null;
        }

        Destroy(orb.gameObject);
        hud.Arrive(color, amount);
        Sfx.Play(Sfx.Lib?.orbPickup, 0.3f);
        done();
    }
}
