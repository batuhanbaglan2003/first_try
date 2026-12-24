using System.Collections;
using UnityEngine;

// Son sahnenin başı (SENARYO 12), öbür boyutun koridoru: dış kapı açık, içeri akşam ışığı düşer. Çocuk eşikte dönüp Bulut'a bakar,
// Bulut içeride kalır. Kimse konuşmaz. Çocuk ışığa çıkar, sahne gerçek evde sürer (HomeEnding).
[DefaultExecutionOrder(200)] // rehber ve ev kurulduktan sonra
public class HomeFarewell : MonoBehaviour
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private HomeHouse house;
    [SerializeField] private GuideWalker pilot;
    [SerializeField] private GameObject door; // açık kapı ve ışıkları
    [SerializeField] private Vector2 threshold, pilotSpot, look, outside;

    private void Start()
    {
        door.SetActive(HomeEnding.Playing);
        if (HomeEnding.Playing) StartCoroutine(Play());
    }

    private void Update()
    {
        if (HomeEnding.Playing) pilot.Stand(0);
    }

    private IEnumerator Play()
    {
        house.Enter(HallRoom, threshold);
        pilot.PlaceAt(HallRoom, pilotSpot);
        pilot.Renderer.enabled = true;
        child.Face(HomeChild.Up);
        cam.Look(look, 0.01f);
        ScreenFade.To(HomeEnding.Sunlight, 0f, 1.8f);
        yield return HomeEnding.Wait(2.6f);
        child.Face(HomeChild.Side);
        yield return HomeEnding.Wait(2.4f);
        child.Face(HomeChild.Down);
        yield return HomeEnding.Wait(1.4f);
        child.Face(HomeChild.Up);
        yield return HomeEnding.Wait(0.7f);
        child.GetComponent<Collider2D>().enabled = false; // kapının önü duvardır
        child.Script = Vector2.up * 0.3f;
        ScreenFade.To(HomeEnding.Sunlight, 1f, 1.3f);
        while (child.transform.position.y < outside.y) yield return null;
        child.Script = Vector2.zero;
        yield return HomeEnding.Wait(1.2f);
        SceneLoader.LoadRealHome();
    }

    private const int HallRoom = 1;
}
