using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;

// Fare imleci (GDD 13): savaşta eldeki silahın renginde artı, menülerde ok, tıklanabilir bir şeyin üstünde el.
// İşletim sisteminin imlecidir, gecikmez. Çizim Resources/Cursors.png (ikon_oyun.py).
public class GameCursor : MonoBehaviour
{
    const int Arrow = 0, Hand = 1, Cross = 2, Size = 32;

    private readonly Texture2D[] shapes = new Texture2D[7];
    private readonly List<RaycastResult> hits = new List<RaycastResult>();
    private int shown = -1;
    private WeaponController weapons;
    private float nextLook;
    private bool overButton;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        var go = new GameObject("GameCursor");
        DontDestroyOnLoad(go);
        go.AddComponent<GameCursor>();
    }

    private void Awake()
    {
        var sheet = Resources.Load<Texture2D>("Cursors");
        for (int i = 0; i < shapes.Length; i++)
        {
            shapes[i] = new Texture2D(Size, Size, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, name = "Cursor" + i };
            shapes[i].SetPixels(sheet.GetPixels(i * Size, 0, Size, Size));
            shapes[i].Apply();
        }
    }

    private void OnDestroy() => Cursor.SetCursor(null, Vector2.zero, CursorMode.Auto);

    private void Update()
    {
        if (Time.unscaledTime >= nextLook) // her karede aramaya gerek yok
        {
            nextLook = Time.unscaledTime + 0.06f;
            overButton = OverButton();
            if (weapons == null) weapons = FindAnyObjectByType<WeaponController>();
        }
        int want = overButton ? Hand : Arrow;
        if (weapons != null && !GamePause.IsPaused && !ExitScreen.IsOpen && !overButton)
        {
            var w = weapons.Weapon;
            want = Cross + (w != null && w.colored ? 1 + (int)w.color : 0);
        }
        if (want == shown) return;
        shown = want;
        Cursor.SetCursor(shapes[want], want switch { Arrow => Vector2.zero, Hand => new Vector2(7f, 1f), _ => new Vector2(15f, 15f) }, CursorMode.Auto);
    }

    private bool OverButton()
    {
        if (EventSystem.current == null || Mouse.current == null) return false;
        var data = new PointerEventData(EventSystem.current) { position = Mouse.current.position.ReadValue() };
        hits.Clear();
        EventSystem.current.RaycastAll(data, hits);
        return hits.Count > 0 && ExecuteEvents.GetEventHandler<IPointerClickHandler>(hits[0].gameObject) != null;
    }
}
