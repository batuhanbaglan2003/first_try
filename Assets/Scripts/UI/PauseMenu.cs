using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Duraklatma menüsü (GDD 13): devam et, dil, arenada ve boss savaşında odaya dön; altta ayrı bölümde ses seviyesi.
// Esc'nin tek sahibi burası: açık bir panel (silah ağacı) varsa önce onu kapatır.
public class PauseMenu : MonoBehaviour
{
    [SerializeField] private WeaponTreeUI treeUI; // odada var, arenada boş
    [SerializeField] private UpgradeStandUI upgradeUI;

    private RectTransform root;
    private RectTransform mainPanel;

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
        if (kb == null || !kb.escapeKey.wasPressedThisFrame) return;
        // Çıkış ekranı Esc'yi kendisi karşılar (kapanır), duraklatma açılmasın
        if (ExitScreen.IsOpen || ExitScreen.ClosedFrame == Time.frameCount) return;
        if (EndScreen.IsOpen) return; // bitiş ekranında duraklatma yok

        if (treeUI != null && WeaponTreeUI.IsOpen) treeUI.Close();
        else if (upgradeUI != null && UpgradeStandUI.IsOpen) upgradeUI.Close();
        else SetPaused(!GamePause.IsPaused);
    }

    private void SetPaused(bool paused)
    {
        GamePause.IsPaused = paused;
        Time.timeScale = paused ? 0f : 1f;
        if (root != null)
        {
            root.gameObject.SetActive(paused);
        }
    }

    private void Build()
    {
        root = Ui.Stretch(transform, "PauseMenu");
        Ui.Image(root, null, Ui.Dim, raycast: true); // arkadaki her şeyi tıklamaya kapatır

        // Savaştan çıkış (GDD 13): boss'ta cezasız; normal turda ölüm sayılır; arcade'de rekor yazılır
        var run = RunTracker.Current;
        var bossArena = BossArena.Current;
        bool canQuit = run != null || bossArena != null;

        // Ana panel: üstte butonlar alt alta, en altta ayrı bölümde ses ayarı
        float height = canQuit ? 230 : 196;
        mainPanel = Ui.Rect(root, "Main", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(200, height));
        Ui.Monitor(mainPanel);
        Ui.Text(Ui.Rect(mainPanel, "Title", new Vector2(0.5f, 1f), new Vector2(0, -10), new Vector2(180, 22)),
            Loc.T("Duraklatıldı", "Paused"), 16, TextAlignmentOptions.Center).fontStyle = FontStyles.Bold;

        float y = -42;
        Ui.Button(mainPanel, "Resume", new Vector2(0.5f, 1f), new Vector2(0, y), new Vector2(160, 24),
            Loc.T("Devam et", "Resume"), 11, () => SetPaused(false));
        y -= 34;

        // Dil (GDD 13): menü hemen yeni dilde kurulur. Odada sahne yeniden yüklenir, arenada geri kalanı sonraki sahnede değişir.
        Ui.Button(mainPanel, "Language", new Vector2(0.5f, 1f), new Vector2(0, y), new Vector2(160, 24),
            Loc.En ? "Language: English" : "Dil: Türkçe", 11, ToggleLanguage);
        y -= 34;

        // CRT ekran modu (GDD 14.7): TV'siz bombeli ya da TV kasalı; F8 ile de değişir
        Ui.Button(mainPanel, "Screen", new Vector2(0.5f, 1f), new Vector2(0, y), new Vector2(160, 24),
            CrtEffect.Style == 1 ? Loc.T("Ekran: TV", "Screen: TV") : Loc.T("Ekran: Tüp", "Screen: Tube"), 11, () =>
            {
                CrtEffect.ToggleStyle();
                Destroy(root.gameObject);
                Build();
                root.gameObject.SetActive(true);
            });
        y -= 34;

        if (canQuit)
        {
            string label = run != null && !run.Arcade
                ? Loc.T("Odaya dön (ölüm sayılır)", "Leave (counts as death)")
                : Loc.T("Odaya dön", "Back to room");
            Ui.Button(mainPanel, "Quit", new Vector2(0.5f, 1f), new Vector2(0, y), new Vector2(160, 24),
                label, 11, () =>
                {
                    SetPaused(false);
                    if (run != null) run.QuitToHub();
                    else bossArena.QuitToHub();
                });
        }

        // Ses bölümü: ince çizgiyle butonlardan ayrılır
        Ui.Image(Ui.Rect(mainPanel, "Divider", new Vector2(0.5f, 0f), new Vector2(0, 52), new Vector2(170, 1)), null, Ui.Mid);
        Ui.Text(Ui.Rect(mainPanel, "VolumeLabel", new Vector2(0.5f, 0f), new Vector2(0, 30), new Vector2(160, 14)),
            Loc.T("Ses", "Volume"), 10, TextAlignmentOptions.Center);
        BuildVolumeSlider(Ui.Rect(mainPanel, "Volume", new Vector2(0.5f, 0f), new Vector2(0, 14), new Vector2(160, 10)));
    }

    private void ToggleLanguage()
    {
        Loc.SetEnglish(!Loc.En);
        bool inHub = RoundManager.Current == null && BossArena.Current == null;
        if (inHub)
        {
            // Odada kayıp yok: sahne yeni dilde baştan kurulur
            SetPaused(false);
            UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            return;
        }
        Destroy(root.gameObject);
        Build();
        root.gameObject.SetActive(true);
    }

    private void BuildVolumeSlider(RectTransform rt)
    {
        Ui.Image(rt, null, Ui.Dark, raycast: true); // çubuğa tıklayınca da değişsin
        var fillArea = Ui.Stretch(rt, "Fill Area");
        var fill = Ui.Stretch(fillArea, "Fill");
        Ui.Image(fill, null, Ui.White);
        var handleArea = Ui.Stretch(rt, "Handle Area");
        var handle = Ui.Rect(handleArea, "Handle", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(6, 14));
        var handleImg = Ui.Image(handle, null, Ui.White, raycast: true);

        var slider = rt.gameObject.AddComponent<Slider>();
        slider.fillRect = fill;
        slider.handleRect = handle;
        slider.targetGraphic = handleImg;
        slider.minValue = 0f;
        slider.maxValue = 1f;
        slider.value = AudioListener.volume;
        slider.onValueChanged.AddListener(AudioManager.SetVolume);
    }
}
