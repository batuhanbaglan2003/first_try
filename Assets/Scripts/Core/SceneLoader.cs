using UnityEngine.SceneManagement;

// Sahne isimleri tek yerde dursun diye.
public static class SceneLoader
{
    public const string Hub = "Hub";
    public const string Arena = "Arena";
    public const string Boss = "Boss";

    public const string HomeNight = "HomeNight";

    // 5d denemesi: oyuna gece odasından girildiyse turdan sonra da oraya dönülür (eski Hub kalkana kadar)
    private static bool nightHome;

    [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetHome() => nightHome = false;

    public static void EnterNightHome() => nightHome = true;
    public static void LoadHub()
    {
        GameState.Instance.EndMission(); // eve dönünce renk görevi biter
        SceneManager.LoadScene(nightHome ? HomeNight : Hub);
    }
    public static void LoadHomeNight() => SceneManager.LoadScene(HomeNight);
    public static void LoadArena() => SceneManager.LoadScene(Arena);
    public static void LoadBoss() => SceneManager.LoadScene(Boss);
}
