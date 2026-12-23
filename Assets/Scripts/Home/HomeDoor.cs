using UnityEngine;

// Renkli kapının görünüşü (5d): orb verildikçe alttan yukarı kendi rengiyle dolar, dolunca itilip açılır.
// Kareler EvKapi.aseprite: 0-52 doluluk, 53 aralık, 54 açık.
public class HomeDoor : MonoBehaviour
{
    public const int Closed = 0, Ajar = 1, Open = 2;
    private const int Levels = 52;

    [SerializeField] private SpriteRenderer body, glow; // glow: ışıktan etkilenmeyen parça
    [SerializeField] private Sprite[] bodyFrames, glowFrames;

    private int level, state;

    public void SetLevel(float ratio)
    {
        level = Mathf.FloorToInt(Mathf.Clamp01(ratio) * Levels);
        Show();
    }

    public void SetOpen(int value)
    {
        state = value;
        Show();
    }

    private void Show()
    {
        int frame = state == Closed ? level : Levels + state;
        body.sprite = bodyFrames[frame];
        glow.sprite = glowFrames[frame];
    }
}
