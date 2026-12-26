using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;

// Duraklatma menüsü (GDD 13): eski TV'lerin ekran üstü menüsü gibi satırlar. Fareyle ya da ok tuşları + Enter ile kullanılır.
// Esc'nin tek sahibi burası: açık bir panel (silah ağacı) varsa önce onu kapatır.
public class PauseMenu : MonoBehaviour
{
    [SerializeField] private WeaponTreeUI treeUI; // odada var, arenada boş
    [SerializeField] private UpgradeStandUI upgradeUI;

    private RectTransform root;
    private readonly List<OsdRow> rows = new List<OsdRow>();
    private int selected;
    private bool hasSkip;
    private static bool Teaching => HomeEnding.Playing || HomeCargo.Playing || (HomeGuide.Current != null ? HomeGuide.Current.Teaching : ArenaGuide.Current != null && ArenaGuide.Current.Teaching);

    private void Start()
    {
        Build();
        root.gameObject.SetActive(false);
    }

    private void OnDestroy()
    {
        // Sahne değişirken menü açık kaldıysa oyun donuk kalmasın.
        if (GamePause.IsPaused) SetPaused(false);
    }

    private void Update()
    {
        var kb = Keyboard.current;
        if (kb == null) return;
        if (openedFrame == Time.frameCount) return; // açan tuş ilk satıra da basmasın
        if (GamePause.IsPaused && root != null && root.gameObject.activeSelf) Navigate(kb);
        if (!kb.escapeKey.wasPressedThisFrame) return;
        // Çıkış ekranı Esc'yi kendisi karşılar (kapanır), duraklatma açılmasın
        if (ExitScreen.IsOpen || ExitScreen.ClosedFrame == Time.frameCount) return;
        if (MainMenu.Current != null && MainMenu.Current.Locked) return;
        if (HomeSeat.IsSeated) return; // TV başında Esc minderden kaldırır

        if (treeUI != null && WeaponTreeUI.IsOpen) treeUI.Close();
        else if (upgradeUI != null && UpgradeStandUI.IsOpen) upgradeUI.Close();
        else SetPaused(!GamePause.IsPaused);
    }

    // Ana menünün ayarları
    private int openedFrame = -1;
    public static int ClosedFrame { get; private set; } = -1;
    public void Open()
    {
        openedFrame = Time.frameCount;
        SetPaused(true);
    }

    private void SetPaused(bool paused)
    {
        if (!paused) ClosedFrame = Time.frameCount;
        GamePause.IsPaused = paused;
        Time.timeScale = paused ? 0f : 1f;
        if (root != null)
        {
            if (paused && hasSkip != Teaching) // öğretici bittiyse satırı kalkar
            {
                Destroy(root.gameObject);
                Build();
            }
            if (paused) Select(0);
            root.gameObject.SetActive(paused);
        }
    }

    // Kumanda gibi: yukarı-aşağı satır, sağ-sol değer, Enter seç
    private void Navigate(Keyboard kb)
    {
        int dy = (kb.downArrowKey.wasPressedThisFrame || kb.sKey.wasPressedThisFrame ? 1 : 0)
               - (kb.upArrowKey.wasPressedThisFrame || kb.wKey.wasPressedThisFrame ? 1 : 0);
        if (dy != 0) Select((selected + dy + rows.Count) % rows.Count);
        int dx = (kb.rightArrowKey.wasPressedThisFrame || kb.dKey.wasPressedThisFrame ? 1 : 0)
               - (kb.leftArrowKey.wasPressedThisFrame || kb.aKey.wasPressedThisFrame ? 1 : 0);
        var row = rows[selected];
        if (dx != 0 && row.Level != null) row.SetLevel(Mathf.Clamp(row.Level() + dx, 0, OsdRow.Steps));
        else if (dx != 0 && row.Value != null) row.Pressed();
        else if (kb.enterKey.wasPressedThisFrame && !kb.altKey.isPressed || kb.numpadEnterKey.wasPressedThisFrame) row.Pressed?.Invoke();
        else foreach (var r in rows) r.Refresh(); // F8 ile değişen ekran modu da yazsın
    }

    private void Select(int index)
    {
        selected = Mathf.Clamp(index, 0, rows.Count - 1);
        for (int i = 0; i < rows.Count; i++) rows[i].Select(i == selected);
    }

    const float RowW = 224f, RowH = 22f, TitleH = 28f;
    static readonly Color OsdBlue = new Color32(0x26, 0x2E, 0x86, 0xF2);

