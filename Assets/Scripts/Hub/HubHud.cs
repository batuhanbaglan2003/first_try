using UnityEngine;

// GEÇİCİ: odadaki yazılar. Köşede toplam XP, turdan dönünce kısa bir tur özeti.
// Gerçek arayüz ve tüp dolma animasyonu sonraki aşamalarda.
public class HubHud : MonoBehaviour
{
    [SerializeField] private float summaryTime = 4f;

    private float summaryTimer;

    private void Start()
    {
        if (GameState.Instance.HasRunResult) summaryTimer = summaryTime;
    }

    private void Update()
    {
        if (summaryTimer > 0f) summaryTimer -= Time.deltaTime;
    }

    private void OnGUI()
    {
        if (WeaponTreeUI.IsOpen) return; // ağaç ekranı kendi XP'sini gösterir
        var state = GameState.Instance;
        var style = new GUIStyle(GUI.skin.label) { fontSize = 28 };
        style.normal.textColor = Color.white;
        GUI.Label(new Rect(20, 12, 300, 40), "XP: " + state.Xp, style);

        if (summaryTimer > 0f)
        {
            style.alignment = TextAnchor.MiddleCenter;
            GUI.Label(new Rect(0, Screen.height * 0.62f, Screen.width, 40), "+" + state.LastRunXp + " XP", style);
        }
    }
}
