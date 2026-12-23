using UnityEngine;

// Salondaki arcade makinesi (GDD 11.3): final boss yenilene kadar kilitli, ekranı sönük.
// Açıkken E ile arcade turu başlar.
public class ArcadeTable : Interactable
{
    [SerializeField] private SpriteRenderer screen; // makinenin ekranı: kilitliyken sönük

    private static bool Unlocked => GameState.Instance.Data.bossDefeated;

    private void Start()
    {
        Refresh();
        GameState.Instance.Changed += Refresh;
    }

    private void OnDestroy()
    {
        if (GameState.HasInstance) GameState.Instance.Changed -= Refresh;
    }

    private void Refresh() => screen.color = Unlocked ? new Color32(0x8A, 0xE6, 0xFF, 0xFF) : new Color32(0x2A, 0x2E, 0x40, 0xFF);

    protected override void Interact()
    {
        if (!Unlocked) return;
        Sfx.Play(Sfx.Lib?.portalEnter);
        GameState.Instance.StartArcade();
    }

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, Unlocked ? Loc.T("E: Arcade", "E: Arcade") : Loc.T("Kilitli", "Locked"));
        else HubHud.ClearHint(this);
    }
}
