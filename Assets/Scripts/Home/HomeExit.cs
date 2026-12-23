using UnityEngine;

// Antredeki dış kapı (5d): son boss. Her renk boss'unun parçası kendi yuvasında yanar, dördü tamamsa kapı açılır.
public class HomeExit : Interactable
{
    [SerializeField] private GameObject[] pieces = new GameObject[4]; // EnemyColor sırasıyla

    private static bool Open => GameState.Instance.IsBossOpen(GameState.CoreBoss);

    private void Start()
    {
        for (int i = 0; i < pieces.Length; i++) pieces[i].SetActive(GameState.Instance.IsSealed((EnemyColor)i));
    }

    protected override void Interact()
    {
        if (!Open) return;
        GameState.Instance.PendingBoss = GameState.CoreBoss;
        Sfx.Play(Sfx.Lib?.portalEnter);
        SceneLoader.LoadBoss();
    }

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, Open ? Loc.T("E: Çık", "E: Leave") : Loc.T("Kilitli", "Locked"));
        else HubHud.ClearHint(this);
    }
}
