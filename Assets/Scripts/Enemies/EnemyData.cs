using UnityEngine;

// Bir düşman tipinin değerleri (GDD 8).
[CreateAssetMenu(menuName = "Dört Tüp/Düşman", fileName = "NewEnemy")]
public class EnemyData : ScriptableObject
{
    public float maxHealth = 20f;
    public float moveSpeed = 2.5f;
    public int contactDamage = 1;
    public int orbCount = 1;
}
