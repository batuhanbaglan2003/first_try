using TMPro;
using UnityEngine;

// Kombo sayacı (GDD 13): düşmanlar 2 sn'den kısa aralıklarla ölünce artar.
// 3 ve üstünde üst ortada görünür, her ölümde büyüyüp küçülür.
// 2 sn öldürmeyince ya da hasar alınca sıfırlanır. Sadece görsel, ödül vermez.
public class ComboCounter : MonoBehaviour
{
    const float Window = 2f;
    const int ShowFrom = 3;
    const float PopTime = 0.15f;
    const float PopScale = 1.5f;

    private PlayerHealth player;
    private TextMeshProUGUI text;
    private int count;
    private float timer;
    private float pop;

    public void Build(RectTransform parent, PlayerHealth target)
    {
        player = target;
        text = Ui.Text(Ui.Rect(parent, "Combo", new Vector2(0.5f, 1f), new Vector2(0, -62), new Vector2(160, 16)),
            "", 12, TextAlignmentOptions.Center);
        text.fontStyle = FontStyles.Bold;
        text.enabled = false;
        Enemy.Died += OnKill;
        player.Hurt += ResetCombo;
    }

    private void OnDestroy()
    {
        Enemy.Died -= OnKill;
        if (player != null) player.Hurt -= ResetCombo;
    }

    private void OnKill(Enemy enemy)
    {
        count++;
        timer = Window;
        pop = PopTime;
        if (count >= ShowFrom)
        {
            text.text = "x" + count + Loc.T(" KOMBO", " COMBO");
            text.enabled = true;
        }
    }

    private void ResetCombo()
    {
        count = 0;
        timer = 0f;
        if (text != null) text.enabled = false;
    }

    private void Update()
    {
        if (text == null || count == 0) return;

        timer -= Time.deltaTime;
        if (timer <= 0f)
        {
            ResetCombo();
            return;
        }

        pop = Mathf.Max(0f, pop - Time.deltaTime);
        text.rectTransform.localScale = Vector3.one * Mathf.Lerp(1f, PopScale, pop / PopTime);
        Color c = Ui.White;
        c.a = Mathf.Clamp01(timer / 0.5f); // son yarım saniyede söner
        text.color = c;
    }
}
