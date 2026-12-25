using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Salondaki arcade makinesi (GDD 11.3): final boss yenilene kadar zincirli, ekranı kapalı; E'ye basınca zincir sarsılır.
// Boss yenilip eve dönülünce, çocuk ilk yaklaştığında zincir düşer, ekran yanar, zincir birkaç saniye sonra kaybolur. Açıkken E ile arcade turu başlar.
public class ArcadeTable : Interactable
{
    [SerializeField] private GameObject dark, chain, fallen; // sönük ekran ve tabela, saran zincir, yerdeki yığın
    [SerializeField] private GameObject[] lit;               // yalnız açıkken: parlayan ekran
    [SerializeField] private Light2D glow;                   // makinenin ışığı: kilitliyken kısık
    [SerializeField] private float lockedGlow = 0.4f;
    [SerializeField] private float dropRange = 5f;

    private const int ToldOpen = 6; // zincirin düştüğü bir kez görüldü (GameState.HasTold)
    private const float ShakeTime = 0.35f, Pixel = 1f / 16f;

    private Vector3 home;
    private float glowPower;
    private bool chained, moving;

    private static bool Unlocked => GameState.Instance.Data.bossDefeated;

    private IEnumerator Start()
    {
        home = transform.localPosition;
        glowPower = glow.intensity;
        chained = !Unlocked || !GameState.Instance.HasTold(ToldOpen);
        Show();
        fallen.SetActive(false);
        while (chained)
        {
            yield return null;
            if (!Unlocked || moving || HomeReturn.Busy || Vector2.Distance(Player.position, ClosestPoint(Player.position)) > dropRange) continue;
            yield return Drop();
        }
    }

    private void Show()
    {
        chain.SetActive(chained);
        Power(!chained);
    }

    private void Power(bool on)
    {
        dark.SetActive(!on);
        glow.intensity = glowPower * (on ? 1f : lockedGlow);
        foreach (var l in lit) l.SetActive(on);
    }

    protected override void Interact()
    {
        if (chained)
        {
            if (!moving) StartCoroutine(Shake(ShakeTime));
            return;
        }
        Sfx.Play(Sfx.Lib?.portalEnter);
        GameState.Instance.StartArcade();
    }

    // Makine bir piksel sağa sola sarsılır, zincir ters yöne oynar
    private IEnumerator Shake(float time)
    {
        moving = true;
        Sfx.Play(Sfx.Lib?.uiClick, 0.8f);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            int side = (int)(t * 26f) % 2 == 0 ? 1 : -1;
            transform.localPosition = home + Vector3.right * side * Pixel;
            chain.transform.localPosition = new Vector3(-2f * side, (int)(t * 13f) % 2, 0f) * Pixel;
            yield return null;
        }
        transform.localPosition = home;
        chain.transform.localPosition = Vector3.zero;
        moving = false;
    }

    private IEnumerator Drop()
    {
        yield return Shake(0.7f);
        moving = true;
        Sfx.Play(Sfx.Lib?.weaponUnlock, 0.8f);
        for (float t = 0f; t < 0.22f; t += Time.deltaTime) // zincir kayıp yere iner
        {
            float k = t / 0.22f;
            chain.transform.localPosition = Vector3.down * Mathf.Round(k * k * 26f) * Pixel;
            yield return null;
        }
        chain.transform.localPosition = Vector3.zero;
        chain.SetActive(false);
        fallen.SetActive(true);
        yield return new WaitForSeconds(0.35f);
        for (int i = 0; i < 5; i++) // ekran titreyerek yanar
        {
            chained = i % 2 != 0;
            Power(!chained);
            yield return new WaitForSeconds(i % 2 == 0 ? 0.07f : 0.11f);
        }
        moving = false;
        GameState.Instance.MarkTold(ToldOpen);
        if (Near) NearChanged(true);

        // İşi biten zincir ve kilit silinir
        yield return new WaitForSeconds(2.5f);
        var pile = fallen.GetComponent<SpriteRenderer>();
        for (int i = 5; i > 0; i--)
        {
            pile.color = new Color(1f, 1f, 1f, i / 6f);
            yield return new WaitForSeconds(0.1f);
        }
        fallen.SetActive(false);
    }

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, chained ? Loc.T("Kilitli", "Locked") : Loc.T("E: Arcade", "E: Arcade"));
        else HubHud.ClearHint(this);
    }
}
