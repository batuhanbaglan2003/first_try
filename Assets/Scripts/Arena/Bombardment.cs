using System.Collections;
using UnityEngine;

// Bomba yağmuru özel raundu (GDD 0.57): normal düşmanların yanında, yukarıdan bombalar düşer.
// Önce yerde gölgesi belirir ve büyür (1,2 sn, halkası hızlanarak yanıp söner), sonra patlar.
// Bombaların üçte biri oyuncunun gideceği yere, kalanı çevresine (3-6 birim). Duvar içine düşmez.
public class Bombardment : MonoBehaviour
{
    const float Every = 1.1f, Fall = 1.2f, Radius = 1.4f;

    private Coroutine loop;
    private PlayerHealth player;
    private Rigidbody2D playerBody;
    private int wallMask;

    public void Begin()
    {
        player = FindAnyObjectByType<PlayerHealth>();
        playerBody = player != null ? player.GetComponent<Rigidbody2D>() : null;
        wallMask = LayerMask.GetMask("Wall");
        if (loop != null) StopCoroutine(loop);
        loop = StartCoroutine(Loop());
    }

    public void End()
    {
        if (loop != null) StopCoroutine(loop);
        loop = null;
    }

    private IEnumerator Loop()
    {
        yield return new WaitForSeconds(1.5f);
        while (player != null)
        {
            Vector2 p = player.transform.position;
            Vector2 v = playerBody != null ? playerBody.linearVelocity : Vector2.zero;
            Vector2 spot = Random.value < 0.34f ? p + v * Fall * 0.8f : p + Random.insideUnitCircle.normalized * Random.Range(3f, 6f);
            if (Physics2D.OverlapCircle(spot, 0.5f, wallMask) == null) StartCoroutine(Bomb(spot));
            yield return new WaitForSeconds(Every * Random.Range(0.8f, 1.2f));
        }
    }

    private IEnumerator Bomb(Vector2 spot)
    {
        var fx = ArenaFx.Instance;
        if (fx == null) yield break;
        var shadow = fx.MakeMarker(false, new Color(0f, 0f, 0f, 0.45f), 0.2f, 2);
        var ring = fx.MakeMarker(true, Color.white, Radius, 2);
        shadow.transform.position = ring.transform.position = spot;
        for (float t = 0f; t < Fall; t += Time.deltaTime)
        {
            float k = t / Fall;
            shadow.transform.localScale = Vector3.one * Mathf.Lerp(0.3f, Radius * 2f, k * k);
            float rate = Mathf.Lerp(4f, 16f, k);
            ring.color = new Color(1f, 1f, 1f, Mathf.FloorToInt(t * rate) % 2 == 0 ? 0.8f : 0.25f);
            yield return null;
        }
        Destroy(shadow.gameObject);
        Destroy(ring.gameObject);
        fx.Explosion(spot, Radius, Color.white, 0.12f);
        if (player != null && Vector2.Distance(player.transform.position, spot) < Radius + 0.3f)
            player.TakeHit(PlayerHealth.MineHp, (Vector2)player.transform.position - spot);
    }

    private void OnDisable() => End();
}
