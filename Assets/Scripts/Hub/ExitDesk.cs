using UnityEngine;

// Odanın solundaki çıkış masası: E ile oyunu kaydedip çıkış ekranını açar (GDD 12).
public class ExitDesk : Interactable
{
    [SerializeField] private ExitScreen screen;

    protected override void Interact() => screen.Open();

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, Loc.T("E: kaydet ve çık", "E: save and quit"));
        else HubHud.ClearHint(this);
    }
}
