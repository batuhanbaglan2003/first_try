using UnityEngine;

// Atılanın ek değerleri (GDD 8).
[CreateAssetMenu(menuName = "Dört Tüp/Atılan", fileName = "NewDasher")]
public class DasherData : EnemyData
{
    public float approachDistance = 7f; // bu kadar yaklaşınca atılmaya hazırlanır
    public float waitTime = 0.8f;       // atılmadan sonra
    public float warnTime = 0.5f;       // titreyerek ve yön çizgisiyle uyarı
    public float dashTime = 0.4f;
    public float dashSpeed = 20f;
    public float shakeSpeed = 6f;       // uyarıdaki titreme şiddeti
}
