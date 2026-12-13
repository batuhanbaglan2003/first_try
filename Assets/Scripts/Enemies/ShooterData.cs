using UnityEngine;

// Nişancının ek değerleri (GDD 8).
[CreateAssetMenu(menuName = "Dört Tüp/Nişancı", fileName = "NewShooter")]
public class ShooterData : EnemyData
{
    public float keepDistance = 7f;  // oyuncuyla korunan mesafe
    public float fireInterval = 2.2f; // iki seri arası
    public int burstCount = 3;        // bir seride kaç mermi
    public float burstGap = 0.15f;
    public float warnTime = 0.3f;     // seriden önce beyaz yanıp söner
    public float bulletSpeed = 8f;
    public int bulletDamage = 1;
    [Tooltip("Oyuncunun gideceği yere nişan alma (0: tam üstüne)")]
    public float leadTime = 0.35f;
}
