using UnityEngine;

// Odanın arka (alt) duvarındaki boss kapısı (GDD 11.1, 12). Üstünde 4 renk ışığı var:
// tüp dolunca o rengin ışığı yanıp söner (boss'u açık), boss yenilip tüp mühürlenince sabit yanar.
// Dolu tüpün boss'una istenince tekrar girilir (mühürlü olsa da); Çekirdek de açıldıktan sonra hep açık kalır.
// Açık boss varsa kapı açıktır. Birden fazlaysa Q ile hangisine girileceği seçilir, E ile girilir.
// Dört tüp de mühürlenince Çekirdek açılır.
public class BossDoor : Interactable
{
    [SerializeField] private SpriteRenderer[] lights = new SpriteRenderer[4]; // kırmızı, mavi, sarı, yeşil
    [SerializeField] private SpriteRenderer body;
    [SerializeField] private Color closedColor = new Color32(0x2A, 0x2E, 0x45, 0xFF);
    [SerializeField] private Color openColor = new Color32(0xB5, 0x8C, 0xFF, 0xFF);

    private bool open;
    private bool near;
    private int target = -1; // girilecek boss: 0-3 renk, 4 Çekirdek
    private string shownHint;

    private void Start() => Refresh();

    // Tüplere yükleme sürerken ışıklar hemen yansın diye her karede bakılır (ucuz)
    private void LateUpdate()
    {
        Refresh();
        if (near && open && !HubPanels.AnyOpen && !GamePause.IsPaused)
        {
            var kb = UnityEngine.InputSystem.Keyboard.current;
            if (kb != null && kb.qKey.wasPressedThisFrame) target = NextOpen(target);
        }
        if (near) ShowHint();
        if (open && body != null)
        {
            Color c = target >= 0 && target < 4 ? ((EnemyColor)target).ToColor() : openColor;
            body.color = Color.Lerp(c, Color.white, 0.15f + 0.15f * Mathf.Sin(Time.time * 3f));
        }
    }

    private void Refresh()
    {
        var state = GameState.Instance;
        bool blink = Mathf.FloorToInt(Time.time * 3f) % 2 == 0;
        for (int i = 0; i < 4 && i < lights.Length; i++)
        {
            if (lights[i] == null) continue;
            var color = (EnemyColor)i;
            Color c = color.ToColor();
            Color dim = Color.Lerp(Color.black, c, 0.25f);
            if (state.IsSealed(color)) lights[i].color = i == target ? Color.Lerp(c, Color.white, blink ? 0.4f : 0f) : c;
            else if (state.IsBossOpen(i)) lights[i].color = blink || i == target ? Color.Lerp(c, Color.white, i == target ? 0.4f : 0f) : dim;
            else lights[i].color = dim;
        }

        if (target < 0 || !state.IsBossOpen(target)) target = NextOpen(target);
        bool nowOpen = target >= 0;
        if (nowOpen == open) return;
        open = nowOpen;
        if (body != null) body.color = open ? openColor : closedColor;
        if (open) Sfx.Play(Sfx.Lib?.tubeFull);
    }

    // Sıradaki açık boss (Q ile sırayla: renkler, sonra Çekirdek); yoksa -1.
    // İlk seçim: henüz yenilmemiş bir renk boss'u, yoksa Çekirdek.
    private static int NextOpen(int from)
    {
        var state = GameState.Instance;
        if (from < 0)
        {
            for (int i = 0; i < 4; i++)
                if (state.IsBossOpen(i) && !state.IsSealed((EnemyColor)i)) return i;
            if (state.IsBossOpen(GameState.CoreBoss)) return GameState.CoreBoss;
        }
        for (int k = 1; k <= 5; k++)
        {
            int i = ((from < 0 ? -1 : from) + k + 5) % 5;
            if (state.IsBossOpen(i)) return i;
        }
        return -1;
    }

    private static int OpenCount()
    {
        int n = 0;
        for (int i = 0; i <= GameState.CoreBoss; i++)
            if (GameState.Instance.IsBossOpen(i)) n++;
        return n;
    }

    private static string BossName(int boss) => boss switch
    {
        0 => Loc.T("KOÇ", "THE RAM"),
        1 => Loc.T("GÖZCÜ", "THE WATCHER"),
        2 => Loc.T("KOVAN", "THE HIVE"),
        3 => Loc.T("SPOR", "THE SPORE"),
        _ => Loc.T("ÇEKİRDEK", "THE CORE"),
    };

    private void ShowHint()
    {
        string text;
        if (!open) text = Loc.T("Kapı kapalı: bir tüpü doldur", "Door closed: fill a tube");
        else
        {
            string name = BossName(target);
            if (target < 4) name = $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)target).ToColor())}>{name}</color>";
            text = "E: " + name;
            if (OpenCount() > 1) text += Loc.T("   Q: değiştir", "   Q: switch");
        }
        if (text == shownHint) return;
        shownHint = text;
        HubHud.SetHint(this, text);
    }

    protected override void NearChanged(bool isNear)
    {
        near = isNear;
        shownHint = null;
        if (near) ShowHint();
        else HubHud.ClearHint(this);
    }

    protected override void Interact()
    {
        if (!open || target < 0) return;
        GameState.Instance.PendingBoss = target;
        Sfx.Play(Sfx.Lib?.portalEnter);
        SceneLoader.LoadBoss();
    }
}
