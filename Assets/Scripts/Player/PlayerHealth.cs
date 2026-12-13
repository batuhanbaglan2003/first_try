using System;
using UnityEngine;

// Oyuncunun canı (GDD 5): 3 kalp, hasar sonrası 0,8 sn dokunulmazlık ve yanıp sönme.
public class PlayerHealth : MonoBehaviour, IDamageable
{
    [SerializeField] private int maxHearts = 3;
    [SerializeField] private float invulnerableTime = 0.8f;
    [SerializeField] private float blinkInterval = 0.1f;

    public int Hearts { get; private set; }
    public int MaxHearts => maxHearts;

    // Kalp sayısı ya da en fazla kalp değişince (kalp barı için).
    public event Action HealthChanged;
    public bool IsDead => dead;

    // Can sıfırlanınca bir kez haber verir. Turu RunTracker bitirir.
    public event Action Died;

    private SpriteRenderer[] sprites;
    private Behaviour[] controls; // ölünce kapatılacak bileşenler
    private Rigidbody2D body;
    private float invulnerableTimer;
    private bool dead;
    private int enemyLayer;

    private void Awake()
    {
        Hearts = maxHearts;
        sprites = GetComponentsInChildren<SpriteRenderer>();
        controls = new Behaviour[] { GetComponent<PlayerController>(), GetComponent<WeaponController>() };
        body = GetComponent<Rigidbody2D>();
        enemyLayer = LayerMask.NameToLayer("Enemy");
    }

    private void Update()
    {
        if (invulnerableTimer <= 0f) return;

        invulnerableTimer -= Time.deltaTime;
        bool visible = invulnerableTimer <= 0f || Mathf.FloorToInt(invulnerableTimer / blinkInterval) % 2 == 0;
        SetVisible(visible);
    }

    // Düşmana değdiği sürece hasar dener. Dokunulmazlık bitince tekrar hasar alır.
    private void OnCollisionStay2D(Collision2D collision)
    {
        if (collision.gameObject.layer != enemyLayer) return;
        if (collision.gameObject.TryGetComponent(out Enemy enemy) && enemy.Data.contactDamage > 0)
            TakeDamage(enemy.Data.contactDamage, Vector2.zero);
    }

    // Can yükseltmesi (GDD 7.3). Tur başında çağrılır, can doldurulur.
    public void SetMaxHearts(int hearts)
    {
        maxHearts = hearts;
        Hearts = hearts;
        HealthChanged?.Invoke();
    }

    public void TakeDamage(float amount, Vector2 hitDirection)
    {
        if (dead || invulnerableTimer > 0f) return;

        Hearts = Mathf.Max(0, Hearts - Mathf.CeilToInt(amount));
        HealthChanged?.Invoke();
        CameraShake.Shake(0.25f, 0.2f);
        if (Hearts == 0)
        {
            Die();
            return;
        }
        invulnerableTimer = invulnerableTime;
        Sfx.Play(Sfx.Lib?.playerHurt);
    }

    private void Die()
    {
        dead = true;
        foreach (var c in controls) c.enabled = false;
        body.linearVelocity = Vector2.zero;
        SetVisible(false);
        Sfx.Play(Sfx.Lib?.playerDeath);
        CameraShake.Shake(0.4f, 0.35f);
        Died?.Invoke();
    }

    private void SetVisible(bool visible)
    {
        foreach (var s in sprites) s.enabled = visible;
    }
}
