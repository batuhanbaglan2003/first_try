using UnityEngine;
using UnityEngine.Rendering.Universal;

// Televizyon ışığı gibi hafifçe oynayan ışık
[RequireComponent(typeof(Light2D))]
public class LightFlicker : MonoBehaviour
{
    [SerializeField] private float amount = 0.3f, speed = 2.5f;

    private Light2D lamp;
    private float full;

    private void Awake()
    {
        lamp = GetComponent<Light2D>();
        full = lamp.intensity;
    }

    private void Update() => lamp.intensity = full * (1f - amount * Mathf.PerlinNoise(Time.time * speed, 0.5f));
}