    private void Build()
    {
        rows.Clear();
        root = Ui.Stretch(transform, "PauseMenu");
        // Arkası hafif kısılır (oyun canlı kalsın); kenarları camın dışına taşar ki çerçeve gibi görünmesin
        var dim = Ui.Stretch(root, "Dim");
        dim.offsetMin = new Vector2(-80f, -80f);
        dim.offsetMax = new Vector2(80f, 80f);
        Ui.Image(dim, null, new Color(0f, 0f, 0.05f, 0.35f), raycast: true); // arkadaki her şeyi tıklamaya kapatır

        // Savaştan çıkış (GDD 13): boss'ta cezasız; normal turda ölüm sayılır; arcade'de rekor yazılır
        var run = RunTracker.Current;
        var bossArena = BossArena.Current;
        bool menu = MainMenu.Current != null, home = !menu && run == null && bossArena == null && !Teaching;
        bool canQuit = run != null || bossArena != null;

        hasSkip = Teaching;
        int count = (menu ? 4 : 5) + (canQuit || home ? 1 : 0) + (hasSkip ? 1 : 0);
        var panel = Ui.Rect(root, "Main", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(RowW + 12f, TitleH + count * RowH + 12f));
        Ui.Border(Ui.Image(panel, null, OsdBlue, raycast: true), Ui.White);

        // Başlık: duraklat simgesi ve yazı, altında çizgi
        for (int i = 0; i < 2 && !menu; i++)
            Ui.Image(Ui.Rect(panel, "PauseSign", new Vector2(0f, 1f), new Vector2(16f + i * 6f, -9f), new Vector2(4f, 11f)), null, Ui.White);
        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0f, 1f), new Vector2(menu ? 16f : 34f, -6f), new Vector2(180f, 16f)),
            menu ? Loc.T("AYARLAR", "SETTINGS") : Loc.T("DURAKLATILDI", "PAUSED"), 11, TextAlignmentOptions.Left).textWrappingMode = TextWrappingModes.NoWrap;
        Ui.Image(Ui.Rect(panel, "Line", new Vector2(0.5f, 1f), new Vector2(0f, -TitleH + 2f), new Vector2(RowW, 1f)), null, Ui.White);

        Row(panel, menu ? Loc.T("Geri", "Back") : Loc.T("Devam et", "Resume"), () => SetPaused(false));
        // Dil (GDD 13): menü hemen yeni dilde kurulur. Odada sahne yeniden yüklenir, arenada geri kalanı sonraki sahnede değişir.
        Row(panel, Loc.T("Dil", "Language"), ToggleLanguage, () => Loc.En ? "English" : "Türkçe");
        // CRT ekran modu (GDD 14.7): TV'siz bombeli ya da TV kasalı; F8 ile de değişir
        if (!menu) Row(panel, Loc.T("Ekran (F8)", "Screen (F8)"), () =>
        {
            CrtEffect.ToggleStyle();
            Select(selected);
        }, () => CrtEffect.Style == 1 ? Loc.T("TV", "TV") : Loc.T("Tüp", "Tube"));
        VolumeRow(panel, Loc.T("Müzik", "Music"), () => AudioManager.MusicVolume, AudioManager.SetMusicVolume);
        VolumeRow(panel, Loc.T("Efekt", "Effects"), () => AudioManager.EffectsVolume, AudioManager.SetEffectsVolume);
        if (hasSkip) Row(panel, HomeEnding.Playing ? Loc.T("Sahneyi geç", "Skip scene") : HomeCargo.Playing ? Loc.T("Açılışı atla", "Skip intro") : Loc.T("Öğreticiyi atla", "Skip tutorial"), () =>
        {
            SetPaused(false);
            if (HomeEnding.Playing) HomeEnding.Finish();
            else if (HomeCargo.Playing) HomeCargo.Current.Skip();
            else if (HomeGuide.Current != null) HomeGuide.Current.Skip();
            else ArenaGuide.Current.Skip();
        });
        if (canQuit)
        {
            string label = run != null && !run.Arcade
                ? Loc.T("Odaya dön (ölüm sayılır)", "Leave (counts as death)")
                : Loc.T("Odaya dön", "Back to room");
            Row(panel, label, () =>
            {
                SetPaused(false);
                if (run != null) run.QuitToHub();
                else bossArena.QuitToHub();
            });
        }
        if (home) Row(panel, Loc.T("Ana menü", "Main menu"), () =>
        {
            GameState.Instance.SaveLoad();
            SetPaused(false);
            SceneLoader.LoadMenu();
        });
        Select(selected);
    }

    private OsdRow NewRow(RectTransform panel)
    {
        int index = rows.Count;
        var rt = Ui.Rect(panel, "Row" + index, new Vector2(0.5f, 1f), new Vector2(0f, -TitleH - 4f - index * RowH), new Vector2(RowW, RowH));
        var row = rt.gameObject.AddComponent<OsdRow>();
        row.Hovered = () => Select(index);
        rows.Add(row);
        return row;
    }

    private void Row(RectTransform panel, string label, Action press, Func<string> value = null)
    {
        var row = NewRow(panel);
        row.Value = value;
        row.Pressed = () =>
        {
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            press();
        };
        row.Build(label, RowW, RowH);
    }

    private void VolumeRow(RectTransform panel, string label, Func<float> get, Action<float> set)
    {
        var row = NewRow(panel);
        row.Level = () => Mathf.RoundToInt(get() * OsdRow.Steps);
        row.SetLevel = level =>
        {
            if (level == row.Level()) return; // sürüklerken aynı kademede tekrar çalmasın
            set(level / (float)OsdRow.Steps);
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            row.Refresh();
        };
        row.Build(label, RowW, RowH);
    }

    private void ToggleLanguage()
    {
        Loc.SetEnglish(!Loc.En);
        bool inHub = RoundManager.Current == null && BossArena.Current == null;
        if (inHub)
        {
            // Odada kayıp yok: sahne yeni dilde baştan kurulur
            SetPaused(false);
            MainMenu.ReopenSettings = MainMenu.Current != null;
            UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            return;
        }
        Destroy(root.gameObject);
        Build();
        root.gameObject.SetActive(true);
    }
}
