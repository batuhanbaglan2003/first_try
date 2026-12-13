using UnityEngine;
using UnityEngine.Tilemaps;

// Arena düzenleri (GDD 9.1): her tura girişte biri rastgele seçilir, bloklar rastgele aynalanır.
// Engeller duvar tilemap'ine tur başında yazılır. Orta 10 x 8 tile her düzende boştur.
public class ArenaLayout : MonoBehaviour
{
    public enum Kind { OpenField, Pillars, Cover, Corridors, Ring }

    [SerializeField] private Tilemap walls;
    [SerializeField] private TileBase frontTile; // bloğun alt sırası (ön yüz)
    [SerializeField] private TileBase topTile;   // üst sıralar (üst yüz)

    [Header("Test (sadece Editor'de)")]
    [Tooltip("-1: rastgele. 0-4: Açık alan, Sütunlar, Siperler, Koridorlar, Halka")]
    [SerializeField] private int editorLayout = -1;

    public Kind Current { get; private set; }

    public static readonly string[] Names = { "Açık alan", "Sütunlar", "Siperler", "Koridorlar", "Halka" };

    // Tile koordinatları: sol alt köşe + boyut. Arena iç alanı x -32..31, y -20..19.
    static readonly RectInt[] OpenField =
    {
        new RectInt(-26, 12, 2, 2), new RectInt(24, 12, 2, 2), new RectInt(-26, -14, 2, 2), new RectInt(24, -14, 2, 2),
        new RectInt(-1, 15, 2, 2), new RectInt(-1, -17, 2, 2),
    };

    static readonly RectInt[] Pillars =
    {
        new RectInt(-21, 7, 2, 2), new RectInt(-8, 7, 2, 2), new RectInt(6, 7, 2, 2), new RectInt(19, 7, 2, 2),
        new RectInt(-21, -9, 2, 2), new RectInt(-8, -9, 2, 2), new RectInt(6, -9, 2, 2), new RectInt(19, -9, 2, 2),
        new RectInt(-21, -1, 2, 2), new RectInt(19, -1, 2, 2),
        new RectInt(-8, 14, 2, 2), new RectInt(6, -16, 2, 2),
    };

    static readonly RectInt[] Cover =
    {
        new RectInt(-10, 4, 2, 2), new RectInt(8, 4, 2, 2), new RectInt(-10, -6, 2, 2), new RectInt(8, -6, 2, 2),
        new RectInt(-3, 11, 6, 2), new RectInt(-3, -13, 6, 2),
        new RectInt(-23, 9, 4, 2), new RectInt(19, 9, 4, 2), new RectInt(-23, -11, 4, 2), new RectInt(19, -11, 4, 2),
        new RectInt(-28, -1, 2, 3), new RectInt(26, -1, 2, 3),
    };

    // Arenayı üçe bölen iki uzun duvar, her birinde 3 geçit
    static readonly RectInt[] Corridors =
    {
        new RectInt(-32, 7, 12, 2), new RectInt(-16, 7, 12, 2), new RectInt(0, 7, 14, 2), new RectInt(18, 7, 14, 2),
        new RectInt(-32, -9, 14, 2), new RectInt(-14, -9, 14, 2), new RectInt(4, -9, 12, 2), new RectInt(20, -9, 12, 2),
    };

    // Ortayı çevreleyen kırık halka (4 parça) ve dışında birkaç küçük blok
    static readonly RectInt[] Ring =
    {
        new RectInt(-6, 8, 12, 2), new RectInt(-6, -10, 12, 2), new RectInt(-15, -4, 2, 8), new RectInt(13, -4, 2, 8),
        new RectInt(-25, 12, 2, 2), new RectInt(23, 12, 2, 2), new RectInt(-25, -14, 2, 2), new RectInt(23, -14, 2, 2),
    };

    static RectInt[] Blocks(Kind k) => k switch
    {
        Kind.OpenField => OpenField,
        Kind.Pillars => Pillars,
        Kind.Cover => Cover,
        Kind.Corridors => Corridors,
        _ => Ring,
    };

    private void Awake()
    {
        int pick = Random.Range(0, Names.Length);
#if UNITY_EDITOR
        if (editorLayout >= 0 && editorLayout < Names.Length) pick = editorLayout;
#endif
        Build((Kind)pick, Random.value < 0.5f, Random.value < 0.5f);
    }

    public void Build(Kind kind, bool mirrorX, bool mirrorY)
    {
        Current = kind;
        foreach (RectInt r in Blocks(kind))
        {
            RectInt b = r;
            if (mirrorX) b.x = -(r.x + r.width);
            if (mirrorY) b.y = -(r.y + r.height);
            for (int y = b.yMin; y < b.yMax; y++)
                for (int x = b.xMin; x < b.xMax; x++)
                    walls.SetTile(new Vector3Int(x, y, 0), y == b.yMin ? frontTile : topTile);
        }

        // Çarpışma şekli hemen yenilensin: düşman çıkarıcı ve kapı ilk karede duvara bakar
        if (walls.TryGetComponent(out TilemapCollider2D tc)) tc.ProcessTilemapChanges();
        if (walls.TryGetComponent(out CompositeCollider2D cc)) cc.GenerateGeometry();
    }
}
