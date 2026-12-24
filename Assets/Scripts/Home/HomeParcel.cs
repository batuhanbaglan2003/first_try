using System;
using UnityEngine;

// Açılışta E ile bir adımın yapıldığı yer: paketi al, bırak, aç, kaseti tak, TV'yi aç (HomeCargo). Yalnız kendi adımında tepki verir.
public class HomeParcel : Interactable
{
    [SerializeField] private Rect zone; // yerdeki alanı (dünya)
    [SerializeField] private int step;

    public event Action Used;
    public SpriteRenderer Picture { get; private set; }

    protected override void Awake()
    {
        base.Awake();
        Picture = GetComponent<SpriteRenderer>();
    }

    protected override Vector3 ClosestPoint(Vector3 from) => HomeToy.Closest(zone, from);
    protected override bool CanReach() => HomeCargo.Stage == step;
    protected override void Interact() => Used?.Invoke();
}
