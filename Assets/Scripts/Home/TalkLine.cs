// Konuşmanın bir cümlesi: pilot ya da çocuk, yüz ifadesiyle (docs/SENARYO.md)
public readonly struct TalkLine
{
    // Yüz karelerinin sırası (yuzler.py)
    public enum Mood { Calm, Scared, Sad, Angry, Smile, Away }

    public readonly bool Kid, Shakes, Slow;
    public readonly string Text;
    public readonly Mood Face;

    private TalkLine(bool kid, string text, Mood face, bool shakes = false, bool slow = false)
    {
        Kid = kid;
        Text = text;
        Face = face;
        Shakes = shakes;
        Slow = slow;
    }

    public static TalkLine P(string tr, string en, Mood face = Mood.Calm) => new TalkLine(false, Loc.T(tr, en), face);
    public static TalkLine K(string tr, string en, Mood face = Mood.Calm) => new TalkLine(true, Loc.T(tr, en), face);
    public static implicit operator TalkLine(string pilot) => new TalkLine(false, pilot, Mood.Calm);

    public TalkLine Shaking() => new TalkLine(Kid, Text, Face, true, Slow); // yazısı titrer
    public TalkLine Slowly() => new TalkLine(Kid, Text, Face, Shakes, true);
}
