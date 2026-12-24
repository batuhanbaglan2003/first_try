using UnityEngine;

// Eşyadan çıkan küçük parçacık (HomeToy): dört karesini oynarken süzülür, sonra yok olur. Yeri piksele oturur.
public class HomePuff : MonoBehaviour
{
    public const float Life = 0.75f;

    private Sprite[] frames;
    private Vector2 position, speed;
    private float age, life;
    private SpriteRenderer sr;

    public static void Spawn(Transform parent, Sprite[] frames, Material material, Vector2 at, Vector2 speed, float life = Life)
    {
        var p = new GameObject("Puff").AddComponent<HomePuff>();
        p.transform.SetParent(parent, false);
        p.sr = p.gameObject.AddComponent<SpriteRenderer>();
        p.sr.sharedMaterial = material;
        p.sr.sortingOrder = 580;
        p.frames = frames;
        p.position = at;
        p.speed = speed;
        p.life = life;
        p.Apply();
    }

    private void Update()
    {
        age += Time.deltaTime;
        if (age >= life) { Destroy(gameObject); return; }
        position += speed * Time.deltaTime;
        Apply();
    }

    private void Apply()
    {
        transform.position = new Vector3(Mathf.Round(position.x * 16f) / 16f, Mathf.Round(position.y * 16f) / 16f, 0f);
        sr.sprite = frames[Mathf.Min(frames.Length - 1, (int)(age / life * frames.Length))];
    }
}
