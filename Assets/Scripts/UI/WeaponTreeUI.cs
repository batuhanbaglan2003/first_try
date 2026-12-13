using UnityEngine;
using UnityEngine.InputSystem;

// Silah ağacı ekranı (GDD 7, 13): silah açma, silah seçme, silah geliştirmeleri, can ve hız.
// GEÇİCİ: IMGUI ile çiziliyor. Gerçek arayüz "Arayüz ve cila" aşamasında yapılacak.
public class WeaponTreeUI : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private PlayerController player; // ekran açıkken oyuncu yürümesin

    public static bool IsOpen { get; private set; }

    // Ekran 1280x720 varsayılarak çizilir, gerçek boyuta ölçeklenir.
    const float RefW = 1280f, RefH = 720f;

    // Düğüm durumları (GDD 13): kilitli gri, açılabilir beyaz çerçeve, açık dolu.
    static readonly Color LockedFill = new Color(0.07f, 0.07f, 0.09f);
    static readonly Color AvailableFill = new Color(0.12f, 0.13f, 0.19f);
    static readonly Color OwnedFill = new Color(0.22f, 0.25f, 0.36f);

    private GUIStyle title, label, small, button;
    private Texture2D dim, panel, white;

    public void Open()
    {
        IsOpen = true;
        if (player != null) player.enabled = false;
    }

    public void Close()
    {
        IsOpen = false;
        if (player != null) player.enabled = true;
    }

    private void OnDestroy() => IsOpen = false;

    private void Update()
    {
        if (IsOpen && Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
            Close();
    }

    private void OnGUI()
    {
        if (!IsOpen) return;
        EnsureStyles();
        GUI.depth = -100; // odadaki diğer yazıların önünde çizilsin

        GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), dim);

        float scale = Screen.height / RefH;
        float offsetX = (Screen.width / scale - RefW) / 2f;
        GUI.matrix = Matrix4x4.TRS(new Vector3(offsetX * scale, 0, 0), Quaternion.identity, new Vector3(scale, scale, 1));

        var state = GameState.Instance;
        SaveData s = state.Data;

        GUI.DrawTexture(new Rect(100, 50, 1080, 620), panel);
        GUI.Label(new Rect(130, 65, 600, 50), "Silah Ağacı", title);
        GUI.Label(new Rect(730, 65, 420, 50), "XP: " + s.xp, new GUIStyle(title) { alignment = TextAnchor.UpperRight });

        // Silahlar soldan sağa, her biri bir öncekini gerektirir.
        for (int i = 0; i < upgrades.weapons.Length; i++)
        {
            float x = 130 + i * 260;
            DrawWeaponNode(state, s, i, new Rect(x, 130, 230, 360));
            if (i > 0) GUI.Label(new Rect(x - 30, 280, 30, 40), "→", title);
        }

        // Ek yükseltmeler
        DrawLevelRow(state, new Rect(130, 510, 500, 40),
            $"Can: {upgrades.baseHearts + s.heartLevel} kalp", s.heartLevel, upgrades.heartCosts, "Can", "Seviye başına +1 kalp",
            d => d.heartLevel++);
        DrawLevelRow(state, new Rect(130, 560, 500, 40),
            $"Hız: +%{Mathf.RoundToInt(upgrades.speedPerLevel * s.speedLevel * 100)}", s.speedLevel, upgrades.speedCosts, "Hız", "Seviye başına +%10 hareket hızı",
            d => d.speedLevel++);

        // Üzerine gelinen düğmenin etkisi ve maliyeti (GDD 13)
        if (!string.IsNullOrEmpty(GUI.tooltip))
            GUI.Label(new Rect(130, 620, 850, 40), GUI.tooltip, small);

        if (GUI.Button(new Rect(1000, 600, 150, 45), "Kapat (Esc)", button)) Close();
        GUI.matrix = Matrix4x4.identity;
    }

    private void DrawWeaponNode(GameState state, SaveData s, int i, Rect r)
    {
        var nodeData = upgrades.weapons[i];
        WeaponData w = nodeData.weapon;
        bool owned = s.unlockedWeapons[i];
        bool canUnlock = !owned && (i == 0 || s.unlockedWeapons[i - 1]);

        GUI.DrawTexture(r, white, ScaleMode.StretchToFill, false, 0, owned ? OwnedFill : canUnlock ? AvailableFill : LockedFill, 0, 0);
        if (canUnlock) GUI.DrawTexture(r, white, ScaleMode.StretchToFill, false, 0, Color.white, 3, 0); // beyaz çerçeve
        if (s.selectedWeapon == i) GUI.DrawTexture(r, white, ScaleMode.StretchToFill, false, 0, new Color(0.55f, 0.9f, 0.6f), 3, 0);
        Color oldContent = GUI.contentColor;
        if (!owned && !canUnlock) GUI.contentColor = new Color(0.5f, 0.5f, 0.55f);

        float y = r.y + 10;
        GUI.Label(new Rect(r.x + 10, y, r.width - 20, 34), w.displayName, label);
        y += 38;
        GUI.Label(new Rect(r.x + 10, y, r.width - 20, 70), WeaponStats(w, s, i), small);
        y += 80;

        if (!owned)
        {
            if (canUnlock)
            {
                GUI.enabled = s.xp >= nodeData.unlockCost;
                if (GUI.Button(new Rect(r.x + 10, y, r.width - 20, 44),
                        new GUIContent($"Aç ({nodeData.unlockCost} XP)", $"{w.displayName} silahını açar: {nodeData.unlockCost} XP"), button))
                    state.TryPurchase(nodeData.unlockCost, d => d.unlockedWeapons[i] = true);
                GUI.enabled = true;
            }
            else
            {
                GUI.Label(new Rect(r.x + 10, y, r.width - 20, 60),
                    $"Kilitli\nÖnce {upgrades.weapons[i - 1].weapon.displayName} ({nodeData.unlockCost} XP)", small);
            }
            GUI.contentColor = oldContent;
            return;
        }

        // Açık silah: seç ve geliştir
        if (s.selectedWeapon == i)
            GUI.Label(new Rect(r.x + 10, y, r.width - 20, 44), "✔ SEÇİLİ", new GUIStyle(label) { alignment = TextAnchor.MiddleCenter });
        else if (GUI.Button(new Rect(r.x + 10, y, r.width - 20, 44),
                     new GUIContent("Seç", "Arenaya bu silahla girersin"), button))
            state.SelectWeapon(i);
        y += 60;

        DrawUpgradeButton(state, new Rect(r.x + 10, y, r.width - 20, 44),
            "Hasar", "Seviye başına +%25 hasar", s.damageLevels[i], upgrades.damageCosts, d => d.damageLevels[i]++);
        y += 54;
        DrawUpgradeButton(state, new Rect(r.x + 10, y, r.width - 20, 44),
            "Atış hızı", "Seviye başına atış aralığı -%15", s.rateLevels[i], upgrades.rateCosts, d => d.rateLevels[i]++);
    }

    private string WeaponStats(WeaponData w, SaveData s, int i)
    {
        float dmg = w.damage * upgrades.DamageMultiplier(s.damageLevels[i]);
        float interval = w.fireInterval * upgrades.IntervalMultiplier(s.rateLevels[i]);
        string shots = w.projectiles > 1 ? $"{w.projectiles} x " : "";
        string pierce = w.maxHits > 1 ? $"\n{w.maxHits} düşmanı deler" : "";
        return $"Hasar {shots}{dmg:0.#}\nAralık {interval:0.##} sn{pierce}";
    }

    private void DrawUpgradeButton(GameState state, Rect r, string name, string effect, int level, int[] costs, System.Action<SaveData> apply)
    {
        int cost = UpgradeData.NextCost(costs, level);
        string text = cost < 0 ? $"{name} {level}/{costs.Length} (tam)" : $"{name} {level}/{costs.Length} · {cost} XP";
        string tip = cost < 0 ? $"{effect}. Son seviyede." : $"{effect}. Sonraki seviye: {cost} XP";
        GUI.enabled = cost >= 0 && state.Xp >= cost;
        if (GUI.Button(r, new GUIContent(text, tip), button)) state.TryPurchase(cost, apply);
        GUI.enabled = true;
    }

    private void DrawLevelRow(GameState state, Rect r, string current, int level, int[] costs, string name, string effect, System.Action<SaveData> apply)
    {
        GUI.Label(new Rect(r.x, r.y, 220, r.height), current, label);
        DrawUpgradeButton(state, new Rect(r.x + 230, r.y, 330, r.height), name, effect, level, costs, apply);
    }

    private void EnsureStyles()
    {
        if (title != null) return;
        title = new GUIStyle(GUI.skin.label) { fontSize = 34, fontStyle = FontStyle.Bold };
        title.normal.textColor = Color.white;
        label = new GUIStyle(GUI.skin.label) { fontSize = 24, fontStyle = FontStyle.Bold };
        label.normal.textColor = Color.white;
        small = new GUIStyle(GUI.skin.label) { fontSize = 19, wordWrap = true };
        small.normal.textColor = new Color(0.85f, 0.85f, 0.9f);
        button = new GUIStyle(GUI.skin.button) { fontSize = 17 };
        dim = SolidTexture(new Color(0f, 0f, 0f, 0.6f));
        panel = SolidTexture(new Color(0.09f, 0.10f, 0.15f, 1f));
        white = Texture2D.whiteTexture;
    }

    static Texture2D SolidTexture(Color c)
    {
        var t = new Texture2D(1, 1);
        t.SetPixel(0, 0, c);
        t.Apply();
        return t;
    }
}
