using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Duraklatma menüsü (GDD 13): devam et, ses seviyesi, ekran efekti (CRT), oyunu sıfırla (onay ister).
// Esc'nin tek sahibi burası: açık bir panel (silah ağacı) varsa önce onu kapatır.
public class PauseMenu : MonoBehaviour
{
    [SerializeField] private WeaponTreeUI treeUI; // odada var, arenada boş
    [SerializeField] private UpgradeStandUI upgradeUI;

    private RectTransform root;
    private RectTransform mainPanel;
    private RectTransform confirmPanel;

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
        else if (confirmPanel.gameObject.activeSelf) ShowConfirm(false);
        else SetPaused(!GamePause.IsPaused);
    }

    private void SetPaused(bool paused)
    {
        GamePause.IsPaused = paused;
        Time.timeScale = paused ? 0f : 1f;
        if (root != null)
        {
            root.gameObject.SetActive(paused);
            ShowConfirm(false);
        }
    }

    private void ShowConfirm(bool show)
    {
        confirmPanel.gameObject.SetActive(show);
        mainPanel.gameObject.SetActive(!show);
    }

    private void Build()
    {
        root = Ui.Stretch(transform, "PauseMenu");
        Ui.Image(root, null, Ui.Dim, raycast: true); // arkadaki her şeyi tıklamaya kapatır

        // Ana panel
        mainPanel = Ui.Rect(root, "Main", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(200, 198));
        Ui.Image(mainPanel, null, Ui.Panel);
        Ui.Border(mainPanel.GetComponent<Image>(), Ui.Mid);
        Ui.Text(Ui.Rect(mainPanel, "Title", new Vector2(0.5f, 1f), new Vector2(0, -10), new Vector2(180, 22)),
            "Duraklatıldı", 16, TextAlignmentOptions.Center).fontStyle = FontStyles.Bold;

        Ui.Button(mainPanel, "Resume", new Vector2(0.5f, 1f), new Vector2(0, -42), new Vector2(160, 24),
            "Devam et", 11, () => SetPaused(false));

        Ui.Text(Ui.Rect(mainPanel, "VolumeLabel", new Vector2(0.5f, 1f), new Vector2(0, -76), new Vector2(160, 14)),
            "Ses seviyesi", 10, TextAlignmentOptions.Left);
        BuildVolumeSlider(Ui.Rect(mainPanel, "Volume", new Vector2(0.5f, 1f), new Vector2(0, -94), new Vector2(160, 10)));

        var crt = Ui.Button(mainPanel, "Crt", new Vector2(0.5f, 1f), new Vector2(0, -122), new Vector2(160, 24),
            CrtLabel(), 11, null);
        var crtLabel = crt.GetComponentInChildren<TextMeshProUGUI>();
        crt.onClick.AddListener(() =>
        {
            CrtEffect.SetEnabled(!CrtEffect.Enabled);
            crtLabel.text = CrtLabel();
        });

        Ui.Button(mainPanel, "Reset", new Vector2(0.5f, 1f), new Vector2(0, -156), new Vector2(160, 24),
            "Oyunu sıfırla", 11, () => ShowConfirm(true));

        // Arcade turu buradan bitirilebilir (GDD 11.3): rekor yazılır, odaya dönülür
        var run = RunTracker.Current;
        if (run != null && run.Arcade)
        {
            mainPanel.sizeDelta += new Vector2(0, 34);
            Ui.Button(mainPanel, "Quit", new Vector2(0.5f, 1f), new Vector2(0, -190), new Vector2(160, 24),
                "Odaya dön", 11, () => { SetPaused(false); run.QuitArcade(); });
        }

        // Onay paneli
        confirmPanel = Ui.Rect(root, "Confirm", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(240, 110));
        Ui.Image(confirmPanel, null, Ui.Panel);
        Ui.Border(confirmPanel.GetComponent<Image>(), new Color32(0xE4, 0x3B, 0x44, 0xFF));
        Ui.Text(Ui.Rect(confirmPanel, "Question", new Vector2(0.5f, 1f), new Vector2(0, -12), new Vector2(220, 44)),
            "Bütün ilerleme silinecek: orb'lar, tüpler, silahlar.\nEmin misin?", 11, TextAlignmentOptions.Center);
        Ui.Button(confirmPanel, "Yes", new Vector2(0.5f, 0f), new Vector2(-55, 14), new Vector2(95, 24),
            "Evet, sıfırla", 11, ResetGame);
        Ui.Button(confirmPanel, "No", new Vector2(0.5f, 0f), new Vector2(55, 14), new Vector2(95, 24),
            "Vazgeç", 11, () => ShowConfirm(false));
    }

    private static string CrtLabel() => CrtEffect.Enabled ? "Tüplü ekran: açık" : "Tüplü ekran: kapalı";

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

    private void ResetGame()
    {
        GameState.Instance.ResetProgress();
        SetPaused(false);
        SceneLoader.LoadHub();
    }
}
