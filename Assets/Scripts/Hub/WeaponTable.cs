using UnityEngine;

// Odadaki silah standı: E ile silah standı ekranını açar (GDD 7.1, 12).
public class WeaponTable : Interactable
{
    [SerializeField] private WeaponTreeUI treeUI;

    protected override void Interact() => treeUI.Open();
}
