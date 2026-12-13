using UnityEngine;

// Odadaki silah masası: E ile masa ekranını açar (GDD 7).
public class WeaponTable : Interactable
{
    [SerializeField] private WeaponTreeUI treeUI;

    protected override void Interact() => treeUI.Open();
}
