using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Bomba yağmuru özel raundu (GDD 0.57, 0.67): normal düşmanların yanında, yukarıdan salvolar hâlinde bombalar düşer.
// Önce yerde gölgesi belirir ve büyür (0,95 sn, halkası hızlanarak yanıp söner), sonra patlar.
// Salvodaki bombalardan biri oyuncunun gideceği yere, diğerleri çevresine (2-7 birim, birbirinden en az 2 birim uzak). Duvar içine düşmez.
public class Bombardment : MonoBehaviour
{
    const float Every = 1.6f; // 0.67: salvo aralığı 1,1 → 1,6 sn
    const float Fall = 0.95f; // 0.67: uyarı süresi 1,2 → 0,95 sn
    const float Radius = 1.7f; // 0.67: patlama yarıçapı 1,4 → 1,7
    const float MinGap = 2f, ScatterMin = 2f, ScatterMax = 7f; // 0.67: salvo dağılımı (2-7 birim, en az 2 birim ara)

    private Coroutine loop;
    private PlayerHealth player;
    private Rigidbody2D playerBody;
    private int wallMask;
    private readonly List<GameObject> activeMarkers = new List<GameObject>(); // 0.67: raund bitince havadaki bombaları temizlemek için
    private readonly List<Vector2> salvoSpots = new List<Vector2>();

    public void Begin()
    {
        End();
        player = FindAnyObjectByType<PlayerHealth>();
        playerBody = player != null ? player.GetComponent<Rigidbody2D>() : null;
        wallMask = LayerMask.GetMask("Wall");
        loop = StartCoroutine(Loop());
    }

    public void End()
    {
        StopAllCoroutines(); // 0.67: raund bitince düşmekte olan tüm bombalar durdurulur ve işaretleri silinir
        loop = null;
        for (int i = 0; i < activeMarkers.Count; i++)
            if (activeMarkers[i] != null) Destroy(activeMarkers[i]);
        activeMarkers.Clear();
    }

    // 0.67: salvoda 3 bomba (4. dalgadan itibaren 4, 6. dalgadan itibaren 5)
    private static int SalvoCount()
    {
        int wave = RoundManager.Current != null ? RoundManager.Current.Wave : 1;
        return wave >= 6 ? 5 : wave >= 4 ? 4 : 3;
    }

    private Vector2 Clamp(Vector2 p) => WaveSpawner.Instance != null ? WaveSpawner.Instance.ClampToArena(p) : p;

    private bool SpotValid(Vector2 spot)
    {
        if (Physics2D.OverlapCircle(spot, 0.5f, wallMask) != null) return false;
        float minGapSq = MinGap * MinGap;
        for (int i = 0; i < salvoSpots.Count; i++)
            if ((salvoSpots[i] - spot).sqrMagnitude < minGapSq) return false;
        return true;
    }

    private IEnumerator Loop()
    {
        yield return new WaitForSeconds(1.5f);
        while (player != null)
        {
            Vector2 p = player.transform.position;
            Vector2 v = playerBody != null ? playerBody.linearVelocity : Vector2.zero;
            int count = SalvoCount();
            salvoSpots.Clear();

            // 0.67: salvodaki ilk bomba oyuncunun gideceği yere
            Vector2 lead = Clamp(p + v * Fall * 0.8f);
            if (SpotValid(lead)) salvoSpots.Add(lead);

            // 0.67: diğer bombalar oyuncunun 2-7 birim çevresine, birbirinden en az 2 birim uzak
            for (int attempts = 0; salvoSpots.Count < count && attempts < count * 16; attempts++)
            {
                float a = Random.Range(0f, Mathf.PI * 2f);
                Vector2 spot = Clamp(p + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Random.Range(ScatterMin, ScatterMax));
                if (SpotValid(spot)) salvoSpots.Add(spot);
            }

            for (int i = 0; i < salvoSpots.Count; i++) StartCoroutine(Bomb(salvoSpots[i]));
            yield return new WaitForSeconds(Every);
        }
    }

    private IEnumerator Bomb(Vector2 spot)
    {
        var fx = ArenaFx.Instance;
        if (fx == null) yield break;
        var shadow = fx.MakeMarker(false, new Color(0f, 0f, 0f, 0.45f), 0.2f, 2);
        var ring = fx.MakeMarker(true, Color.white, Radius, 2);
        activeMarkers.Add(shadow.gameObject);
        activeMarkers.Add(ring.gameObject);
        shadow.transform.position = ring.transform.position = spot;
        for (float t = 0f; t < Fall; t += Time.deltaTime)
        {
            float k = t / Fall;
            shadow.transform.localScale = Vector3.one * Mathf.Lerp(0.3f, Radius * 2f, k * k);
            float rate = Mathf.Lerp(4f, 16f, k);
            ring.color = new Color(1f, 1f, 1f, Mathf.FloorToInt(t * rate) % 2 == 0 ? 0.8f : 0.25f);
            yield return null;
        }
        activeMarkers.Remove(shadow.gameObject);
        activeMarkers.Remove(ring.gameObject);
        Destroy(shadow.gameObject);
        Destroy(ring.gameObject);
        fx.Explosion(spot, Radius, Color.white, 0.12f);
        if (player != null && Vector2.Distance(player.transform.position, spot) < Radius + 0.3f)
            player.TakeHit(PlayerHealth.MineHp, (Vector2)player.transform.position - spot);
    }

    private void OnDisable() => End();
}
