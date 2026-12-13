// Oyun duraklatılmış mı? Duraklatma menüsü ayarlar, girdi okuyan scriptler bakar.
// Time.timeScale = 0 fiziği durdurur ama Update çalışmaya devam eder, o yüzden bu bayrak gerekiyor.
public static class GamePause
{
    public static bool IsPaused { get; set; }
}
