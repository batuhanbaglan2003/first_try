using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Öbür boyutun evi (5d): bütün odalar aynı sahnede, birbirinden uzakta durur. Çocuk bir kapıya doğru
// yürüyünce ekran kısaca kararır ve öbür odada açılır. Renkli kapılar orb'la dolunca itilerek açılır.
public class HomeHouse : MonoBehaviour
{
    [Serializable]
    public class RoomInfo
    {
        public Vector2 center, halfSize;
        public Color ambient;
    }

    [Serializable]
    public class Door
    {
        public int from, to;
        public Rect area;       // kapının önü (dünya)
        public Vector2 dir;     // kapıya doğru yürüme yönü
        public Vector2 spawn;   // öbür odada çıkılan yer
        public int color = -1;  // renkli kapıysa EnemyColor
    }

    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private Light2D globalLight;
    [SerializeField] private SpriteRenderer fade;
    [SerializeField] private RoomInfo[] rooms;
    [SerializeField] private Door[] doors;
    [SerializeField] private HomeDoor[] leaves = new HomeDoor[4]; // renkli kapılar, EnemyColor sırasıyla

    private const float FadeOut = 0.12f, FadeIn = 0.18f, PushTime = 0.09f, CloseDelay = 0.3f;

    private int current, entered = -1; // entered: içine girilen renk odası
    private bool passing, allOpen;
    private Door last; // tuş bırakılmadan aynı yönde geri dönülmez (dış kapının iki yüzü de yukarıda)

    public static HomeHouse Current { get; private set; }
    public int Room => current;
    public bool Passing => passing;
    public Vector2 Center(int room) => rooms[room].center;
    public Vector2 HalfSize(int room) => rooms[room].halfSize;

    private void Awake() => Current = this;

    // Kapının önünde durulacak yer (rehber pilot için)
    private const float FrontGap = 1.4f;
    private static Vector2 Front(Door d) => d.area.center - d.dir * FrontGap;
    public Vector2 DoorFront(int from, int to) => Front(Array.Find(doors, d => d.from == from && d.to == to) ?? Array.Find(doors, d => d.from == from));
    public Vector2 ColorDoorFront(int color) => Front(Array.Find(doors, d => d.color == color));

    private void Start()
    {
        fade.gameObject.SetActive(false);
    }

    // Kapıdan geçmeden odaya yerleştirir (açılış)
    public void Enter(int room, Vector2 at)
    {
        current = room;
        globalLight.color = rooms[room].ambient;
        child.Warp(at);
        cam.SetRoom(rooms[room].center, rooms[room].halfSize);
    }

    private bool IsOpen(int color) => color < 0 || allOpen || GameState.Instance.IsTubeFull((EnemyColor)color);

    private void Update()
    {
#if UNITY_EDITOR
        // Sadece denemede: K renkli kapıları açar ve kapatır, kayda dokunmaz
        if (Keyboard.current != null && Keyboard.current.kKey.wasPressedThisFrame) allOpen = !allOpen;
#endif
        if (passing || HomeEnding.Playing) return;
        if (last != null && Vector2.Dot(child.MoveInput, last.dir) < 0.5f) last = null;
        foreach (var door in doors)
        {
            if (door.from != current || !IsOpen(door.color)) continue;
            if (last != null && door.to == last.from) continue;
            if (!door.area.Contains((Vector2)child.transform.position) || Vector2.Dot(child.MoveInput, door.dir) < 0.5f) continue;
            StartCoroutine(Pass(door));
            return;
        }
    }

    private IEnumerator Pass(Door door)
    {
        passing = true;
        last = door;
        if (door.color >= 0) // kapı itilir
        {
            entered = door.color;
            Sfx.Play(Sfx.Lib?.doorOpen);
            leaves[entered].SetOpen(HomeDoor.Ajar);
            yield return new WaitForSeconds(PushTime);
            leaves[entered].SetOpen(HomeDoor.Open);
            yield return new WaitForSeconds(PushTime);
        }
        fade.gameObject.SetActive(true);
        yield return Fade(0f, 1f, FadeOut);
        current = door.to;
        var room = rooms[current];
        globalLight.color = room.ambient;
        child.Warp(door.spawn);
        cam.SetRoom(room.center, room.halfSize);
        yield return null;
        yield return Fade(1f, 0f, FadeIn);
        fade.gameObject.SetActive(false);
        passing = false;
        if (door.color >= 0 || entered < 0) yield break;
        var leaf = leaves[entered]; // odadan çıkınca arkasından kapanır
        entered = -1;
        yield return new WaitForSeconds(CloseDelay);
        leaf.SetOpen(HomeDoor.Ajar);
        yield return new WaitForSeconds(PushTime);
        leaf.SetOpen(HomeDoor.Closed);
        Sfx.Play(Sfx.Lib?.doorClose, 0.7f);
    }

    private IEnumerator Fade(float from, float to, float time)
    {
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            SetFade(Mathf.Lerp(from, to, t / time));
            yield return null;
        }
        SetFade(to);
    }

    private void SetFade(float a)
    {
        var c = fade.color;
        c.a = a;
        fade.color = c;
    }
}
