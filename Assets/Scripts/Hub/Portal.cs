// Odadaki portal: E ile arenaya geçilir (GDD 2, 12).
public class Portal : Interactable
{
    protected override void Interact() => SceneLoader.LoadArena();
}
