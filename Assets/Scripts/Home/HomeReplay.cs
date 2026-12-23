using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

// Bitmiş kaset (GDD 12.0): TV ekranında kanal gibi üç oyun: boss, dalgalar, arcade.
// Sağa sola geçince ekran kısaca karıncalanır, Esc kasetlere döner.
public class HomeReplay : MonoBehaviour
{
    [SerializeField] private SpriteRenderer back, actor, title, dot, snow;
    [SerializeField] private Sprite[] rooms, plain;     // EnemyColor sırasıyla: boss'un odası, düz zemin
    [SerializeField] private Sprite[] bosses, squads;   // her renkten iki kare
    [SerializeField] private Sprite[] machine;
    [SerializeField] private Sprite[] titles;           // üç Türkçe, üç İngilizce
    [SerializeField] private Sprite[] dots, snows;

    private const int Count = 3;
    private const float FrameTime = 0.45f, SnowTime = 0.16f;

    private int color, channel;
    private float snowTimer;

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
                    Chosen = channel;
                    yield break;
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
        dot.sprite = dots[channel];
        Animate();
    }

    private void Update()
    {
        snowTimer -= Time.deltaTime;
        Animate();
    }

    private void Animate()
    {
        int f = (int)(Time.time / FrameTime) % 2;
        actor.sprite = channel == 0 ? bosses[color * 2 + f] : channel == 1 ? squads[color * 2 + f] : machine[f];
        snow.enabled = snowTimer > 0f;
        if (!snow.enabled) return;
        int s = (int)(Time.time * 30f);
        snow.sprite = snows[s % 2];
        snow.flipX = (s / 2) % 2 == 0;
        snow.flipY = (s / 4) % 2 == 0;
    }
}
