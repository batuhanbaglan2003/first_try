using System.Collections;
using UnityEngine;
using static TalkLine;

// Boss'ların savaştaki sözleri (docs/SENARYO.md 16): başının üstündeki küçük balon, savaş durmaz.
// Renk boss'u: giriş, canı azaldıkça iki söz, öfke; oyuncu düşerse ve yenilince birer söz. Yeniden denemede girişi değişir.
// Çekirdek her renkte yenilen bir boss'un sesine bürünür, sonunda kendi sesi kalır. BossArena ekler ve başlatır.
public class BossSpeech : MonoBehaviour
{
    private const int Core = 4, ToldCloud = 28; // kayıttaki bit: Bulut'un araya girişi bir kez
    private const float Announce = 2.2f;        // ortadaki büyük yazı bitsin
    private const float OwnVoice = 0.5f;

    private FinalBoss boss;
    private GuideTalk voice, cloud;
    private int id;

    private struct Script { public TalkLine intro, retry, first, second, rage, won, lost; }

    private Script Lines => id switch
    {
        0 => new Script
        {
            intro = P("Zil çaldı.", "There's the bell."), retry = P("Kalktın demek.", "So you got up."),
            first = P("Bağırsanıza! Neden bağırmıyorsunuz?", "Cheer! Why aren't you cheering?"), second = P("Ben hiç yere düşmedim.", "I've never hit the floor."),
            rage = P("Daha bitmedi! Son raunt!", "It's not over! Final round!").Shaking(),
            won = P("Kalk. ...Kalksana.", "Get up. ...Come on, get up."), lost = P("...Say. Ona kadar say.", "...Count. Count to ten."),
        },
        1 => new Script
        {
            intro = P("Geç kaldın. Taşları ben dizdim.", "You're late. I set up the board myself."), retry = P("Taşlar yerinde. Seni bekledim.", "The pieces are set. I waited."),
            first = P("O kare benim.", "That square is mine."), second = P("Şahı koruyacaktım. Şah nerede?", "I was supposed to protect the king. Where is he?"),
            rage = P("Piyonlar! Hâlâ orada mısınız?", "Pawns! Are you still there?").Shaking(),
            won = P("Bir el daha. Lütfen.", "One more game. Please."), lost = P("Sonunda... biri bitirdi.", "Finally... someone finished it."),
        },
        2 => new Script
        {
            intro = P("Çekil! Duramam!", "Move! I can't stop!"), retry = P("Bir tur daha dönmüşüm.", "I went around again."),
            first = P("Kaçıncı tur bu?", "What lap is this?"), second = P("Çizgiyi gördün mü? Buralarda olmalı.", "Have you seen the line? It has to be here somewhere."),
            rage = P("Daha hızlı! Daha hızlı gidersem biter!", "Faster! If I go faster, it'll end!").Shaking(),
            won = P("Dur... Hayır, duramıyorum!", "Wait... No, I can't stop!"), lost = P("Motor... sustu.", "The engine... it's quiet."),
        },
        3 => new Script
        {
            intro = P("Üstüme basmaya geldin.", "You came to step on me."), retry = P("Herkes geri gelir. Ezmeye.", "They all come back. To stomp."),
            first = P("Bu sefer ben zıplıyorum.", "My turn to jump."), second = P("Hep ilk ben. Hep birinci bölümde.", "Always me first. Always the first level."),
            rage = P("Gülme bana!", "Don't laugh at me!").Shaking(),
            won = P("Nasılmış?", "How does it feel?"), lost = P("...Sen basmadın.", "...You didn't step on me."),
        },
        _ => new Script
        {
            intro = P("Hoş geldin! Kaseti beğendin mi?", "Welcome! Did you like the tape?"),
            retry = GameState.Instance.BossLosses[Core] switch
            {
                0 or 1 => P("Geri geldin! Biliyordum.", "You came back! I knew it."),
                2 => P("Geçen sefer de sola kaçmıştın.", "You dodged left last time, too."),
                _ => P("Bıkmadın. İyi. Ben de bıkmam.", "Still not tired. Good. I never get tired."),
            },
            won = P("Yatağını topladım. Yine gel.", "I made your bed. Come back soon."), lost = P("Bitmek... böyle bir şeymiş.", "So this is... what an ending is.").Slowly(),
        },
    };

    // Renk değiştikçe söylediği (EnemyColor sırası)
    private static TalkLine Mask(int color) => color switch
    {
        0 => P("Duyuyor musun? Kimse senin için bağırmıyor.", "Hear that? No one's cheering for you."),
        1 => P("Sıra sende. Hep sende olacak.", "Your move. It will always be your move."),
        2 => P("Eve mi koşuyorsun? Burası yuvarlak.", "Running home? It's a circle in here."),
        _ => P("Baştan başlayalım mı? Ben hep baştan başlarım.", "Shall we start over? I always start over."),
    };

    private static TalkLine Finale(int step) => step switch
    {
        1 => P("Olmadı. Baştan alalım.", "That's not right. Let's start over."),
        2 => P("Hoş geldin!", "Welcome!"),
        3 => P("Neden dönmüyor?", "Why won't it rewind?"),
        _ => P("Bitirirsen kimse kalmaz.", "If you finish it, no one stays.").Slowly(),
    };

