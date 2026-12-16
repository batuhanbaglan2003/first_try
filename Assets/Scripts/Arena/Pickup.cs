using UnityEngine;

// Düşmanlardan düşen paket (GDD 5). Can paketi +15 can (beyaz zemin, kırmızı artı), kalkan paketi +1 kalkan (mavi halka).
// Hafifçe zıplar, oyuncu yaklaşınca ona çekilir, değince alınır. 12 sn sonra (son 3 sn yanıp sönerek) kaybolur.
public class Pickup : MonoBehaviour
{
    public enum Kind { Health, Shield }
    public const int HealthAmount = 15;
    public static Sprite HealthArt, ShieldArt;
    const float Life = 12f, PullRadius = 2.5f, PullSpeed = 9f, TakeRadius = 0.55f;

    private Kind kind;
    private float age;
    private Vector2 basePos;
    private SpriteRenderer[] parts;
    private static PlayerHealth player;

    public static void Spawn(Kind kind, Vector2 pos, Sprite square, Sprite ring, Material mat)
    {
        if (square == null) return;
        var go = new GameObject(kind == Kind.Health ? "HealthPack" : "ShieldPack");
        go.transform.position = pos;
        var pk = go.AddComponent<Pickup>();
        pk.kind = kind;
        pk.basePos = pos;
        if (kind == Kind.Health)
        {
            if (HealthArt != null) Part(go, HealthArt, mat, Color.white, Vector3.one, 8);
            else
            {
                Part(go, square, mat, new Color(0.95f, 0.95f, 1f), new Vector3(0.62f, 0.62f, 1f), 7);
                Part(go, square, mat, new Color(0.9f, 0.18f, 0.22f), new Vector3(0.42f, 0.13f, 1f), 8);
                Part(go, square, mat, new Color(0.9f, 0.18f, 0.22f), new Vector3(0.13f, 0.42f, 1f), 8);
            }
        }
        else
        {
            if (ShieldArt != null) Part(go, ShieldArt, mat, Color.white, Vector3.one, 8);
            else
            {
                Part(go, ring != null ? ring : square, mat, new Color(0.6f, 0.85f, 1f), new Vector3(0.75f, 0.75f, 1f), 8);
                Part(go, square, mat, new Color(0.75f, 0.9f, 1f), new Vector3(0.22f, 0.22f, 1f), 8);
            }
        }
        pk.parts = go.GetComponentsInChildren<SpriteRenderer>();
    }

    private static SpriteRenderer Part(GameObject parent, Sprite s, Material mat, Color c, Vector3 scale, int order)
    {
        var go = new GameObject("Part");
        go.transform.SetParent(parent.transform, false);
        go.transform.localScale = scale;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = s;
        if (mat != null) sr.sharedMaterial = mat;
        sr.color = c;
        sr.sortingOrder = order;
        return sr;
    }

    private void Update()
    {
        age += Time.deltaTime;
        if (age >= Life) { Destroy(gameObject); return; }
        if (player == null) player = FindAnyObjectByType<PlayerHealth>();

        bool visible = age < Life - 3f || Mathf.FloorToInt(age * 8f) % 2 == 0;
        foreach (var p in parts) p.enabled = visible;

        if (player != null && !player.IsDead)
        {
            Vector2 to = (Vector2)player.transform.position - basePos;
            float d = to.magnitude;
            if (d < TakeRadius) { Take(); return; }
            if (d < PullRadius) basePos = Vector2.MoveTowards(basePos, player.transform.position, PullSpeed * Time.deltaTime);
        }
        transform.position = basePos + new Vector2(0f, 0.08f * Mathf.Sin(age * 5f));
    }

    private void Take()
    {
        if (kind == Kind.Health) player.Heal(HealthAmount);
        else player.AddShield();
        Sfx.Play(Sfx.Lib?.orbPickup, 0.9f);
        ArenaFx.Instance?.Explosion(transform.position, 0.5f, kind == Kind.Health ? new Color(1f, 0.4f, 0.45f) : new Color(0.6f, 0.85f, 1f), 0f);
        Destroy(gameObject);
    }
}
