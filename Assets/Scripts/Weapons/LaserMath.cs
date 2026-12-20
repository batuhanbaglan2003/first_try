using UnityEngine;

// Lazer dengesi (GDD 6.3, 0.41): sınırlı menzil, ilk 3 düşmandan sonra hasar düşer,
// basılı tuttukça ısınır. Saf hesap: WeaponController ve görüntü buradan okur.
public static class LaserMath
{
    public const float Range = 13f;          // 0.68: 9 → 13, Lazer menzil artışı (O2)
    public const int FullHits = 4;           // 0.68: 3 → 4, tam hasar alan ilk düşman sayısı (O2)
    public const float FalloffFactor = 0.5f; // sonrakilerin aldığı oran
    public const float WarmupTime = 0.5f;    // tam ısınma süresi (sn)
    public const float ColdDamage = 0.4f;    // soğukken hasar oranı
    public const float ReleaseGrace = 0.2f;  // bırakınca ısının korunduğu süre (sn)

    // Işının değdiği hitIndex. düşmanın (0'dan, yakından uzağa) aldığı hasar oranı
    public static float HitFactor(int hitIndex) => hitIndex < FullHits ? 1f : FalloffFactor;

    public static float Warmup01(float heldTime) => Mathf.Clamp01(heldTime / WarmupTime);

    public static float WarmupDamage(float heldTime) => Mathf.Lerp(ColdDamage, 1f, Warmup01(heldTime));
}
