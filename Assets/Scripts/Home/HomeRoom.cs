using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Çocuğun odası (5d): gündüz ve akşam ışığı, çizim sırası. Gerçek evde TV camı (CRT) yoktur,
// oyunun sahnelerine geçilince geri açılır.
public class HomeRoom : MonoBehaviour
{
    [SerializeField] private bool night; // konsolun içindeki kopya: ışığı sahnede kurulu, TV camı açık
    [SerializeField] private bool evening = true;
    [SerializeField] private Light2D globalLight;
    [SerializeField] private Color dayColor = new Color(1f, 0.99f, 0.97f);
    [SerializeField] private Color eveningColor = new Color(0.78f, 0.73f, 0.87f);
    [SerializeField] private GameObject[] eveningOnly; // lambalar, TV ekranı, akşam göğü
    [SerializeField] private GameObject[] dayOnly;     // gündüz göğü ve güneş

    private GameObject crt;

    // Yukarıda duran arkada, aşağıda duran önde çizilir (piksel başına iki sıra: eşyanın ışığı eşyanın hemen önünde)
    public static int Order(float y) => Mathf.RoundToInt(-y * 32f);

    private void Start()
    {
        if (night)
        {
            SceneLoader.EnterNightHome();
            return;
        }
        if (CrtEffect.Instance != null)
        {
            crt = CrtEffect.Instance.gameObject;
            crt.SetActive(false);
        }
        Apply();
    }

    private void OnDestroy()
    {
        if (crt != null) crt.SetActive(true);
    }

    private void Apply()
    {
        globalLight.color = evening ? eveningColor : dayColor;
        foreach (var g in eveningOnly) g.SetActive(evening);
        foreach (var g in dayOnly) g.SetActive(!evening);
    }

#if UNITY_EDITOR
    // Sadece denemede: L ile gündüz ve akşam arasında geçiş
    private void Update()
    {
        if (night || Keyboard.current == null || !Keyboard.current.lKey.wasPressedThisFrame) return;
        evening = !evening;
        Apply();
    }
#endif
}
