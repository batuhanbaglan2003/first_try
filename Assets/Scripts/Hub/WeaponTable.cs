using UnityEngine;

// Odadaki silah standı: E ile silah standı ekranını açar (GDD 7.1, 12).
public class WeaponTable : Interactable
{
    [SerializeField] private WeaponTreeUI treeUI;

    protected override void Interact() => treeUI.Open();

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, Loc.T("E: Silahlar", "E: Weapons"));
        else HubHud.ClearHint(this);
    }
}
