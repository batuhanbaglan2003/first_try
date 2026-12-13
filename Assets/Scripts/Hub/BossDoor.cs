using UnityEngine;

// Tüpün altındaki boss kapısı (GDD 11, 12). Tüp dolunca parlak (açık), değilse sönük.
// Boss'lar henüz yok, kapı sadece durumunu gösterir. Durumu Tube ayarlar.
public class BossDoor : MonoBehaviour
{
    [SerializeField] private EnemyColor color;
    [SerializeField] private float closedBrightness = 0.25f;

    public void SetOpen(bool open)
    {
        Color c = color.ToColor();
        if (!open) c = Color.Lerp(Color.black, c, closedBrightness);
        GetComponent<SpriteRenderer>().color = c;
    }
}
