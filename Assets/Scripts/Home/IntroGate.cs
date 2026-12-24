using UnityEngine;

// Oyun öbür boyutun evinde açılır; açılış henüz bitmediyse önce gerçek eve geçilir (HomeCargo).
[DefaultExecutionOrder(-1000)]
public class IntroGate : MonoBehaviour
{
    private void Awake()
    {
        if (GameState.Instance.Data.introStep >= HomeCargo.Done) return;
        if (Camera.main != null) Camera.main.cullingMask = 0; // geçilene kadar öbür ev bir an görünmesin
        SceneLoader.LoadRealHome();
    }
}
