using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Sağ alttaki silah kartları (GDD 13): yelpaze şeklinde, seçili silah önde ve büyük,
// diğerleri yanlarda yarı saydam. Üstlerinde tuş numarası. Seçim değişince kayarak yer değiştirir.
public class WeaponCards : MonoBehaviour
{
    const float CardW = 26f, CardH = 34f;
    const float Spacing = 22f;   // yan kartların merkezden uzaklığı
    const float Tilt = 14f;      // yan kartların eğimi (derece)
    const float Drop = 5f;       // yan kartlar biraz aşağıda
    const float Smooth = 14f;

    class Card
    {
        public RectTransform rt;
        public CanvasGroup group;
        public int slotIndex;
    }

    private WeaponController weapons;
    private Sprite cardSprite;
    private RectTransform root;
    private readonly List<Card> cards = new List<Card>();
    private int orderedFor = -1;

    public void Build(RectTransform parent, WeaponController source, Sprite card)
    {
        weapons = source;
        cardSprite = card;
        // Yelpazenin ortası sağ kenardan içeride: seçili silah 1 iken sağdaki kartlar ekrandan taşmasın
        root = Ui.Rect(parent, "WeaponCards", new Vector2(1, 0), new Vector2(-70, 10), new Vector2(40, 60));
        weapons.WeaponsChanged += Rebuild;
        Rebuild();
    }

    private void OnDestroy()
    {
        if (weapons != null) weapons.WeaponsChanged -= Rebuild;
    }

    private void Rebuild()
    {
        // Silah listesi değişmediyse kartlar yerinde kalır, sadece hedef konumlar değişir.
        if (cards.Count == weapons.Slots.Count) return;

        foreach (var c in cards) Destroy(c.rt.gameObject);
        cards.Clear();
        for (int i = 0; i < weapons.Slots.Count; i++) cards.Add(CreateCard(weapons.Slots[i], i));
        Place(instant: true);
    }

    private Card CreateCard(WeaponController.Slot slot, int index)
    {
        var rt = Ui.Rect(root, "Card" + (slot.treeIndex + 1), new Vector2(0.5f, 0f), Vector2.zero, new Vector2(CardW, CardH));
        rt.pivot = new Vector2(0.5f, 0f);
        var bg = Ui.Image(rt, cardSprite, Color.white);
        bg.type = Image.Type.Sliced;
        bg.pixelsPerUnitMultiplier = 100f / 16f; // sprite pikseli = arayüz pikseli (Canvas 100 birim/piksel, sprite 16 PPU)

        // İkon: silahın kendi ikonu varsa o, yoksa atış şeklini anlatan noktalar
        var iconArea = Ui.Rect(rt, "Icon", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(CardW - 6, CardH - 8));
        if (slot.weapon.icon != null) Ui.Image(iconArea, slot.weapon.icon, Ui.White).preserveAspect = true;
        else DrawPlaceholderIcon(iconArea, slot.weapon);

        var number = Ui.Text(Ui.Rect(rt, "Key", new Vector2(0.5f, 1f), new Vector2(0, 11), new Vector2(20, 10)),
            (slot.treeIndex + 1).ToString(), 9, TextAlignmentOptions.Center);
        number.fontStyle = FontStyles.Bold;

        return new Card { rt = rt, group = rt.gameObject.AddComponent<CanvasGroup>(), slotIndex = index };
    }

    // Yer tutucu ikon: Tek Atış 1 nokta, Üçlü 3 nokta yelpaze, Taramalı nokta dizisi, Sniper uzun çizgi
    private static void DrawPlaceholderIcon(RectTransform area, WeaponData w)
    {
        void Dot(Vector2 pos, Vector2 size) =>
            Ui.Image(Ui.Rect(area, "Dot", new Vector2(0.5f, 0.5f), pos, size), null, Ui.White);

        if (w.maxHits > 1) Dot(Vector2.zero, new Vector2(3, 18));
        else if (w.projectiles > 1)
            for (int i = 0; i < w.projectiles; i++) Dot(new Vector2((i - (w.projectiles - 1) / 2f) * 5f, Mathf.Abs(i - 1) * -3f + 3f), new Vector2(3, 3));
        else if (w.randomSpread > 0f)
            for (int i = 0; i < 4; i++) Dot(new Vector2(0, -9 + i * 6), new Vector2(3, 3));
        else Dot(Vector2.zero, new Vector2(4, 4));
    }

    private void Update() => Place(instant: false);

    private void Place(bool instant)
    {
        float t = instant ? 1f : 1f - Mathf.Exp(-Smooth * Time.unscaledDeltaTime);
        int current = weapons.CurrentIndex;

        foreach (var c in cards)
        {
            int k = c.slotIndex - current;            // seçiliye göre sırası
            bool selected = k == 0;
            Vector2 pos = new Vector2(k * Spacing, selected ? 4f : -Mathf.Abs(k) * Drop);
            float angle = -k * Tilt;
            float scale = selected ? 1.15f : 0.85f;
            float alpha = selected ? 1f : 0.45f;

            c.rt.anchoredPosition = Vector2.Lerp(c.rt.anchoredPosition, pos, t);
            c.rt.localRotation = Quaternion.Slerp(c.rt.localRotation, Quaternion.Euler(0, 0, angle), t);
            c.rt.localScale = Vector3.Lerp(c.rt.localScale, Vector3.one * scale, t);
            c.group.alpha = Mathf.Lerp(c.group.alpha, alpha, t);
        }

        // Seçili kart en önde, uzaktakiler en arkada (sadece seçim değişince)
        if (current == orderedFor && !instant) return;
        orderedFor = current;
        cards.Sort((a, b) => Mathf.Abs(b.slotIndex - current).CompareTo(Mathf.Abs(a.slotIndex - current)));
        for (int i = 0; i < cards.Count; i++) cards[i].rt.SetSiblingIndex(i);
    }
}
