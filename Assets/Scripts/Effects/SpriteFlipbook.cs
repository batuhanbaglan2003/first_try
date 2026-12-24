using UnityEngine;

// Basit kare kare animasyon: sprite'ları sırayla gösterir. Animator gerektirmez.
// loop kapalıysa son karede durur (patlama gibi bir kerelik efektler).
[RequireComponent(typeof(SpriteRenderer))]
public class SpriteFlipbook : MonoBehaviour
{
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float fps = 8f;
    [SerializeField] private bool loop = true;
    [SerializeField] private float startAt; // yan yana duranlar aynı anda kıpırdamasın (saniye)

    private SpriteRenderer sr;
    private float timer;

    private void Awake() => sr = GetComponent<SpriteRenderer>();

    private void OnEnable()
    {
        timer = startAt;
        if (sr != null && frames != null && frames.Length > 0) sr.sprite = frames[0];
    }

    private void Update()
    {
        if (frames == null || frames.Length == 0) return;
        timer += Time.deltaTime;
        int i = Mathf.FloorToInt(timer * fps);
        i = loop ? i % frames.Length : Mathf.Min(i, frames.Length - 1);
        sr.sprite = frames[i];
    }
}
