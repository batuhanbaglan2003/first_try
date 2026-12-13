using UnityEngine;

// Tüpün altındaki boss kapısı (GDD 11, 12). Tüp dolunca parlak, değilse sönük.
// Boss'lar henüz yok, kapı sadece durumunu gösterir.
public class BossDoor : MonoBehaviour
{
    [SerializeField] private EnemyColor color;
    [SerializeField] private float closedBrightness = 0.25f;

    private void Start()
    {
        Color c = color.ToColor();
        if (!GameState.Instance.IsTubeFull(color))
            c = Color.Lerp(Color.black, c, closedBrightness);
        GetComponent<SpriteRenderer>().color = c;
    }
}
