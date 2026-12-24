using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

// TV'nin önündeki minder (5d): E ile oturulur, çocuk kolu alır, kamera ekrana yaklaşır,
// ekranda kaset seçilir, kamera ekranın içine girer ve oyun başlar. Kendi kaseti genel arenayı,
// renkli kaset o rengin görevini açar (GDD 12.0). Renkli kasetler bulunana kadar kilitlidir.
// Boss'u yenilmiş kaset görevi değil, kanal seçimini açar (HomeReplay).
public class HomeSeat : Interactable
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private GameObject padFloor;   // yerde duran kol ve kablosu
    [SerializeField] private GameObject padCable;   // kol elindeyken kablo
    [SerializeField] private GameObject menu;       // ekrandaki kaset seçimi
    [SerializeField] private Transform frame;       // seçili kasetin çerçevesi
    [SerializeField] private Transform[] cassettes; // soldan sağa: kırmızı, mavi, kendi, sarı, yeşil
    [SerializeField] private Sprite[] found;        // bulunan kasetlerin kilitsiz hâli, EnemyColor sırasıyla
    [SerializeField] private SpriteRenderer flash;  // ekrana girerken beyazlık
    [SerializeField] private HomeReplay replay;     // bitmiş kasetin üç oyunu
    [SerializeField] private Vector2 seat;          // çocuğun oturduğu yer (ayak)
    [SerializeField] private Vector2 screenCenter;
    [SerializeField] private float screenHeight = 1.625f;
    [SerializeField] private float step = 0.3875f;  // iki kaset arası

    private const int Own = 2;
    private const float ZoomTime = 1.3f;

    [SerializeField] private bool night;             // kopya evde: arenaya girer; gerçek evde: kopya eve geçer

    public static bool IsSeated { get; private set; }

    private bool busy;
    private int selected = Own;
    private float shake;

    protected override bool CanReach() => !busy && !HomeCargo.Waiting; // açılışta önce kaset takılır

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, Loc.T("E: Oyna", "E: Play"));
        else HubHud.ClearHint(this);
    }

    private void OnDestroy() => IsSeated = false;

    protected override void Interact()
    {
        if (busy) return;
        if (HomeCargo.Playing) // açılış: kaset seçilmez, çocuk içeri çekilir
        {
            busy = true;
            child.Sit(seat);
            HomeCargo.Current.Enter();
        }
        else StartCoroutine(Play());
    }

    private IEnumerator Play()
    {
        busy = IsSeated = true;
        selected = Own;
        shake = 0f;
        child.Sit(seat);
        yield return new WaitForSeconds(0.45f);
        SetPad(true);
        yield return new WaitForSeconds(0.35f);
        cam.Focus(screenCenter, screenHeight * 1.35f, ZoomTime);
        yield return new WaitForSeconds(ZoomTime * 0.7f);
        for (int i = 0; night && i < cassettes.Length; i++)
        {
            if (i != Own && CanPlay(i)) cassettes[i].GetComponent<SpriteRenderer>().sprite = found[(int)ColorOf(i)];
        }
        Place();
        menu.SetActive(true);
        while (cam.Moving) yield return null;
        yield return null;

        while (true)
        {
            var k = Keyboard.current;
            if (k != null)
            {
                int move = (k.dKey.wasPressedThisFrame || k.rightArrowKey.wasPressedThisFrame ? 1 : 0)
                         - (k.aKey.wasPressedThisFrame || k.leftArrowKey.wasPressedThisFrame ? 1 : 0);
                if (move != 0) selected = Mathf.Clamp(selected + move, 0, cassettes.Length - 1);
                if (k.escapeKey.wasPressedThisFrame) break;
                if (k.eKey.wasPressedThisFrame || k.enterKey.wasPressedThisFrame || k.spaceKey.wasPressedThisFrame)
                {
                    if (Finished(selected))
                    {
                        yield return replay.Choose(ColorOf(selected));
                        if (replay.Chosen >= 0) { yield return Enter(); yield break; }
                        continue;
                    }
                    if (CanPlay(selected)) { yield return Enter(); yield break; }
                    shake = 0.25f; // kilitli: yerinde titrer
                }
            }
            shake = Mathf.Max(0f, shake - Time.deltaTime);
            Place();
            yield return null;
        }

        // Vazgeçti: kamera geri çekilir, kolu bırakıp kalkar
        cam.Release(ZoomTime * 0.7f);
        yield return new WaitForSeconds(0.25f);
        menu.SetActive(false);
        while (cam.Moving) yield return null;
        SetPad(false);
        child.Stand(seat + Vector2.down * 0.6f);
        busy = IsSeated = false;
    }

    private static EnemyColor ColorOf(int slot) => (EnemyColor)(slot < Own ? slot : slot - 1);
    private bool CanPlay(int slot) => slot == Own || (night && GameState.Instance.HasCassette(ColorOf(slot)));

    private bool Finished(int slot) => slot != Own && CanPlay(slot) && replay != null && GameState.Instance.IsSealed(ColorOf(slot));

    private IEnumerator Enter()
    {
        const float time = 0.7f;
        bool again = Finished(selected);
        cam.Focus(again ? (Vector3)screenCenter : cassettes[selected].GetComponent<SpriteRenderer>().bounds.center, screenHeight * 0.12f, time);
        flash.gameObject.SetActive(true);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            float a = Mathf.Clamp01((t / time - 0.4f) / 0.6f);
            flash.color = new Color(1f, 1f, 1f, a);
            yield return null;
        }
        flash.color = Color.white;
        yield return null;
        if (night)
        {
            Sfx.Play(Sfx.Lib?.portalEnter);
            if (again) GameState.Instance.StartReplay(ColorOf(selected), (GameState.Replay)replay.Chosen);
            else if (selected == Own) SceneLoader.LoadArena();
            else GameState.Instance.StartMission(ColorOf(selected));
        }
        else SceneLoader.LoadHome();
    }

    private void SetPad(bool held)
    {
        padFloor.SetActive(!held);
        padCable.SetActive(held);
    }

    private void Place()
    {
        float off = shake > 0f ? Mathf.Sin(shake * 70f) * 0.02f : 0f;
        for (int i = 0; i < cassettes.Length; i++)
            cassettes[i].localPosition = new Vector3(i == selected ? off : 0f, i == selected ? 0.04f : 0f, 0f);
        frame.localPosition = new Vector3((selected - Own) * step + off, 0.04f, 0f);
    }
}
