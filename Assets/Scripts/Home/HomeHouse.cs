using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Öbür boyutun evi (5d): bütün odalar aynı sahnede, birbirinden uzakta durur. Çocuk bir kapıya doğru
// yürüyünce ekran kısaca kararır ve öbür odada açılır. Renkli kapılar, yanındaki tüp dolunca açılır.
public class HomeHouse : MonoBehaviour
{
    [Serializable]
    public class Room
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
    [SerializeField] private Room[] rooms;
    [SerializeField] private Door[] doors;
    [SerializeField] private GameObject[] leaves = new GameObject[4]; // kapalı kapılar, EnemyColor sırasıyla

    private const float FadeOut = 0.12f, FadeIn = 0.18f;

    private int current;
    private bool passing, allOpen;

    private void Start()
    {
        fade.gameObject.SetActive(false);
        RefreshLeaves();
    }

    private bool IsOpen(int color) => color < 0 || allOpen || GameState.Instance.IsTubeFull((EnemyColor)color);

    // Tüpe yükleme sürerken kapı hemen açılsın diye her karede bakılır (ucuz)
    private void RefreshLeaves()
    {
        for (int i = 0; i < leaves.Length; i++)
        {
            bool closed = !IsOpen(i);
            if (leaves[i].activeSelf != closed) leaves[i].SetActive(closed);
        }
    }

    private void Update()
    {
#if UNITY_EDITOR
        // Sadece denemede: K renkli kapıları açar ve kapatır, kayda dokunmaz
        if (Keyboard.current != null && Keyboard.current.kKey.wasPressedThisFrame) allOpen = !allOpen;
#endif
        RefreshLeaves();
        if (passing) return;
        foreach (var door in doors)
        {
            if (door.from != current || !IsOpen(door.color)) continue;
            if (!door.area.Contains((Vector2)child.transform.position) || Vector2.Dot(child.MoveInput, door.dir) < 0.5f) continue;
            StartCoroutine(Pass(door));
            return;
        }
    }

    private IEnumerator Pass(Door door)
    {
        passing = true;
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
