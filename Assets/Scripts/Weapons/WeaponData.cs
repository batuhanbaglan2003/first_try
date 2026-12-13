using UnityEngine;

// Bir silahın değerleri (GDD 6). Denge ayarı kodu değiştirmeden bu varlıktan yapılır.
[CreateAssetMenu(menuName = "Dört Tüp/Silah", fileName = "NewWeapon")]
public class WeaponData : ScriptableObject
{
    public string displayName = "Tek Atış";
    public float damage = 10f;
    [Tooltip("İki atış arası süre (sn)")]
    public float fireInterval = 0.35f;
    public float bulletSpeed = 14f;
}
