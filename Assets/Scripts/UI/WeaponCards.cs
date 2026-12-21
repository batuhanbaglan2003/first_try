using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Sağ alttaki silah kartları (GDD 13): yelpaze şeklinde, seçili silah önde ve büyük,
// diğerleri yanlarda yarı saydam. Üstlerinde tuş numarası. Seçim değişince kayarak yer değiştirir.
// Renkli kartın kenarı silahın renginde, altında o rengin eldeki orb sayısı yazar. Orb'u biten kart grileşir.
// Seçili kartın içi silahın rengiyle dolup nabız gibi parlar, seçim değişince kart kısa bir an büyür (0.31).
public class WeaponCards : MonoBehaviour
{
    const float CardW = 26f, CardH = 34f;
    const float Spacing = 18f;   // yan kartların merkezden uzaklığı (5 kart sığsın)
    const float Tilt = 9f;       // yan kartların eğimi (derece)
    const float Drop = 3f;       // yan kartlar biraz aşağıda
    const float Smooth = 14f;

    class Card
    {
        public RectTransform rt;
        public CanvasGroup group;
        public int slotIndex;
        public Image bg;
        public Image glow; // seçiliyken içini dolduran renk
        public Image halo; // 0.69: seçiliyken kartın 3 piksel dışında nabız gibi atan çerçeve
        public TextMeshProUGUI ammo; // renkli silahta eldeki orb sayısı
        public int shownAmmo = -1;
        public bool shownEmpty;
    }

    static readonly Color EmptyTint = new Color(0.45f, 0.45f, 0.5f);

    private WeaponController weapons;
    private Sprite cardSprite;
    private RectTransform root;
    private readonly List<Card> cards = new List<Card>();
    private int orderedFor = -1;
    private int poppedFor = -1;
    private float pop; // seçim değişince kartın kısa büyümesi

    public void Build(RectTransform parent, WeaponController source, Sprite card)
    {
        weapons = source;
        cardSprite = card;
        // Yelpazenin ortası sağ kenardan içeride: seçili silah 1 iken sağdaki kartlar ekrandan taşmasın
        root = Ui.Rect(parent, "WeaponCards", new Vector2(1, 0), new Vector2(-118, 26), new Vector2(40, 60)); // 1 seçiliyken 5 kart sağa taşmasın
        CrtEffect.RegisterPanelItem(root, new Vector2(1f, 0.5f), new Vector2(-100f, 13f)); // 0.69: TV'li modda alt panelde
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
        if (cards.Count == weapons.Slots.Count && SameWeapons()) return;

        foreach (var c in cards) Destroy(c.rt.gameObject);
        cards.Clear();
        for (int i = 0; i < weapons.Slots.Count; i++) cards.Add(CreateCard(weapons.Slots[i], i));
        Place(instant: true);
    }

    private bool SameWeapons()
    {
        for (int i = 0; i < cards.Count; i++)
            if (cards[i].rt.name != "Card_" + weapons.Slots[cards[i].slotIndex].weaponIndex) return false;
        return true;
    }

