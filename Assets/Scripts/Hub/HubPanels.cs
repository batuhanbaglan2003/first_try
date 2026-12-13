// Odada bir stand ekranı açık mı (açıkken odadaki nesneler tepki vermez, yazılar gizlenir).
public static class HubPanels
{
    public static bool AnyOpen => WeaponTreeUI.IsOpen || UpgradeStandUI.IsOpen || ExitScreen.IsOpen;
}
