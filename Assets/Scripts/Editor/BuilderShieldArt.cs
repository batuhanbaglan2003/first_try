using UnityEngine;

// 0.67 kalkan çizimleri (E paketi): Kalkanlı'nın kalkanı, Renk Kalkancısı alanı, düşman kalkan baloncuğu.
// ArenaFx'e yazılır; ArenaFx oyunda Enemy'nin ortak alanlarına verir. Dosya yoksa alanlar boş kalır, eski çizim kullanılır.
public static partial class PrototypeBuilder
{
    static void BindShieldArt(ArenaFx fx)
    {
        SetSprites(fx, "shielderIdle", TagFrames("ShielderShield", "Body", 16f, "idle"));
        SetSprites(fx, "shielderHit", TagFrames("ShielderShield", "Body", 16f, "hit"));
        SetSprites(fx, "shielderBreak", TagFrames("ShielderShield", "Body", 16f, "break"));
        SetSprites(fx, "wardenAura", TagFrames("ColorWardenAura", "Body", 16f, "spin"));
        SetSprites(fx, "bubbleIdle", TagFrames("EnemyShieldBubble", "Body", 16f, "idle"));
        SetSprites(fx, "bubblePop", TagFrames("EnemyShieldBubble", "Body", 16f, "pop"));
    }
}
