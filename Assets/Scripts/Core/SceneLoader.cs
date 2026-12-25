using UnityEngine.SceneManagement;

// Sahne isimleri tek yerde dursun diye.
public static class SceneLoader
{
    public const string Menu = "Menu"; // oyun burada açılır (MainMenu)
    public const string Arena = "Arena";
    public const string Boss = "Boss";
    public const string HomeNight = "HomeNight"; // öbür boyutun evi: oyun burada açılır, turlardan sonra buraya dönülür

    public const string Home = "Home"; // gerçek ev: açılış (HomeCargo) ve son sahne (HomeEnding) burada geçer

    public static void LoadMenu() => SceneManager.LoadScene(Menu);
    public static void LoadRealHome() => SceneManager.LoadScene(Home);
    public static void LoadHome()
    {
        GameState.Instance.EndMission(); // eve dönünce renk görevi biter
        SceneManager.LoadScene(HomeNight);
    }
    public static void LoadArena() => SceneManager.LoadScene(Arena);
    public static void LoadBoss() => SceneManager.LoadScene(Boss);
}
