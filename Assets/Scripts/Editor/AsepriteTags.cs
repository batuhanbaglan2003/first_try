using System.Collections.Generic;
using System.IO;
using System.Text;

// .aseprite dosyasındaki etiketleri (tag) okur: ad → (ilk kare, son kare).
// Unity'nin içe aktarıcısı etiketleri dışarı vermediği için dosya biçiminden doğrudan okunur (Tags chunk 0x2018).
public static class AsepriteTags
{
    public static Dictionary<string, (int from, int to)> Read(string path)
    {
        var tags = new Dictionary<string, (int, int)>();
        if (!File.Exists(path)) return tags;
        using var br = new BinaryReader(File.OpenRead(path));
        br.ReadUInt32();                    // dosya boyu
        if (br.ReadUInt16() != 0xA5E0) return tags;
        int frames = br.ReadUInt16();
        br.BaseStream.Position = 128;       // başlık
        for (int f = 0; f < frames; f++)
        {
            long frameStart = br.BaseStream.Position;
            uint frameBytes = br.ReadUInt32();
            br.ReadUInt16();                // sihirli sayı
            int oldChunks = br.ReadUInt16();
            br.ReadUInt16();                // süre
            br.ReadBytes(2);
            uint newChunks = br.ReadUInt32();
            long chunks = newChunks != 0 ? newChunks : oldChunks;
            for (long c = 0; c < chunks; c++)
            {
                long chunkStart = br.BaseStream.Position;
                uint size = br.ReadUInt32();
                int type = br.ReadUInt16();
                if (type == 0x2018)
                {
                    int n = br.ReadUInt16();
                    br.ReadBytes(8);
                    for (int t = 0; t < n; t++)
                    {
                        int from = br.ReadUInt16(), to = br.ReadUInt16();
                        br.ReadByte();      // yön
                        br.ReadUInt16();    // tekrar
                        br.ReadBytes(6);
                        br.ReadBytes(3);    // renk
                        br.ReadByte();
                        int len = br.ReadUInt16();
                        string name = Encoding.UTF8.GetString(br.ReadBytes(len));
                        tags[name] = (from, to);
                    }
                    return tags;
                }
                br.BaseStream.Position = chunkStart + size;
            }
            br.BaseStream.Position = frameStart + frameBytes;
        }
        return tags;
    }
}
