using UnityEngine;

// Patlayanın ek değerleri (GDD 8).
[CreateAssetMenu(menuName = "Dört Tüp/Patlayan", fileName = "NewExploder")]
public class ExploderData : EnemyData
{
    public float triggerDistance = 1.5f; // oyuncuya bu kadar yaklaşınca durur
    public float fuseTime = 0.6f;        // şişip yanıp sönme süresi (uyarı)
    public float radius = 2f;
    public int playerDamage = 1;
    [Tooltip("Patlamanın diğer düşmanlara verdiği hasar")]
    public float enemyDamage = 20f;
    public float swellScale = 1.5f;      // fitil sonunda ne kadar büyür
}
