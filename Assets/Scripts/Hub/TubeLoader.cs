using UnityEngine;

// Renkli kapı (GDD 10): önünde E basılı tutulunca cüzdandan bu kapıya orb akar.
// Akış saniyede 10 orb'la başlar, basılı tuttukça hızlanır (en fazla saniyede 200).
// Giren orb geri çıkmaz, kapı 1500'de dolar. Bırakınca kaydedilir.
public class TubeLoader : Interactable
{
    [SerializeField] private Tube tube;
    [SerializeField] private Sprite[] orbIcons;
    [SerializeField] private SpriteRenderer orbPrefab; // oyuncudan kapıya uçan küçük orb
    [SerializeField] private float startRate = 10f;
    [SerializeField] private float maxRate = 200f;
    [SerializeField] private float rampFactor = 3f;     // ilk saniyeden sonra her saniye akış 3 katına çıkar
    [SerializeField] private float visualEvery = 0.06f;
    [SerializeField] private float flightTime = 0.35f;

    private float holdTime;
    private float carry;       // küsurat: bir sonraki karede aktarılır
    private float visualTimer;
    private int movedThisHold;
    private bool gifted;       // bu basış pilotun orb'uyla başladı: bitince oyuncunun orb'u akmaz

    protected override void Interact() { } // basılı tutma WhileHeld'de

    protected override bool CanReach() => Mathf.Abs(Player.position.x - transform.position.x) < 0.9f
        && !GameState.Instance.IsTubeFull(tube.Color); // dolan kapıda E yoktur, itilir

    protected override void WhileHeld(float dt)
    {
        var state = GameState.Instance;
        EnemyColor color = tube.Color;
        if (holdTime == 0f) gifted = state.DoorGift > 0;
        if (state.IsTubeFull(color) || (gifted ? state.DoorGift : state.GetWallet(color)) <= 0)
        {
            RefreshHint();
            return;
        }

        holdTime += dt;
        float rate = holdTime < 1f ? startRate : Mathf.Min(maxRate, startRate * Mathf.Pow(rampFactor, holdTime - 1f));
        carry += rate * dt;
        int n = Mathf.FloorToInt(carry);
        if (n > 0)
        {
            carry -= n;
            int moved = state.LoadTube(color, n);
            if (moved > 0)
            {
                movedThisHold += moved;
                tube.AddShown(moved);
            }
        }

        visualTimer -= dt;
        if (visualTimer <= 0f)
        {
            visualTimer = visualEvery;
            StartCoroutine(FlyOrb());
            Sfx.Play(Sfx.Lib?.tubeFlow, 0.25f);
        }
        RefreshHint();
    }

    protected override void HoldEnded()
    {
        holdTime = 0f;
        carry = 0f;
        if (movedThisHold > 0) GameState.Instance.SaveLoad();
        movedThisHold = 0;
    }

    protected override void NearChanged(bool near)
    {
        tube.ShowCount = near;
        if (near) RefreshHint();
        else HubHud.ClearHint(this);
    }

    private void RefreshHint()
    {
        var state = GameState.Instance;
        string hint = state.IsTubeFull(tube.Color) ? ""
                    : state.DoorGift <= 0 && state.GetWallet(tube.Color) <= 0 ? Loc.T("Bu renkte orb'un yok", "No orbs of this color")
                    : Loc.T("E basılı tut: orb ver", "Hold E: give orbs");
        HubHud.SetHint(this, hint);
    }

    private System.Collections.IEnumerator FlyOrb()
    {
        var orb = Instantiate(orbPrefab, Player.position, Quaternion.identity);
        orb.sprite = orbIcons[(int)tube.Color];
        Vector3 start = Player.position + (Vector3)(Random.insideUnitCircle * 0.3f);
        Vector3 end = tube.Mouth;
        Vector3 control = (start + end) / 2f + Vector3.up * 1f + (Vector3)(Random.insideUnitCircle * 0.5f);
        for (float t = 0f; t < 1f; t += Time.deltaTime / flightTime)
        {
            float e = t * t;
            orb.transform.position = Vector3.Lerp(Vector3.Lerp(start, control, e), Vector3.Lerp(control, end, e), e);
            yield return null;
        }
        Destroy(orb.gameObject);
    }
}