    // who: 0-3 renk boss'u (EnemyColor), 4 Çekirdek. cloudTalk: Bulut'un kutusu
    public void Begin(FinalBoss speaker, int who, GuideTalk cloudTalk, Transform player)
    {
        boss = speaker;
        id = who;
        cloud = cloudTalk;
        float top = 1.5f;
        foreach (var r in boss.GetComponentsInChildren<SpriteRenderer>())
            if (r.enabled) top = Mathf.Max(top, r.bounds.max.y - boss.transform.position.y);
        voice = cloud.Twin("BossTalk", boss.transform, player, Mathf.Min(top, 3.2f));
        voice.Boss = id;
        StartCoroutine(id == Core ? CoreFight() : Fight());
    }

    private void Say(TalkLine line, int sound)
    {
        var lib = Sfx.Lib;
        voice.Voice = lib == null ? null : sound switch { 0 => lib.talkBrawler, 1 => lib.talkQueen, 2 => lib.talkRacer, 3 => lib.talkShroom, _ => lib.talkCore };
        voice.BossColor = boss is BossCore { Colorless: true } ? new Color32(0xD8, 0xDC, 0xE4, 0xFF) : (Color32)boss.ColorType.ToColor(); // Çekirdek'te o anki renk
        voice.ShowBalloon(line);
    }

    private bool Retried => GameState.Instance.BossLosses[id] > 0 || (id == Core && GameState.Instance.Rematch);

    private IEnumerator Fight()
    {
        var s = Lines;
        yield return new WaitForSeconds(0.4f);
        Say(Retried ? s.retry : s.intro, id);
        yield return Below(0, 0.85f, 0.65f, s.first, id);
        yield return Below(0, 0.65f, 0.5f, s.second, id);
        yield return Below(0, 0.5f, 0f, s.rage, id, cut: true);
    }

    private IEnumerator CoreFight()
    {
        var s = Lines;
        yield return new WaitForSeconds(Announce);
        Say(Retried ? s.retry : s.intro, Core);
        if (!Retried)
        {
            yield return Quiet();
            Say(P("Senin için seçtim. Evini bile hazırladım.", "I picked it just for you. I even got your house ready."), Core);
        }
        yield return Below(0, 0.7f, 0f, Mask(0), 0);
        for (int p = 1; p < 4; p++)
        {
            while (boss.Phase < p) yield return null;
            if (boss.Phase != p) continue; // savaş ileriki bir renkten başladı
            yield return new WaitForSeconds(Announce);
            if (boss.Phase != p) continue;
            Say(Mask(p), p);
            if (p == 2) yield return CloudSteps(p);
        }
        yield return Below(3, OwnVoice, 0.01f, P("Dur. ...Dur. Oyun daha bitmedi.", "Stop. ...Stop. The game isn't over."), Core);
    }

    // Geri sarma ve son aşama: başlayınca savaşın kalan sözleri susar, sahne ilerledikçe (BossCore.Story) bunlar söylenir
    private bool ending;

    private void Update()
    {
        if (ending || boss is not BossCore core || core.Story == 0) return;
        ending = true;
        StopAllCoroutines();
        StartCoroutine(CoreEnding(core));
    }

    private IEnumerator CoreEnding(BossCore core)
    {
        for (int step = 1; step <= 4; step++)
        {
            while (core.Story < step) yield return null;
            if (core.Story == step) Say(Finale(step), Core);
        }
    }

    // Çekirdek Bulut'a eski numarasıyla seslenir (yalnız ilk seferde)
    private IEnumerator CloudSteps(int phase)
    {
        if (GameState.Instance.HasTold(ToldCloud)) yield break;
        yield return Quiet();
        if (boss.Phase != phase) yield break;
        GameState.Instance.MarkTold(ToldCloud);
        Say(P("4812. Sen hâlâ burada mısın?", "4812. You're still here?"), Core);
        yield return Quiet();
        cloud.ShowTip(P("Adım Bulut.", "My name is Cloud.", Mood.Angry), 2.5f);
    }

    private IEnumerator Quiet()
    {
        while (voice.BalloonOpen) yield return null;
        yield return new WaitForSeconds(0.4f);
    }

    // O aşamada canı "from"un altına inince söyler; o arada "to"nun altına da indiyse atlar. cut: süren sözü keser
    private IEnumerator Below(int phase, float from, float to, TalkLine line, int sound, bool cut = false)
    {
        while (boss.Phase == phase && (boss.HealthRatio >= from || (!cut && voice.BalloonOpen))) yield return null;
        if (boss.Phase == phase && boss.HealthRatio >= to) Say(line, sound);
    }

    // Oyuncu düştü
    public void Won()
    {
        StopAllCoroutines();
        var line = Lines.won;
        GameState.Instance.BossLosses[id]++;
        cloud.Hide();
        Say(line, id);
    }

    // Boss yenildi: son sözü bitene kadar bekletir
    public IEnumerator Lost()
    {
        StopAllCoroutines();
        GameState.Instance.BossLosses[id] = 0;
        cloud.Hide();
        Say(Lines.lost, id);
        while (voice.Typing) yield return null;
        yield return new WaitForSeconds(1.2f);
        voice.Hide();
    }
}
