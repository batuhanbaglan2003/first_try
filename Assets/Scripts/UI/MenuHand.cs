using UnityEngine;
using UnityEngine.UI;

// Ana menüde kaseti konsola takan çocuğun eli. Çizim: Resources/MenuHand.png (el_cizim.py), 4 hücre:
// kapalı el ve kol, kapalı başparmak, açık el ve kol, açık başparmak. Yer: kasetin sağ kenarında başparmağın hizası.
[RequireComponent(typeof(CanvasRenderer))]
public class MenuHand : MaskableGraphic
{
    const int CellW = 150, CellH = 235, OriginX = 27, OriginY = 31, Wrist = 34;
    const int TapeEdge = 101; // kasetin sağ kenarı: elin bunun solunda kalan yeri kasetin arkasındadır

    private Texture2D art;
    private int cell;
    private bool onTape; // başparmağın kasete düşen gölgesi: yalnız kasetin üstünde görünür
    private Vector2Int at, offset, tape;
    private float sway;
    private bool behind;

    public override Texture mainTexture => art != null ? art : s_WhiteTexture;

    private static MenuHand Layer(RectTransform root, string name, Color color, Vector2Int offset)
    {
        var rt = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>();
        rt.SetParent(root, false);
        rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0f, 1f);
        rt.anchoredPosition = Vector2.zero;
        rt.sizeDelta = new Vector2(480f, 270f);
        var g = rt.gameObject.AddComponent<MenuHand>();
        g.art = Resources.Load<Texture2D>("MenuHand");
        g.color = color;
        g.offset = offset;
        g.raycastTarget = false;
        return g;
    }

    // Dört katman birlikte: kolun gölgesi, kol, başparmağın gölgesi, başparmak
    public sealed class Set
    {
        private readonly MenuHand shadow, arm, thumbShadow, thumb;

        public Set(RectTransform root)
        {
            shadow = Layer(root, "HandShadow", new Color(0f, 0f, 0f, 0.28f), new Vector2Int(8, 11));
            arm = Layer(root, "Hand", Color.white, Vector2Int.zero);
            thumbShadow = Layer(root, "ThumbShadow", new Color(0f, 0f, 0f, 0.3f), new Vector2Int(2, 4));
            thumbShadow.onTape = true;
            thumb = Layer(root, "Thumb", Color.white, Vector2Int.zero);
        }

        // hand: elin yeri, tape: kasetin sol üstü, sway: dirseğin geride kalışı, over: el kasetin önünden geçer (bırakırken)
        public void Pose(Vector2 hand, Vector2 tape, float sway, bool open, bool over = false)
        {
            foreach (var g in new[] { shadow, arm, thumbShadow, thumb })
            {
                g.at = Vector2Int.RoundToInt(hand);
                g.tape = Vector2Int.RoundToInt(tape);
                g.sway = g == shadow || g == arm ? sway : 0f;
                g.cell = (open ? 2 : 0) + (g == shadow || g == arm ? 0 : 1);
                g.behind = !over && (g == shadow || g == arm);
                g.SetVerticesDirty();
            }
            thumbShadow.enabled = !open;
        }

        public void Destroy()
        {
            foreach (var g in new[] { shadow, arm, thumbShadow, thumb }) Object.Destroy(g.gameObject);
        }
    }

    // Satır satır çizilir: kol dirsekten tam piksellerle kayar, kasetin arkasında kalan yer atlanır
    protected override void OnPopulateMesh(VertexHelper vh)
    {
        vh.Clear();
        if (art == null) return;
        for (int row = 0; row < CellH; row++)
        {
            int y = at.y + offset.y + row - OriginY;
            if (y >= 270) break;
            int shift = Mathf.RoundToInt(sway * Mathf.Max(0, row - OriginY - Wrist) / 100f);
            int x0 = at.x + offset.x - OriginX + shift, x1 = x0 + CellW, u0 = cell * CellW;
            int left = x0, right = x1;
            bool tapeRow = y >= tape.y + 1;
            if (behind && tapeRow) left = Mathf.Max(left, tape.x + TapeEdge);
            if (onTape) { if (!tapeRow) continue; right = Mathf.Min(right, tape.x + TapeEdge); }
            if (left >= right) continue;
            float ua = (u0 + left - x0) / (float)(CellW * 4), ub = (u0 + right - x0) / (float)(CellW * 4);
            float va = 1f - row / (float)CellH, vb = 1f - (row + 1) / (float)CellH;
            int i = vh.currentVertCount;
            vh.AddVert(new Vector3(left, -y), color, new Vector2(ua, va));
            vh.AddVert(new Vector3(right, -y), color, new Vector2(ub, va));
            vh.AddVert(new Vector3(right, -y - 1), color, new Vector2(ub, vb));
            vh.AddVert(new Vector3(left, -y - 1), color, new Vector2(ua, vb));
            vh.AddTriangle(i, i + 1, i + 2);
            vh.AddTriangle(i, i + 2, i + 3);
        }
    }
}
