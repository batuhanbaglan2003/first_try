using System.Collections;
using UnityEngine;

// Renk odasında saklı kaset (5d). İlk E eşyayı açar (dolap, makine, kapak, yorgan), ikinci E kaseti alır.
// Çocuk uzaklaşınca eşya kapanır. Kaset kayda yazılır, odaya kucakta taşınır (HomeInsert); kablonun çekilmesi HomeCable'da.
public class HomeCassette : Interactable
{
    [SerializeField] private EnemyColor color;
    [SerializeField] private Rect zone;                    // eşyanın yerdeki alanı (dünya)
    [SerializeField] private SpriteRenderer hide;          // eşya, kapalıdan açığa kareleriyle
    [SerializeField] private Sprite[] hideFrames;
    [SerializeField] private GameObject cableClosed, cableOpen; // kablonun eşyanın üstündeki ucu
    [SerializeField] private SpriteRenderer tape;
    [SerializeField] private AudioClip sound;              // eşyanın açılma sesi

    private const float RiseTime = 0.3f, HoldTime = 0.9f, OverHead = 2.1f, LowerTime = 0.2f, Chest = 0.5f, FrameTime = 0.07f;

    // Alınan kaset havada: daha kucağa inmedi (HomeInsert)
    public static bool Rising { get; private set; }

    private bool isOpen, flying;
    private int frame;       // eşyanın o anki karesi
    private float frameAge;
    private int tapeOrder;

    private bool Taken => GameState.Instance.HasCassette(color);

    protected override Vector3 ClosestPoint(Vector3 from) => HomeToy.Closest(zone, from);

    private void Start()
    {
        tapeOrder = tape.sortingOrder;
        Refresh();
        GameState.Instance.Changed += Refresh;
    }

    private void OnDestroy()
    {
        Rising = false;
        if (GameState.HasInstance) GameState.Instance.Changed -= Refresh;
    }

    private void Refresh()
    {
        bool taken = Taken;
        bool full = frame == hideFrames.Length - 1; // kaset ve kablonun ucu eşya tam açılınca görünür
        hide.sprite = hideFrames[frame];
        cableClosed.SetActive(frame == 0 && !taken);
        cableOpen.SetActive(full && !taken);
        if (!flying) tape.gameObject.SetActive(full && !taken);
    }

    // Eşya kare kare açılır, kapanır. Interactable.Update kendi işini yaptığı için burada LateUpdate.
    private void LateUpdate()
    {
        int target = isOpen ? hideFrames.Length - 1 : 0;
        if (frame == target) return;
        frameAge += Time.deltaTime;
        if (frameAge < FrameTime) return;
        frameAge = 0f;
        frame += frame < target ? 1 : -1;
        Refresh();
    }

    protected override void Interact()
    {
        if (isOpen && !Taken)
        {
            if (frame < hideFrames.Length - 1) return; // daha açılıyor
            flying = Rising = true;
            StartCoroutine(Rise());
            Sfx.Play(Sfx.Lib?.weaponUnlock);
            GameState.Instance.TakeCassette(color);
        }
        else
        {
            isOpen = !isOpen;
            Sfx.Play(sound);
            Refresh();
        }
        SetHint();
    }

    protected override void NearChanged(bool near)
    {
        if (near) { SetHint(); return; }
        HubHud.ClearHint(this);
        if (!isOpen) return;
        isOpen = false;
        Refresh();
    }

    private void SetHint() => HubHud.SetHint(this, !isOpen ? Loc.T("E: Aç", "E: Open") : Taken ? Loc.T("E: Kapat", "E: Close") : Loc.T("E: Al", "E: Take"));

    // Kaset çocuğun başının üstüne yükselir, kısa süre durur, kucağına iner
    private IEnumerator Rise()
    {
        var t = tape.transform;
        Vector3 from = tape.bounds.center, offset = t.position - from;
        tape.sortingOrder = 595;
        for (float s = 0f; s < RiseTime + HoldTime + LowerTime; s += Time.deltaTime)
        {
            Vector3 to = Player.position + Vector3.up * Mathf.Lerp(OverHead, Chest, (s - RiseTime - HoldTime) / LowerTime);
            t.position = Vector3.Lerp(from, to, Mathf.SmoothStep(0f, 1f, s / RiseTime)) + offset;
            yield return null;
        }
        flying = Rising = false;
        t.localPosition = Vector3.zero;
        tape.sortingOrder = tapeOrder;
        Refresh();
    }
}
