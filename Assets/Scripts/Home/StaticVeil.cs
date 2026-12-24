using UnityEngine;

// Bütün görüntüyü örten iri karıncalanma: gerçek evden öbür boyuta geçerken (HomePull → HomeGuide)
public class StaticVeil : MonoBehaviour
{
    private const int W = 160, H = 180; // hücre; bir hücre 4x2 çizim pikseli
    private const float FrameTime = 0.07f;

    private static StaticVeil current;
    private Texture2D texture;
    private readonly Color32[] pixels = new Color32[W * H];
    private float amount, timer;

    // amount 0-1: örtülen hücre oranı, 0 kaldırır
    public static void Show(float amount, Material material)
    {
        if (current == null)
        {
            if (amount <= 0f) return;
            current = new GameObject("StaticVeil").AddComponent<StaticVeil>();
            current.Build(material);
        }
        current.amount = amount;
        current.gameObject.SetActive(amount > 0f);
        if (amount > 0f) current.Fill();
    }

    private void Build(Material material)
    {
        texture = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
        var sr = gameObject.AddComponent<SpriteRenderer>();
        sr.sprite = Sprite.Create(texture, new Rect(0, 0, W, H), new Vector2(0.5f, 0.5f), 4f);
        sr.sharedMaterial = material;
        sr.sortingOrder = 800;
        transform.localScale = new Vector3(1f, 0.5f, 1f);
    }

    private void OnDestroy()
    {
        if (texture != null) Destroy(texture);
    }

    private void Fill()
    {
        timer = 0f;
        for (int i = 0; i < pixels.Length; i++)
        {
            byte v = (byte)(96 + 25 * Random.Range(0, 4));
            pixels[i] = Random.value < amount ? new Color32(v, v, (byte)(v + 12), 230) : new Color32(0, 0, 0, 0);
        }
        texture.SetPixels32(pixels);
        texture.Apply(false);
    }

    private void LateUpdate()
    {
        var cam = Camera.main;
        if (cam != null) transform.position = (Vector2)cam.transform.position;
        timer += Time.deltaTime;
        if (timer >= FrameTime) Fill();
    }
}
