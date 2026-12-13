using UnityEngine;

// Nişancının ek değerleri (GDD 8).
[CreateAssetMenu(menuName = "Dört Tüp/Nişancı", fileName = "NewShooter")]
public class ShooterData : EnemyData
{
    public float keepDistance = 6f;  // oyuncuyla korunan mesafe
    public float fireInterval = 2f;
    public float bulletSpeed = 6f;
    public int bulletDamage = 1;
}
