// Odadaki portal: E ile arenaya geçilir (GDD 2, 12).
public class Portal : Interactable
{
    protected override void Interact()
    {
        Sfx.Play(Sfx.Lib?.portalEnter);
        SceneLoader.LoadArena();
    }
}
