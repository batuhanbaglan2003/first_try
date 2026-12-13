using UnityEngine;

// Atılanın ek değerleri (GDD 8).
[CreateAssetMenu(menuName = "Dört Tüp/Atılan", fileName = "NewDasher")]
public class DasherData : EnemyData
{
    public float waitTime = 1.5f;
    public float warnTime = 0.5f;  // titreyerek uyarı
    public float dashTime = 0.3f;
    public float dashSpeed = 14f;
    public float shakeSpeed = 6f;  // uyarıdaki titreme şiddeti
}
