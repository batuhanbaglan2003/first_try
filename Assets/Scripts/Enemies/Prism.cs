using UnityEngine;

// Prizma: yavaşça oyuncuya yürür. Sadece kendi rengindeki renkli silahtan tam hasar alır,
// diğer her şeyden %20 (GDD 8). Üstünde dönen bir prizma parlar.
public class Prism : Enemy
{
    const float OtherDamage = 0.2f;

    private Transform spinner;

    protected override void OnSpawn()
    {
        if (spinner == null && ArenaFx.Instance != null)
        {
            spinner = new GameObject("Prism").transform;
            spinner.SetParent(transform, false);
            for (int i = 0; i < 2; i++)
            {
                var l = ArenaFx.Instance.MakeLine(Color.white, 0.12f, 6);
                l.transform.SetParent(spinner, false);
                l.transform.localScale = new Vector3(1.5f, 0.12f, 1f);
                l.transform.localRotation = Quaternion.Euler(0, 0, i * 90f);
            }
        }
    }

    protected override void Move()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
        body.linearVelocity = Steer(dir) * data.moveSpeed * SpeedMultiplier;
    }

    protected override void OnUpdate()
    {
        if (spinner == null) return;
        spinner.Rotate(0, 0, 180f * Time.deltaTime);
        Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.5f + 0.5f * Mathf.Sin(Time.time * 6f));
        foreach (var sr in spinner.GetComponentsInChildren<SpriteRenderer>()) sr.color = c;
    }

    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
        => colorBonus ? amount : amount * OtherDamage;
}
