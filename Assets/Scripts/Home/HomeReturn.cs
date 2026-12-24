using System.Collections;
using UnityEngine;

// Renk boss'u yenilince eve dönüş (GDD 12.0): görevin kaseti konsoldan çıkıp TV'nin üstündeki camlı dolaba girer,
// kazanılan parça TV'den çıkıp çocuğun yanında süzülür. Parçayı dış kapıya oyuncu takar (HomeExit).
public class HomeReturn : MonoBehaviour
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private GameObject[] shelf = new GameObject[4];   // dolaptaki kasetler, EnemyColor sırasıyla
    [SerializeField] private SpriteRenderer[] inside = new SpriteRenderer[2]; // sol ve sağ gözler, kapak açıkken
    [SerializeField] private SpriteRenderer[] leaves = new SpriteRenderer[2];
    [SerializeField] private Sprite[] leafLeft, leafRight;             // aralık, açık
    [SerializeField] private GameObject emptyConsole;                  // konsolda kaset yokken
    [SerializeField] private SpriteRenderer tape, piece, pieceHalo, tapeHalo;
    [SerializeField] private Sprite[] tapes, pieces;
    [SerializeField] private Sprite[] sparks;
    [SerializeField] private Vector2 consoleSlot, tvScreen, look;
    [SerializeField] private Vector2[] shelfSlots = new Vector2[4];

    private const float PopTime = 0.28f, FlyTime = 0.75f, LeafTime = 0.09f, PlaceTime = 0.5f;

    public static HomeReturn Current { get; private set; }
    // Sahne oynarken çocuk yürümez, eşyalar tepki vermez
    public static bool Busy { get => busy || HomeInsert.Busy || HomeEnding.Playing; private set => busy = value; }
    private static bool busy;

    private int carried = -1;
    private bool following;
    private Vector2 velocity, position;
    private int test = -1, lastTest; // yalnız Editor: J ile denenen renk, kayda yazılmaz

    public int Carried => following ? carried : -1;
    public bool IsPlaced(EnemyColor c) => (int)c != test && GameState.Instance.IsPiecePlaced(c);

    private void Awake()
    {
        Current = this;
        Busy = GameState.Instance.JustWon >= 0;
    }

    private void OnDestroy()
    {
        if (Current != this) return;
        Current = null;
        Busy = false;
    }

    private void Start()
    {
        tape.gameObject.SetActive(false);
        emptyConsole.SetActive(false);
        ShowLeaf(0, -1);
        ShowLeaf(1, -1);
        ShowPiece(false);
        int won = GameState.Instance.JustWon;
        GameState.Instance.JustWon = -1;
        for (int i = 0; i < 4; i++) shelf[i].SetActive(i != won && GameState.Instance.IsSealed((EnemyColor)i));
        if (won >= 0) StartCoroutine(Return(won));
        else NextPiece((Vector2)child.transform.position + Vector2.up);
    }

    // Takılmayı bekleyen parça varsa çocuğun yanında süzülür
    private void NextPiece(Vector2 from)
    {
        carried = -1;
        if (test >= 0) carried = test;
        else
            for (int i = 0; i < 4 && carried < 0; i++)
                if (GameState.Instance.IsSealed((EnemyColor)i) && !IsPlaced((EnemyColor)i)) carried = i;
        following = carried >= 0;
        ShowPiece(following);
        if (!following) return;
        piece.sprite = pieces[carried];
        pieceHalo.color = ((EnemyColor)carried).ToColor();
        position = from;
        velocity = Vector2.zero;
    }

    private void ShowPiece(bool on)
    {
        piece.gameObject.SetActive(on);
        if (!on) following = false;
    }

    private void ShowLeaf(int side, int frame) // -1 kapalı, 0 aralık, 1 açık
    {
        inside[side].enabled = leaves[side].enabled = frame >= 0;
        if (frame >= 0) leaves[side].sprite = (side == 0 ? leafLeft : leafRight)[frame];
    }

    private IEnumerator Return(int won)
    {
        Busy = true;
        var color = (EnemyColor)won;
        int side = won / 2;
        cam.Look(look, 0.01f);
        shelf[won].SetActive(false);
        emptyConsole.SetActive(true);
        tape.sprite = tapes[won];
        tapeHalo.color = color.ToColor();
        tape.gameObject.SetActive(true);
        SetAt(tape.transform, consoleSlot);
        yield return new WaitForSeconds(0.6f); // ekrandaki kar çekilsin

        // Kaset yerinden fırlar, ışık izi bırakarak dolaba süzülür
        Sfx.Play(Sfx.Lib?.tapeOut);
        Vector2 up = consoleSlot + Vector2.up * 0.6f;
        for (float t = 0f; t < PopTime; t += Time.deltaTime)
        {
            float k = 1f - t / PopTime;
            SetAt(tape.transform, Vector2.Lerp(consoleSlot, up, 1f - k * k));
            yield return null;
        }
        yield return new WaitForSeconds(0.2f);
        Vector2 slot = shelfSlots[won], bend = new Vector2(up.x, slot.y + 0.4f);
        float trail = 0f;
        for (float t = 0f; t < FlyTime; t += Time.deltaTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / FlyTime);
            Vector2 at = Vector2.Lerp(Vector2.Lerp(up, bend, k), Vector2.Lerp(bend, slot, k), k);
            SetAt(tape.transform, at);
            ShowLeaf(side, t > 0.35f ? 1 : t > 0.35f - LeafTime ? 0 : -1);
            trail += Time.deltaTime;
            if (trail > 0.09f) { trail = 0f; Spark(at, Random.insideUnitCircle * 0.3f); }
            yield return null;
        }
        shelf[won].SetActive(true);
        tape.gameObject.SetActive(false);
        Sfx.Play(Sfx.Lib?.tapeIn);
        for (int i = 0; i < 4; i++) Spark(slot, Quaternion.Euler(0f, 0f, 45f + i * 90f) * Vector2.right * 1.1f);
        yield return new WaitForSeconds(0.35f);
        ShowLeaf(side, 0);
        yield return new WaitForSeconds(LeafTime);
        ShowLeaf(side, -1);
        emptyConsole.SetActive(false); // oyunun kendi kaseti geri geldi

        // Parça ekrandan çıkar, çocuğun yanına gelir
        yield return new WaitForSeconds(0.2f);
        Sfx.Play(Sfx.Lib?.tubeFull, 0.7f);
        for (int i = 0; i < 6; i++) Spark(tvScreen, Quaternion.Euler(0f, 0f, i * 60f) * Vector2.right * 1.4f);
        NextPiece(tvScreen);
        yield return new WaitForSeconds(0.7f);
        cam.Release(0.6f);
        Busy = false;
    }

    // Dış kapı: parça yerine uçar, oturunca kayda yazılır
    public IEnumerator Place(Vector2 socket)
    {
        Busy = true;
        following = false;
        Vector2 from = position, bend = new Vector2(socket.x + 1.2f, (from.y + socket.y) * 0.5f);
        Sfx.Play(Sfx.Lib?.dash, 0.4f);
        for (float t = 0f; t < PlaceTime; t += Time.deltaTime)
        {
            float k = t / PlaceTime;
            k *= k;
            position = Vector2.Lerp(Vector2.Lerp(from, bend, k), Vector2.Lerp(bend, socket, k), k);
            SetAt(piece.transform, position);
            yield return null;
        }
        if (test >= 0) test = -1;
        else GameState.Instance.PlacePiece((EnemyColor)carried);
        ShowPiece(false);
        for (int i = 0; i < 8; i++) Spark(socket, Quaternion.Euler(0f, 0f, 20f + i * 45f) * Vector2.right * 1.6f);
        Sfx.Play(Sfx.Lib?.piecePlace);
    }

    public void PlaceDone()
    {
        Busy = false;
        NextPiece((Vector2)child.transform.position + Vector2.up);
    }

    private void Spark(Vector2 at, Vector2 speed) => HomePuff.Spawn(transform, sparks, piece.sharedMaterial, at, speed);

    // Yer piksele oturur: çizim ızgarası kaymasın
    private static void SetAt(Transform t, Vector2 at) => t.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);

    private void LateUpdate()
    {
#if UNITY_EDITOR
        // Yalnız denemede: J sahneyi sıradaki renkle baştan oynatır, kayda dokunmaz
        var k = UnityEngine.InputSystem.Keyboard.current;
        if (k != null && k.jKey.wasPressedThisFrame && !Busy && !HomeSeat.IsSeated && Mathf.Abs(child.transform.position.x) < 20f)
        {
            test = lastTest;
            lastTest = (lastTest + 1) % 4;
            ShowPiece(false);
            StartCoroutine(Return(test));
        }
#endif
        if (!following) return;
        Vector2 feet = child.transform.position;
        Vector2 goal = feet + new Vector2(1.05f, 1.15f + Mathf.Sin(Time.time * 3f) * 0.12f);
        if ((goal - position).sqrMagnitude > 200f) { position = goal; velocity = Vector2.zero; } // başka odaya geçildi
        position = Vector2.SmoothDamp(position, goal, ref velocity, 0.16f);
        SetAt(piece.transform, position);
        int order = HomeRoom.Order(feet.y) + 1;
        piece.sortingOrder = order;
        pieceHalo.sortingOrder = order - 1;
    }
}
