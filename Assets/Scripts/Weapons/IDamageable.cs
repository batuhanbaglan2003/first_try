using UnityEngine;

// Hasar alabilen her şey (düşmanlar, ileride oyuncu).
public interface IDamageable
{
    // hitDirection: vuruşun geldiği yön, geri itme için kullanılır.
    void TakeDamage(float amount, Vector2 hitDirection);
}
