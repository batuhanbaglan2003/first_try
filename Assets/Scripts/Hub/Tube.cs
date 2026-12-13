using UnityEngine;

// Odadaki renk tüpü (GDD 10, 12). Doluluğu GameState'ten okur, dolgu şeridini ona göre boyar.
public class Tube : MonoBehaviour
{
    [SerializeField] private EnemyColor color;
    [SerializeField] private SpriteRenderer fill;   // alttan yukarı uzayan dolgu
    [SerializeField] private float innerHeight = 2.6f;

    private Camera cam;

    private void Start()
    {
        cam = Camera.main;
        int amount = GameState.Instance.GetTube(color);
        float ratio = (float)amount / GameState.TubeTarget;

        fill.color = color.ToColor();
        var t = fill.transform;
        t.localScale = new Vector3(t.localScale.x, innerHeight * ratio, 1);
        t.localPosition = new Vector3(0, -innerHeight / 2f + innerHeight * ratio / 2f, 0);
        fill.enabled = amount > 0;
    }

    // GEÇİCİ: tüpün üstünde "doluluk / 150" yazısı (GDD 13).
    private void OnGUI()
    {
        if (WeaponTreeUI.IsOpen) return;
        if (cam == null) return;
        Vector3 top = cam.WorldToScreenPoint(transform.position + Vector3.up * 1.9f);
        var style = new GUIStyle(GUI.skin.label) { fontSize = 20, alignment = TextAnchor.MiddleCenter };
        style.normal.textColor = color.ToColor();
        GUI.Label(new Rect(top.x - 60, Screen.height - top.y - 15, 120, 30),
            GameState.Instance.GetTube(color) + " / " + GameState.TubeTarget, style);
    }
}