    private Card CreateCard(WeaponController.Slot slot, int index)
    {
        var rt = Ui.Rect(root, "Card_" + slot.weaponIndex, new Vector2(0.5f, 0f), Vector2.zero, new Vector2(CardW, CardH));
        rt.pivot = new Vector2(0.5f, 0f);
        // 0.69: dış hale (kartın arkasında, 3 piksel taşar): seçili kart bir bakışta seçilsin
        // Kartın içini örtmesin diye içi boş: 4 ince kenar (2 piksel), hepsi aynı CanvasGroup'tan söner
        var haloRt = Ui.Stretch(rt, "Halo");
        haloRt.offsetMin = new Vector2(-1, -1); // 0.69b: kartın hemen dışında 1 piksel (4 piksel uzak ve kalın hâli çift çerçeve gibi duruyordu)
        haloRt.offsetMax = new Vector2(1, 1);
        var haloGroup = haloRt.gameObject.AddComponent<CanvasGroup>();
        haloGroup.alpha = 0f;
        Image halo = null;
        foreach (var (aMin, aMax, oMin, oMax) in new[] {
            (new Vector2(0, 1), new Vector2(1, 1), new Vector2(0, -1), Vector2.zero),   // üst
            (new Vector2(0, 0), new Vector2(1, 0), Vector2.zero, new Vector2(0, 1)),    // alt
            (new Vector2(0, 0), new Vector2(0, 1), Vector2.zero, new Vector2(1, 0)),    // sol
            (new Vector2(1, 0), new Vector2(1, 1), new Vector2(-1, 0), Vector2.zero) }) // sağ
        {
            var e = Ui.Stretch(haloRt, "Edge");
            e.anchorMin = aMin; e.anchorMax = aMax; e.offsetMin = oMin; e.offsetMax = oMax;
            var img = Ui.Image(e, null, Ui.White);
            img.raycastTarget = false;
            if (halo == null) halo = img; // rengi Place'te ilk kenardan diğerlerine kopyalanır
        }
        var bg = Ui.Image(rt, cardSprite, slot.weapon.DisplayColor);
        bg.type = Image.Type.Sliced;
        bg.pixelsPerUnitMultiplier = 100f / 16f; // sprite pikseli = arayüz pikseli (Canvas 100 birim/piksel, sprite 16 PPU)

        // Kartın içi: seçiliyken silahın renginde parlar (çerçevenin 2 piksel içinde)
        var glowRt = Ui.Stretch(rt, "Glow");
        glowRt.offsetMin = new Vector2(2, 2);
        glowRt.offsetMax = new Vector2(-2, -2);
        var glow = Ui.Image(glowRt, null, slot.weapon.DisplayColor);
        glow.raycastTarget = false;

        // İkon: silahın kendi ikonu varsa o, yoksa atış şeklini anlatan noktalar
        // 10x10 ikon kartta tam 2 kat (keskin kalsın)
        var iconArea = Ui.Rect(rt, "Icon", new Vector2(0.5f, 0.5f), Vector2.zero, slot.weapon.icon != null ? new Vector2(20, 20) : new Vector2(CardW - 6, CardH - 8));
        if (slot.weapon.icon != null) Ui.Image(iconArea, slot.weapon.icon, Ui.White).preserveAspect = true;
        else DrawPlaceholderIcon(iconArea, slot.weapon);

        var number = Ui.Text(Ui.Rect(rt, "Key", new Vector2(0.5f, 1f), new Vector2(0, 11), new Vector2(20, 10)),
            WeaponController.KeyOf(slot).ToString(), 9, TextAlignmentOptions.Center);
        number.fontStyle = FontStyles.Bold;

        TextMeshProUGUI ammo = null;
        if (slot.weapon.colored)
        {
            ammo = Ui.Text(Ui.Rect(rt, "Ammo", new Vector2(0.5f, 0f), new Vector2(0, -11), new Vector2(30, 10)),
                "", 9, TextAlignmentOptions.Center, slot.weapon.DisplayColor);
            ammo.textWrappingMode = TextWrappingModes.NoWrap;
        }

        return new Card { rt = rt, group = rt.gameObject.AddComponent<CanvasGroup>(), slotIndex = index, bg = bg, glow = glow, halo = halo, ammo = ammo };
    }

    // Yer tutucu ikon: Tek Atış 1 nokta, Üçlü 3 nokta yelpaze, Taramalı nokta dizisi, Sniper uzun çizgi, Bomba Atar büyük kare
    private static void DrawPlaceholderIcon(RectTransform area, WeaponData w)
    {
        void Dot(Vector2 pos, Vector2 size) =>
            Ui.Image(Ui.Rect(area, "Dot", new Vector2(0.5f, 0.5f), pos, size), null, Ui.White);

        if (w.explosionRadius > 0f) Dot(Vector2.zero, new Vector2(9, 9));
        else if (w.maxHits > 1) Dot(Vector2.zero, new Vector2(3, 18));
        else if (w.projectiles > 1)
            for (int i = 0; i < w.projectiles; i++) Dot(new Vector2((i - (w.projectiles - 1) / 2f) * 5f, Mathf.Abs(i - 1) * -3f + 3f), new Vector2(3, 3));
        else if (w.randomSpread > 0f)
            for (int i = 0; i < 4; i++) Dot(new Vector2(0, -9 + i * 6), new Vector2(3, 3));
        else Dot(Vector2.zero, new Vector2(4, 4));
    }

