using System.Collections.Generic;
using UnityEngine.EventSystems;
using UnityEngine.UI;

// 0.71: arayüz tüp camının içinde büküldüğü için imlecin altında görünen düğme, tuvalde biraz başka yerdedir.
// Tıklama, görünen yerin bükülmeden önceki karşılığında aranır (CrtEffect takar).
public class TubeRaycaster : GraphicRaycaster
{
    public override void Raycast(PointerEventData eventData, List<RaycastResult> results)
    {
        var seen = eventData.position;
        eventData.position = CrtEffect.CorrectScreenPoint(seen);
        base.Raycast(eventData, results);
        eventData.position = seen;
    }
}
