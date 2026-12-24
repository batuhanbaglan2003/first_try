using System.Collections;
using UnityEngine;

// Antredeki dış kapı (5d): son boss. Her renk boss'unun parçası mühürdeki çeyreğine E ile takılır;
// dördü tamamsa kapının kenarları yanar ve girilir.
public class HomeExit : Interactable
{
    [SerializeField] private GameObject[] pieces = new GameObject[4]; // EnemyColor sırasıyla
    [SerializeField] private Vector2[] sockets = new Vector2[4];
    [SerializeField] private SpriteRenderer seam;                     // kapının kenarındaki ışık

    private const float FlashTime = 0.7f;
    static readonly Color OpenColor = new Color32(0xFF, 0xF4, 0xD0, 0xFF);

    private bool near, flashing;

    private static bool Placed(int i) => HomeReturn.Current != null ? HomeReturn.Current.IsPlaced((EnemyColor)i) : GameState.Instance.IsPiecePlaced((EnemyColor)i);
    private static int Carried => HomeReturn.Current != null ? HomeReturn.Current.Carried : -1;
    private static bool AllPlaced => Placed(0) && Placed(1) && Placed(2) && Placed(3);
    private static bool Open => AllPlaced || GameState.Instance.Data.bossDefeated;

    protected override bool WorksAlone => true;

    protected override void Interact()
    {
        if (Carried >= 0) { StartCoroutine(Place(Carried)); return; }
        if (!Open) return;
        GameState.Instance.PendingBoss = GameState.CoreBoss;
        Sfx.Play(Sfx.Lib?.portalEnter);
        SceneLoader.LoadBoss();
    }

    private IEnumerator Place(int color)
    {
        flashing = true;
        yield return HomeReturn.Current.Place(sockets[color]);
        Color c = Color.Lerp(((EnemyColor)color).ToColor(), Color.white, 0.35f);
        seam.enabled = true;
        for (float t = 0f; t < FlashTime; t += Time.deltaTime)
        {
            c.a = 1f - t / FlashTime;
            seam.color = c;
            yield return null;
        }
        flashing = false;
        HomeReturn.Current.PlaceDone();
        if (AllPlaced) Sfx.Play(Sfx.Lib?.doorOpen);
    }

    private void LateUpdate()
    {
        for (int i = 0; i < pieces.Length; i++)
            if (pieces[i].activeSelf != Placed(i)) pieces[i].SetActive(Placed(i));
        if (!flashing)
        {
            seam.enabled = AllPlaced;
            Color c = OpenColor;
            c.a = 0.75f + 0.25f * Mathf.Sin(Time.time * 2.2f);
            seam.color = c;
        }
        if (near) HubHud.SetHint(this, flashing ? "" : Carried >= 0 ? Loc.T("E: Tak", "E: Place") : Open ? Loc.T("E: Çık", "E: Leave") : Loc.T("Kilitli", "Locked"));
    }

    protected override void NearChanged(bool isNear)
    {
        near = isNear;
        if (!near) HubHud.ClearHint(this);
    }
}
