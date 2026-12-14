using UnityEngine;

// Odadaki gelişim standı: E ile Can, Hız, Çekim, Atılma ve Kalkan ekranını açar (GDD 7.3, 12).
public class UpgradeStand : Interactable
{
    [SerializeField] private UpgradeStandUI ui;

    protected override void Interact() => ui.Open();

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, Loc.T("E: Gelişim", "E: Upgrades"));
        else HubHud.ClearHint(this);
    }
}
