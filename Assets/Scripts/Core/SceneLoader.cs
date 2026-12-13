using UnityEngine.SceneManagement;

// Sahne isimleri tek yerde dursun diye.
public static class SceneLoader
{
    public const string Hub = "Hub";
    public const string Arena = "Arena";

    public static void LoadHub() => SceneManager.LoadScene(Hub);
    public static void LoadArena() => SceneManager.LoadScene(Arena);
}
