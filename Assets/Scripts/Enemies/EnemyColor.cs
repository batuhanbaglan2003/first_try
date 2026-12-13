using UnityEngine;

// Düşmanın rengi. Davranışı değiştirmez, sadece orb'un hangi tüpe gideceğini belirler (GDD 8).
public enum EnemyColor { Red, Blue, Yellow, Green }

public static class EnemyColorExtensions
{
    // GDD 14.2 paleti
    static readonly Color Red = new Color32(0xE4, 0x3B, 0x44, 0xFF);
    static readonly Color Blue = new Color32(0x3B, 0x7D, 0xDD, 0xFF);
    static readonly Color Yellow = new Color32(0xF4, 0xC4, 0x30, 0xFF);
    static readonly Color Green = new Color32(0x3F, 0xBF, 0x5F, 0xFF);

    public static Color ToColor(this EnemyColor c) => c switch
    {
        EnemyColor.Red => Red,
        EnemyColor.Blue => Blue,
        EnemyColor.Yellow => Yellow,
        _ => Green,
    };

    public static EnemyColor Random() => (EnemyColor)UnityEngine.Random.Range(0, 4);
}
