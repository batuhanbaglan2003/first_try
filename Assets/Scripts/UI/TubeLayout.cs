using System.Collections.Generic;
using UnityEngine;

// 0.70 (Görev Q, taslak docs/mockups/Q/ust.png seçenek B): üst arayüzün moda göre yerleşimi.
// TV'li modda üst şerit aynen durur. TV'siz modda (tüp) şerit yok: parçalar bombenin kavisi içine iner,
// her birinin arkasında küçük koyu bir kutu olur. Parçalar TV'li moddaki yerleriyle kurulur, buraya yalnızca fark yazılır.
public class TubeLayout : MonoBehaviour
{
    private readonly List<(RectTransform rt, Vector2 home, Vector2 shift)> moved = new();
    private readonly List<(GameObject go, bool tube)> shown = new();
    private int applied = -1;

    static bool Tube => CrtEffect.Style == 0;

    public static TubeLayout On(GameObject go) => go.TryGetComponent(out TubeLayout t) ? t : go.AddComponent<TubeLayout>();

    // TV'siz modda parçayı bu kadar kaydırır. Yerini her karede kendi değiştiren parçalara verilmez.
    public void Move(RectTransform rt, Vector2 shift)
    {
        moved.Add((rt, rt.anchoredPosition, shift));
        applied = -1;
    }

    // Yalnızca bir modda görünen parça (tube: TV'siz)
    public void ShowOnly(GameObject go, bool tube)
    {
        shown.Add((go, tube));
        go.SetActive(tube == Tube);
    }

    // Koyu küçük kutu, ince kenar. Yalnızca TV'siz modda görünür, kardeşlerinin arkasında durur.
    public RectTransform Plate(Transform parent, Vector2 anchor, Vector2 pos, Vector2 size)
    {
        var rt = Ui.Rect(parent, "Plate", anchor, pos, size);
        Ui.Image(rt, null, new Color(0.03f, 0.035f, 0.06f, 0.88f));
        Ui.Image(Ui.Rect(rt, "T", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(size.x, 1)), null, Ui.Mid);
        Ui.Image(Ui.Rect(rt, "B", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(size.x, 1)), null, Ui.Mid);
        Ui.Image(Ui.Rect(rt, "L", new Vector2(0f, 0.5f), Vector2.zero, new Vector2(1, size.y)), null, Ui.Mid);
        Ui.Image(Ui.Rect(rt, "R", new Vector2(1f, 0.5f), Vector2.zero, new Vector2(1, size.y)), null, Ui.Mid);
        rt.SetAsFirstSibling();
        ShowOnly(rt.gameObject, true);
        return rt;
    }

    private void LateUpdate()
    {
        if (applied == CrtEffect.Style) return;
        applied = CrtEffect.Style;
        moved.RemoveAll(m => m.rt == null);
        shown.RemoveAll(s => s.go == null);
        foreach (var (rt, home, shift) in moved) rt.anchoredPosition = Tube ? home + shift : home;
        foreach (var (go, tube) in shown) go.SetActive(tube == Tube);
    }
}
