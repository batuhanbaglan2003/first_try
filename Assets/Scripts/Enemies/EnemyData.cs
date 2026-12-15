using UnityEngine;

// Bir düşman tipinin değerleri (GDD 8).
[CreateAssetMenu(menuName = "Dört Tüp/Düşman", fileName = "NewEnemy")]
public class EnemyData : ScriptableObject
{
    public float maxHealth = 20f;
    public float moveSpeed = 2.5f;
    public int contactDamage = 1;
    public int orbCount = 1;
    [Tooltip("Orb düşürme olasılığı (Sürü: 3 tanede 1)")]
    [Range(0f, 1f)] public float orbChance = 1f;

    [Header("Güçlü tür (GDD 0.44)")]
    [Tooltip("Güçlü türün can çarpanı")]
    public float eliteHealth = 1.6f;
    [Tooltip("Güçlü türün orb çarpanı")]
    public float eliteOrbs = 2f;
}
