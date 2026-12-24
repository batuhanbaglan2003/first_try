using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

// Bitmiş kaset (GDD 12.0): TV ekranında kanal gibi üç oyun: boss, dalgalar, arcade.
// Sağa sola geçince ekran kısaca karıncalanır, Esc kasetlere döner.
public class HomeReplay : MonoBehaviour
{
    [SerializeField] private SpriteRenderer back, actor, title, dot, snow, chain;
    [SerializeField] private Sprite[] rooms, plain;     // EnemyColor sırasıyla: boss'un odası, düz zemin
    [SerializeField] private Sprite[] bosses, squads;   // her renkten iki kare
    [SerializeField] private Sprite[] machine;
    [SerializeField] private Sprite lockedMachine;      // arcade final boss'a kadar zincirli (GDD 11.3)
    [SerializeField] private Sprite[] titles;           // üç Türkçe, üç İngilizce
    [SerializeField] private Sprite[] dots, snows;

    private const int Count = 3;
    private const float FrameTime = 0.45f, SnowTime = 0.16f;

    private int color, channel;
    private float snowTimer, shake;
    private bool Locked => channel == 2 && !GameState.Instance.Data.bossDefeated;

    // Seçilen oyun (GameState.Replay); vazgeçildiyse -1
    public int Chosen { get; private set; }

    public IEnumerator Choose(EnemyColor c)
    {
        color = (int)c;
        channel = 0;
        Chosen = -1;
        gameObject.SetActive(true);
        Tune();
        yield return null; // kaseti seçen tuş burada da sayılmasın
        while (true)
        {
            var k = Keyboard.current;
            if (k != null)
            {
                int move = (k.dKey.wasPressedThisFrame || k.rightArrowKey.wasPressedThisFrame ? 1 : 0)
                         - (k.aKey.wasPressedThisFrame || k.leftArrowKey.wasPressedThisFrame ? 1 : 0);
                if (move != 0)
                {
                    channel = (channel + move + Count) % Count;
                    Tune();
                }
                if (k.escapeKey.wasPressedThisFrame) break;
                if (k.eKey.wasPressedThisFrame || k.enterKey.wasPressedThisFrame || k.spaceKey.wasPressedThisFrame)
                {
                    if (!Locked)
                    {
                        Chosen = channel;
                        yield break;
                    }
                    shake = 0.25f; // kilitli: zincir titrer
                    Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
                }
            }
            yield return null;
        }
        gameObject.SetActive(false);
        yield return null; // Esc kasetlerden de çıkarmasın
    }

    private void Tune()
    {
        snowTimer = SnowTime;
        Sfx.Play(Sfx.Lib?.uiClick);
        back.sprite = (channel == 2 ? plain : rooms)[color];
        title.sprite = titles[channel + (Loc.En ? Count : 0)];
        title.color = Locked ? new Color(0.6f, 0.63f, 0.75f) : Color.white;
        dot.sprite = dots[channel];
        shake = 0f;
        Animate();
    }

    private void Update()
    {
        snowTimer -= Time.deltaTime;
        shake = Mathf.Max(0f, shake - Time.deltaTime);
        Animate();
    }

    private void Animate()
    {
        int f = (int)(Time.time / FrameTime) % 2;
        actor.sprite = channel == 0 ? bosses[color * 2 + f] : channel == 1 ? squads[color * 2 + f] : Locked ? lockedMachine : machine[f];
        chain.enabled = Locked;
        chain.transform.localPosition = new Vector3(shake > 0f ? Mathf.Sin(shake * 70f) * 0.02f : 0f, 0f, 0f);
        snow.enabled = snowTimer > 0f;
        if (!snow.enabled) return;
        int s = (int)(Time.time * 30f);
        snow.sprite = snows[s % 2];
        snow.flipX = (s / 2) % 2 == 0;
        snow.flipY = (s / 4) % 2 == 0;
    }
}
