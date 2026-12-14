using UnityEngine;

// Odanın arka (alt) duvarındaki boss kapısı (GDD 11.1, 12). Üstünde 4 renk ışığı var:
// her tüp dolunca kendi rengindeki ışık yanar, dördü de yanınca kapı açılır ve E ile girilir.
public class BossDoor : Interactable
{
    [SerializeField] private SpriteRenderer[] lights = new SpriteRenderer[4]; // kırmızı, mavi, sarı, yeşil
    [SerializeField] private SpriteRenderer body;
    [SerializeField] private Color closedColor = new Color32(0x2A, 0x2E, 0x45, 0xFF);
    [SerializeField] private Color openColor = new Color32(0xB5, 0x8C, 0xFF, 0xFF);

    private bool open;
    private bool near;

    private void Start() => Refresh();

    // Tüplere yükleme sürerken ışıklar hemen yansın diye her karede bakılır (4 karşılaştırma, ucuz)
    private void LateUpdate()
    {
        Refresh();
        if (open && body != null)
            body.color = Color.Lerp(openColor, Color.white, 0.15f + 0.15f * Mathf.Sin(Time.time * 3f));
    }

    private void Refresh()
    {
        var state = GameState.Instance;
        for (int i = 0; i < 4 && i < lights.Length; i++)
        {
            if (lights[i] == null) continue;
            Color c = ((EnemyColor)i).ToColor();
            lights[i].color = state.IsTubeFull((EnemyColor)i) ? c : Color.Lerp(Color.black, c, 0.25f);
        }
        bool nowOpen = state.AllTubesFull;
        if (nowOpen == open) return;
        open = nowOpen;
        if (body != null) body.color = open ? openColor : closedColor;
        if (open) Sfx.Play(Sfx.Lib?.tubeFull);
        if (near) ShowHint(); // oyuncu kapının önündeyken açılırsa yazı da değişsin
    }

    private void ShowHint() => HubHud.SetHint(this, open ? Loc.T("E: boss'a gir", "E: enter the boss") : Loc.T("Kapı kapalı: dört tüpü de doldur", "Door closed: fill all four tubes"));

    protected override void NearChanged(bool isNear)
    {
        near = isNear;
        if (near) ShowHint();
        else HubHud.ClearHint(this);
    }

    protected override void Interact()
    {
        if (!open) return;
        Sfx.Play(Sfx.Lib?.portalEnter);
        SceneLoader.LoadBoss();
    }
}
