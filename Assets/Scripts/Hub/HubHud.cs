using TMPro;
using UnityEngine;

// Odanın yazıları (GDD 13): köşede toplam XP, turdan dönünce ortada "+X XP".
public class HubHud : MonoBehaviour
{
    private TextMeshProUGUI xpText;
    private TextMeshProUGUI gainText;
    private TextMeshProUGUI noteText;
    private float gainTimer;
    private int shownXp = -1;

    private void Awake()
    {
        var root = (RectTransform)transform;
        xpText = Ui.Text(Ui.Rect(root, "Xp", new Vector2(0, 1), new Vector2(10, -8), new Vector2(160, 18)),
            "", 13, TMPro.TextAlignmentOptions.Left);
        xpText.fontStyle = FontStyles.Bold;
        gainText = Ui.Text(Ui.Rect(root, "Gain", new Vector2(0.5f, 0.5f), new Vector2(0, -40), new Vector2(200, 24)),
            "", 18, TMPro.TextAlignmentOptions.Center);
        gainText.fontStyle = FontStyles.Bold;
        noteText = Ui.Text(Ui.Rect(root, "Note", new Vector2(0.5f, 0.5f), new Vector2(0, -60), new Vector2(260, 18)),
            "", 12, TMPro.TextAlignmentOptions.Center);
    }

    // Tur özeti çağırır (RunSummary).
    public void ShowGain(int xp, float duration, string note = "")
    {
        gainText.text = "+" + xp + " XP";
        noteText.text = note;
        gainTimer = duration;
    }

    private void Update()
    {
        bool hidden = WeaponTreeUI.IsOpen; // ağaç ekranı kendi XP'sini gösterir
        xpText.enabled = !hidden;

        int xp = GameState.Instance.Xp;
        if (xp != shownXp)
        {
            shownXp = xp;
            xpText.text = "XP: " + xp;
        }

        if (gainTimer > 0f)
        {
            gainTimer -= Time.deltaTime;
            Color c = gainText.color;
            c.a = Mathf.Clamp01(gainTimer); // son saniyede söner
            gainText.color = c;
            Color n = noteText.color;
            n.a = c.a;
            noteText.color = n;
        }
        gainText.enabled = gainTimer > 0f && !hidden;
        noteText.enabled = gainText.enabled;
    }
}
