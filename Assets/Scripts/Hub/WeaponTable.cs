using UnityEngine;

// Odadaki silah ağacı masası: E ile ağaç ekranını açar (GDD 7).
public class WeaponTable : Interactable
{
    [SerializeField] private WeaponTreeUI treeUI;

    protected override void Interact() => treeUI.Open();
}