    private void Update()
    {
        Place(instant: false);
        RefreshAmmo();
    }

    // Renkli kartın altındaki orb sayısı, orb'u bitince kart gri
    private void RefreshAmmo()
    {
        var run = RunTracker.Current;
        foreach (var c in cards)
        {
            if (c.ammo == null || c.slotIndex >= weapons.Slots.Count) continue;
            var slot = weapons.Slots[c.slotIndex];
            int n = run != null ? run.Get(slot.weapon.color) : 0;
            bool empty = !weapons.HasAmmo(slot);
            if (n == c.shownAmmo && empty == c.shownEmpty) continue;
            c.shownAmmo = n;
            c.shownEmpty = empty;
            c.ammo.text = run != null && !run.Arcade ? n.ToString() : ""; // arcade'de sınırsız
            c.bg.color = empty ? EmptyTint : slot.weapon.DisplayColor;
            c.ammo.color = empty ? EmptyTint : slot.weapon.DisplayColor;
        }
    }

    private void Place(bool instant)
    {
        float t = instant ? 1f : 1f - Mathf.Exp(-Smooth * Time.unscaledDeltaTime);
        int current = weapons.CurrentIndex;
        if (current != poppedFor)
        {
            if (poppedFor >= 0 && !instant) pop = 0.25f;
            poppedFor = current;
        }
        pop = Mathf.Max(0f, pop - Time.unscaledDeltaTime);
        float pulse = 0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 5f);

        foreach (var c in cards)
        {
            int k = c.slotIndex - current;            // seçiliye göre sırası
            bool selected = k == 0;
            // 0.69b: ilk deneme (1,35 / 0,75 / 0,3) seçili kartı kaba, diğerlerini okunmaz yaptı; ölçülü hâli
            Vector2 pos = new Vector2(k * Spacing, selected ? 6f : -Mathf.Abs(k) * Drop);
            float angle = selected ? 0f : -k * Tilt;
            float scale = selected ? 1.2f : 0.85f;
            float alpha = selected ? 1f : 0.5f;

            c.rt.anchoredPosition = Vector2.Lerp(c.rt.anchoredPosition, pos, t);
            c.rt.localRotation = Quaternion.Slerp(c.rt.localRotation, Quaternion.Euler(0, 0, angle), t);
            c.rt.localScale = Vector3.Lerp(c.rt.localScale, Vector3.one * scale, t);
            c.group.alpha = Mathf.Lerp(c.group.alpha, alpha, t);
            if (selected && pop > 0f) c.rt.localScale = Vector3.one * scale * (1f + pop * 0.8f);

            // İç parlama: seçili ve mermisi olan kartta nabız gibi; diğerlerinde sönük
            bool lit = selected && !c.shownEmpty;
            Color gc = c.bg.color;
            gc.a = lit ? 0.3f + 0.3f * pulse + pop : 0f; // 0.69b: ikon okunsun diye 0,3-0,6
            c.glow.color = Color.Lerp(c.glow.color, gc, instant ? 1f : 1f - Mathf.Exp(-20f * Time.unscaledDeltaTime));
            // 0.69: dış hale: silah renginden beyaza nabız; seçim değişince bir an tam beyaz parlar
            Color hc = Color.white; // 0.69b: ince beyaz çizgi, nabızla parlar
            var haloGroup = c.halo.transform.parent.GetComponent<CanvasGroup>();
            haloGroup.alpha = selected ? Mathf.Min(1f, 0.45f + 0.55f * pulse + pop * 4f) : 0f;
            foreach (Transform edge in c.halo.transform.parent)
                if (edge.TryGetComponent(out Image ei)) ei.color = hc;
        }

        // Seçili kart en önde, uzaktakiler en arkada (sadece seçim değişince)
        if (current == orderedFor && !instant) return;
        orderedFor = current;
        cards.Sort((a, b) => Mathf.Abs(b.slotIndex - current).CompareTo(Mathf.Abs(a.slotIndex - current)));
        for (int i = 0; i < cards.Count; i++) cards[i].rt.SetSiblingIndex(i);
    }
}
