# Oyunun müzikleri (özgün besteler). Notalar burada yazılır, FamiStudio eski konsol sesiyle çalıp dosyaya döker.
# Çalıştır: PYTHONUTF8=1 python Tools/ses/muzik.py
# Çıktı: docs/mockups/ses/muzik/<ad>.fms.txt (FamiStudio'da açılır), <ad>.mp3, dinle sayfası; --wav verilirse <ad>.wav (dikişsiz döngü)
# Ortak ezgi: 3-2-5-1 (do majörde mi-re-sol-do). Evde yavaş, arenada ara bölümde, her boss'ta kendi tonunda geri döner.
# Oyuna girenler ayrıca Assets/Audio/Music/*.ogg olur (aşağıda OYUN).
# Melodi yazımı: "A4.3 C5.3 r.2" = nota.uzunluk (onaltılık), r = sus. Her ölçü 16 onaltılık, ölçüler | ile ayrılır.
import array, math, os, re, shutil, subprocess, sys, tempfile, wave
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(KOK, 'docs', 'mockups', 'ses', 'muzik')
FS = os.environ.get('FAMISTUDIO', os.path.expanduser('~/Desktop/FamiStudio-4.5.5/program/FamiStudio.exe'))
N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
AK = {'': (0, 4, 7), 'm': (0, 3, 7), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), '7': (0, 4, 7, 10), 'sus': (0, 5, 7)}

def num(s): m = re.match(r'([A-G]#?)(\d)$', s); return int(m[2]) * 12 + N.index(m[1])
def nam(n): return N[n % 12] + str(n // 12)
def chord(s): m = re.match(r'([A-G]#?)(.*)$', s); return N.index(m[1]), AK[m[2]]

ENV = lambda t, v, loop=None: f'\t\tEnvelope Type="{t}" Length="{len(v)}"' + (f' Loop="{loop}"' if loop is not None else '') + f' Values="{",".join(map(str, v))}"\n'
def inst(name, vol, duty=None, arp=None, vrc=False, loop=None, saw=False):
    s = f'\tInstrument Name="{name}"' + (' Expansion="VRC6"' if vrc else '') + (' Vrc6SawMasterVolume="Half"' if saw else '') + '\n'
    s += ENV('Volume', vol, loop)
    if arp: s += ENV('Arpeggio', arp)
    if duty is not None: s += ENV('DutyCycle', [duty])
    return s
INST = (inst('Lead', [13, 15, 14, 13, 12, 12, 11, 11, 10, 10, 9], 2) + inst('LeadInce', [12, 14, 13, 12, 11, 10, 10, 9, 9, 8], 1)
        + inst('Yumusak', [5, 7, 8, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4], 2) + inst('Arp', [10, 8, 6, 5, 4, 3, 2, 1, 0], 3, vrc=True)
        + inst('ArpUzun', [6, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0], 5, vrc=True) + inst('Dolgu', [3, 4, 5, 6, 6, 6, 5, 5], 6, vrc=True)
        + inst('Bas', [15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 4, 2, 0], vrc=True, saw=True) + inst('BasYumusak', [15])
        + inst('Piyano', [15, 13, 12, 11, 10, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 0], 1) + inst('Can', [14, 12, 11, 10, 9, 9, 8, 8, 7, 7, 6, 6, 6, 5, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0], 2)
        + inst('Kisa', [14, 13, 10, 7, 4, 2, 1, 0], 2) + inst('Boru', [8, 11, 13, 14, 14, 13, 13, 12, 12, 11], 2) + inst('Vurus', [10, 9, 7, 5, 3, 1, 0], 6, vrc=True)
        + inst('Davul', [15, 15, 15, 15, 15, 0], arp=[14, 9, 5, 1, -2, -4])
        + inst('Trampet', [11, 9, 7, 5, 4, 3, 2, 1, 0], 0) + inst('Zil', [5, 3, 1, 0], 0) + inst('ZilAcik', [6, 5, 4, 3, 3, 2, 2, 1, 1, 0], 0) + inst('Tik', [7, 4, 2, 0], 0))

def melody(text, bars, L=16):
    out, bs = [], [b.strip() for b in text.split('|') if b.strip()]
    assert len(bs) == bars, f'{len(bs)} ölçü, {bars} olmalı'
    for i, b in enumerate(bs):
        t = i * L
        for w in b.split():
            n, l = w.rsplit('.', 1); l = int(l)
            if n != 'r': out.append((t, l, num(n)))
            t += l
        assert t == (i + 1) * L, f'{i + 1}. ölçü {t - i * L}: {b}'
    return out

class Song:
    def __init__(s, ad, hiz, chords, mel, L=16, beat=4):
        s.ad, s.h, s.L, s.beat, s.ch = ad, hiz, L, beat, chords.split(); s.bars = len(s.ch); s.mel = melody(mel, s.bars, L); s.c = {}; s.miks = {}
    def add(s, ch, t, l, n, ins, vol=15, **kw): s.c.setdefault(ch, {})[int(round(t * s.h))] = (max(1, int(l * s.h)), n, ins, vol, kw)
    def lead(s, ins='Lead', vol=13, echo=6, delay=3, vib=True, oct=0):
        for t, l, n in s.mel:
            kw = dict(VibratoSpeed=6, VibratoDepth=2) if vib and l >= 6 else dict(VibratoSpeed=0, VibratoDepth=0)
            s.add('Square1', t, l * .92, n + 12 * oct, ins, vol, **kw)
            if echo: s.add('Square2', (t + delay) % (s.bars * s.L), l * .85, n + 12 * oct, ins, echo)
    def arp(s, ch, ins, vol, order, octv, step=1, bars=None):
        for b in bars or range(s.bars):
            r, iv = chord(s.ch[b]); notes = [r + i for i in iv] + [r + 12 + iv[0], r + 12 + iv[1]]
            for k in range(0, s.L, step): s.add(ch, b * s.L + k, step * .95, octv * 12 + notes[order[(k // step) % len(order)] % len(notes)], ins, vol)
    def bass(s, pat, octv, bars=None, saw=11, tri=True):
        """pat: 16 karakter; 0 kök, 5 beşli, 8 oktav, 3 küçük üçlü, 4 dörtlü, 6 tritone, 7 küçük yedili, - uzat, . sus"""
        for b in bars or range(s.bars):
            r, _ = chord(s.ch[b]); p = pat[b % len(pat)] if isinstance(pat, list) else pat; base = octv * 12 + r + (12 if r < 3 else 0)
            for k, x in enumerate(p):
                if x in '-.': continue
                l = 1
                while k + l < s.L and p[k + l] == '-': l += 1
                n = base + {'0': 0, '1': 1, '2': 2, '3': 3, '4': 5, '6': 6, '5': 7, '7': 10, '8': 12}[x]
                if saw: s.add('VRC6Saw', b * s.L + k, l * .9, n, 'Bas', saw)
                if tri: s.add('Triangle', b * s.L + k, l * .9, n + 12 * (tri is not True and tri or 0), 'BasYumusak')
    def drums(s, kick, snare, hat, bars=None, sv=12, hv=10):
        for b in bars or range(s.bars):
            for k in range(s.L):
                t = b * s.L + k
                if hat[k] in 'xo': s.add('Noise', t, .9, num('A#4') if hat[k] == 'x' else num('A4'), 'Zil' if hat[k] == 'x' else 'ZilAcik', hv)
                if snare[k] == 'x': s.add('Noise', t, 1.8, num('F4'), 'Trampet', sv)
                if kick[k] == 'x':
                    s.add('Triangle', t, .9, num('C2'), 'Davul')
                    if snare[k] != 'x': s.add('Noise', t, .5, num('D4'), 'Tik', 9)
    def text(s):
        # FamiStudio'nun oktavı bizim yazdığımızdan bir yukarıda (ölçüldü): notalar bir oktav aşağı yazılır
        o = f'Project Version="4.5.5" TempoMode="FamiStudio" Name="{s.ad}" Author="Dort Tup" Expansions="VRC6"\n' + INST
        o += f'\tSong Name="{s.ad}" Length="{s.bars}" LoopPoint="0" PatternLength="{s.L}" BeatLength="{s.beat}" NoteLength="{s.h}" Groove="{s.h}" GroovePaddingMode="Middle"\n'
        for ch in ('Square1', 'Square2', 'Triangle', 'Noise', 'DPCM', 'VRC6Square1', 'VRC6Square2', 'VRC6Saw'):
            o += f'\t\tChannel Type="{ch}"\n'; ev = s.c.get(ch, {}); ts, pl, seen, inst = sorted(ev), s.L * s.h, {}, ''
            for b in range(s.bars):
                body = ''
                for t in ts:
                    if not b * pl <= t < (b + 1) * pl: continue
                    l, n, i, v, kw = ev[t]; nx = min([x for x in ts if x > t] or [s.bars * pl]); l = min(l, nx - t)
                    body += f'\t\t\t\tNote Time="{t - b * pl}" Value="{nam(n if ch == 'Noise' else n - 12)}" Duration="{l}" Instrument="{i}" Volume="{v}"' + ''.join(f' {a}="{x}"' for a, x in kw.items()) + '\n'
                if not body: continue
                if body not in seen: seen[body] = f'{ch}-{len(seen) + 1}'; o += f'\t\t\tPattern Name="{seen[body]}"\n{body}'
                inst += f'\t\t\tPatternInstance Time="{b}" Pattern="{seen[body]}"\n'
            o += inst
        return o
    def check(s):
        """Kulak yerine kural: uzun ya da vuruştaki melodi notaları akora oturuyor mu?"""
        ok = tot = 0; bad = []
        for t, l, n in s.mel:
            r, iv = chord(s.ch[t // s.L]); tones = {(r + i) % 12 for i in iv}
            if t % s.beat == 0 or l >= 4:
                tot += l; ok += l * (n % 12 in tones)
                if l >= 4 and any((n - x) % 12 in (1, 6) for x in tones) and n % 12 not in tones: bad.append(f'ö{t // s.L + 1}:{nam(n)}/{s.ch[t // s.L]}')
        return f'akora oturma %{100 * ok / tot:.0f}, sert çakışma: {" ".join(bad) or "yok"}'

def run(*a): 
    r = subprocess.run([FS, *a], capture_output=True, text=True, timeout=90, env={**os.environ, 'DOTNET_ROLL_FORWARD': 'Major'})
    if r.returncode or 'rror' in r.stdout + r.stderr: print(r.returncode, (r.stdout + r.stderr)[-600:])

# Miks: kanalların birbirine göre gücü (melodi = 1) ve sağ-sol yeri (-1 sol, 1 sağ)
KANAL = {'Square1': (1.0, 0), 'Square2': (.42, .55), 'Triangle': (.62, 0), 'Noise': (.34, .1), 'VRC6Square1': (.40, -.5), 'VRC6Square2': (.28, .4), 'VRC6Saw': (.50, -.05)}

def read(p):
    w = wave.open(p, 'rb'); c, sr = w.getnchannels(), w.getframerate(); a = array.array('h', w.readframes(w.getnframes())); w.close()
    return a[::c], sr

def mp3(p, a, sr, kbps=128):
    """FamiStudio'nun kendi mp3 kodlayıcısı"""
    import ctypes
    f = ctypes.WinDLL(os.path.join(os.path.dirname(FS), 'ShineMp3.dll')).ShineMp3Encode
    size = len(a) * 2; out = ctypes.create_string_buffer(size); src = (ctypes.c_short * len(a)).from_buffer(a)
    n = f(sr, 2, len(a), src, kbps, size, out)
    assert n > 0, 'mp3 olmadı'
    open(p, 'wb').write(out.raw[:n])

def ogg(p, a, sr, kbps=160):
    """Oyun dosyası: Vorbis, örnek sayısı birebir korunur, döngüde boşluk olmaz"""
    import ctypes
    f = ctypes.WinDLL(os.path.join(os.path.dirname(FS), 'Vorbis.dll')).VorbisOggEncode
    size = len(a) * 2; out = ctypes.create_string_buffer(size); src = (ctypes.c_short * len(a)).from_buffer(a)
    n = f(sr, 2, len(a), src, kbps, size, out)
    assert n > 0, 'ogg olmadı'
    open(p, 'wb').write(out.raw[:n])

# Oyuna giren müzikler: beste -> SoundLibrary alanı (Assets/Audio/Music/<alan>.ogg). Arena 1 seçildi (25 Aralık 2026)
OYUN = {'ev_ortak_yumusak': 'homeMusic', 'arena_4': 'Arena/1_gece', 'a_santral': 'Arena/2_santral', 'a_dans': 'Arena/3_dans', 'arena_3_2': 'Arena/4_kosu', # sakinden serte (AudioManager.NextArenaMusic)
        'a_yurek_1': 'Arena/5_yurek', 'a_arena1_g': 'Arena/6_arena1', 'a_mizrak_1': 'Arena/7_mizrak', 'a_kac': 'Arena/8_kac',
        'boss_dev_2': 'bossBrawlerMusic',
        'boss_yarisci_2': 'bossRacerMusic', 'boss_mantar_2': 'bossShroomMusic', 'boss_vezir_2': 'bossQueenMusic', 'boss_cekirdek_ortak': 'bossCoreMusic'}

def export(s):
    p = os.path.join(OUT, s.ad); open(p + '.fms.txt', 'w', encoding='utf-8', newline='\n').write(s.text())
    # Kanallar ayrı alınır. Dikişsiz döngü: iki tur çaldırılıp ikinci tur kesilir, sondaki yankı başa bağlanır
    tmp = tempfile.mkdtemp(); run(p + '.fms.txt', 'wav-export', os.path.join(tmp, 'k.wav'), '-wav-export-loop:2', '-wav-export-separate-channels')
    files = {ch: os.path.join(tmp, f) for f in os.listdir(tmp) for ch in KANAL if re.sub(r'[^A-Za-z0-9]', '', f).lower().endswith(ch.lower() + 'wav') and not (ch in ('Square1', 'Square2') and 'vrc6' in f.lower())}
    if len(files) < len(KANAL): print('kanal dosyaları:', os.listdir(tmp))
    L = R = None; lead = 0; info = []
    for ch, (g, pan) in KANAL.items():
        a, sr = read(files[ch]); per = round(s.bars * s.L * s.h / 60.0988 * sr); st = min(per, len(a) - per); a = a[st:st + per]
        if ch == 'Square1': s.ham = a[:sr]
        rms = (sum(x * x for x in a[::7]) / len(a[::7])) ** .5
        if ch == 'Square1': lead = rms
        if rms < 1: continue
        k = s.miks.get(ch, g) * lead / rms / lead * 3000; gl, gr = k * min(1, 1 - pan * .7), k * min(1, 1 + pan * .7)
        L = [x * gl for x in a] if L is None else [y + x * gl for y, x in zip(L, a)]
        R = [x * gr for x in a] if R is None else [y + x * gr for y, x in zip(R, a)]
    shutil.rmtree(tmp)
    pk = max(max(L), -min(L), max(R), -min(R)); rms = (sum(x * x for x in L[::7]) / len(L[::7])) ** .5; g = min(.89 * 32767 / pk, s.rms * 32767 / rms)
    if getattr(s, 'tepe', False) and g < s.rms * 32767 / rms: # kesik çalgılı müzik kısık kalmasın: sivri tepeler yumuşakça bastırılır
        g = s.rms * 32767 / rms; T, C = .55 * 32767, .34 * 32767; f = lambda x: x if -T < x * g < T else math.copysign(T + C * math.tanh((abs(x * g) - T) / C), x) / g
        L, R = [f(x) for x in L], [f(x) for x in R]; pk = max(max(L), -min(L), max(R), -min(R))
    a = array.array('h', bytes(4 * len(L))); a[::2] = array.array('h', [int(x * g) for x in L]); a[1::2] = array.array('h', [int(x * g) for x in R])
    if '--wav' in sys.argv:
      with wave.open(p + '.wav', 'wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes(a.tobytes())
    mp3(p + '.mp3', a, sr)
    if s.ad in OYUN: # giriş ayrı dosya: oyunda bir kez çalar, sonra yalnız gövde döner (AudioManager)
        d = os.path.join(KOK, 'Assets', 'Audio', 'Music'); n = 2 * round(getattr(s, 'giris', 0) * s.L * s.h / 60.0988 * sr); yaz = [(OYUN[s.ad], a[n:])]
        if n: yaz.append(('Giris/' + os.path.basename(OYUN[s.ad]), a[:n]))
        for ad, x in yaz: y = os.path.join(d, ad + '.ogg'); os.makedirs(os.path.dirname(y), exist_ok=True); ogg(y, x, sr)
    # ilk melodi notası doğru perdede mi?
    t, l, n = s.mel[0]; x = s.ham[int((t * s.h / 60 + .06) * sr):][:int(.12 * sr)]
    guc = lambda f: abs(sum(v * complex(math.cos(2 * math.pi * f * i / sr), math.sin(2 * math.pi * f * i / sr)) for i, v in enumerate(x)))
    bul = max(range(24, 96), key=lambda q: guc(16.3516 * 2 ** (q / 12))) if len(x) > 1000 else None
    return (f'{s.ad}: {per / sr:.1f} sn, {3600 / s.h / s.beat:.0f} vuruş/dk, tepe {pk * g / 32767:.2f}, rms {rms * g / 32767:.3f}, dikiş {abs(a[0] - a[-2]) / 32767:.3f}, '
            f'ilk nota {nam(n)} -> {nam(bul) if bul else "?"}; {s.check()}')

def arena_a():
    s = Song('arena_1', 6, 'Am Am F G Am Am F E  Am Am F G Am Am F E  F G Em Am Dm F E E  Am F C G Am F G E', '''
      A4.3 C5.3 E5.2 D5.3 C5.3 B4.2 | A4.3 C5.3 A4.2 E4.8 | F4.3 A4.3 C5.2 B4.3 A4.3 C5.2 | B4.3 D5.3 G5.2 F5.2 E5.2 D5.4
    | E5.3 E5.3 D5.2 C5.3 D5.3 E5.2 | A5.6 G5.2 E5.8 | F5.3 E5.3 C5.2 A4.3 C5.3 D5.2 | B4.6 G#4.2 E4.4 r.4
    | A4.3 C5.3 E5.2 D5.3 C5.3 B4.2 | A4.3 C5.3 A4.2 E4.8 | F4.3 A4.3 C5.2 B4.3 A4.3 C5.2 | B4.3 D5.3 G5.2 F5.2 E5.2 D5.4
    | E5.3 E5.3 D5.2 C5.3 D5.3 E5.2 | A5.6 G5.2 E5.8 | F5.3 G5.3 A5.2 G5.3 F5.3 C5.2 | E5.6 B4.2 G#4.4 B4.4
    | A5.4 C6.4 B5.2 A5.2 F5.4 | B5.6 G5.2 D5.8 | G5.4 B5.4 A5.2 G5.2 E5.4 | E5.2 A5.2 C6.4 B5.2 A5.2 E5.4
    | F5.4 A5.4 G5.2 F5.2 D5.4 | C5.2 F5.2 A5.4 G5.2 F5.2 C5.4 | E5.3 G#5.3 B5.2 A5.3 G#5.3 E5.2 | G#5.4 B5.4 E5.8
    | C5.6 B4.6 E5.4 | A4.12 C5.4 | G4.6 C5.6 E5.4 | D5.12 B4.4 | C5.6 E5.6 A5.4 | F5.12 E5.4 | D5.6 G5.6 B5.4 | G#5.8 E5.4 r.4''')
    s.rms = .15; tum, ara = list(range(24)), list(range(24, 32))
    s.lead(); s.arp('VRC6Square1', 'Arp', 8, (0, 1, 2, 3, 2, 1), 4, bars=tum); s.arp('VRC6Square1', 'ArpUzun', 9, (0, 1, 2, 3, 4, 3, 2, 1), 4, 2, ara)
    s.arp('VRC6Square2', 'Dolgu', 5, (1,), 3, 16)
    s.bass(['0.080.080.080.08', '0.080.080.080558'], 2, tum); s.bass('0---0---0-0-8---', 2, ara)
    s.drums('x.....x.x.......', '....x.......x...', 'x.x.x.x.x.x.x.o.', tum); s.drums('x.......x.......', '................', '..x...x...x...x.', ara[:6], hv=8); s.drums('x...x...x...x...', '....x...x.x.xxxx', 'x.x.x.x.x.x.x.x.', ara[6:], sv=10)
    return s

def arena_b():
    s = Song('arena_2', 7, 'Dm Dm A# C Dm Dm A# A  Dm Dm A# C Dm Dm A# A  Gm Dm A# F Gm Dm A A  Dm A# F C', '''
      r.2 D5.2 F5.2 D5.2 A5.4 G5.2 F5.2 | r.2 D5.2 F5.2 G5.2 F5.4 D5.4 | r.2 D5.2 F5.2 D5.2 A#5.4 A5.2 F5.2 | G5.6 E5.2 C5.8
    | r.2 D5.2 F5.2 D5.2 A5.4 G5.2 F5.2 | r.2 A5.2 C6.2 A5.2 D6.4 A5.4 | A#5.4 A5.2 F5.2 D5.4 F5.4 | E5.6 C#5.2 A4.8
    | r.2 D5.2 F5.2 D5.2 A5.4 G5.2 F5.2 | r.2 D5.2 F5.2 G5.2 F5.4 D5.4 | r.2 D5.2 F5.2 D5.2 A#5.4 A5.2 F5.2 | G5.6 E5.2 C5.8
    | r.2 D5.2 F5.2 D5.2 A5.4 G5.2 F5.2 | r.2 A5.2 C6.2 A5.2 D6.4 A5.4 | A#5.4 D6.4 C6.2 A#5.2 F5.4 | A5.6 E5.2 C#5.4 E5.4
    | A#5.8 A5.2 G5.2 D5.4 | A5.8 F5.4 D5.4 | A#5.6 A5.2 F5.4 D5.4 | C5.4 F5.4 A5.8
    | A#5.4 G5.4 D6.8 | A5.4 F5.4 D6.4 A5.4 | C#6.6 A5.2 E5.8 | A5.4 E5.4 C#5.8
    | D5.16 | r.4 F5.4 A#5.8 | A5.8 F5.4 C5.4 | E5.8 G5.4 r.4''')
    s.rms = .15; tum, ara = list(range(24)), list(range(24, 28))
    s.lead('LeadInce', 13, 6, 3); s.arp('VRC6Square1', 'Arp', 7, (0, 2, 3, 2, 4, 3, 2, 1), 4); s.arp('VRC6Square2', 'Dolgu', 6, (1,), 3, 16)
    s.bass(['0.00.0800.00.850'], 2, tum); s.bass('0-------0---8---', 2, ara)
    s.drums('x...x...x...x...', '....x.......x...', '..o...o...o...o.', tum); s.drums('x.......x.......', '............x...', 'x...x...x...x...', ara, hv=8)
    return s

def dev():
    s = Song('boss_dev', 8, 'Gm Gm D# D Gm Gm D# D  Gm F D# D Gm F D# D  Cm Gm D# A# Cm Gm A D  Gm D# F D', '''
      G4.2 r.2 G4.2 A#4.2 D5.4 C5.2 A#4.2 | G4.2 r.2 G4.2 A#4.2 C5.2 A#4.2 G4.4 | D#5.2 r.2 D#5.2 D5.2 A#4.4 G4.4 | F#4.4 A4.4 D5.8
    | G4.2 r.2 G4.2 A#4.2 D5.4 C5.2 A#4.2 | G4.2 r.2 G4.2 A#4.2 D5.2 F5.2 G5.4 | D#5.4 G5.4 F5.2 D#5.2 A#4.4 | D5.6 C5.2 A4.4 F#4.4
    | G5.6 F5.2 D5.8 | F5.6 D#5.2 C5.8 | D#5.4 F5.4 G5.4 A#5.4 | A5.6 F#5.2 D5.8 | G5.6 A#5.2 D6.8 | C6.6 A5.2 F5.8 | A#5.4 G5.4 D#5.4 G5.4 | F#5.4 A5.4 D6.8
    | D#5.4 r.2 D#5.2 G5.4 C6.4 | A#5.8 G5.4 D5.4 | G5.4 r.2 G5.2 A#5.4 D#6.4 | D6.8 A#5.4 F5.4 | D#5.4 r.2 D#5.2 G5.4 C6.4 | A#5.8 G5.4 A#5.4 | A5.4 C#6.4 E6.8 | D6.4 A5.4 F#5.8
    | A#5.3 A5.3 D6.2 G5.8 | G5.3 F5.3 A#5.2 D#5.8 | A5.3 G5.3 C6.2 F5.8 | F#5.4 A5.4 D5.4 r.4''')
    s.rms = .16; bas, ana = list(range(8)), list(range(8, 28))
    s.lead('Lead', 13, 5, 3); s.arp('VRC6Square1', 'Arp', 8, (0, 1, 2, 1), 4, 2, bas); s.arp('VRC6Square1', 'Arp', 8, (0, 2, 1, 2, 3, 2, 1, 2), 4, 1, ana); s.arp('VRC6Square2', 'Dolgu', 6, (2,), 3, 16)
    s.bass('0-.00-.00-5-8-5-', 2); s.drums('x.....x.x.....x.', '....x.......x...', 'x...x...x...x...', bas); s.drums('x..x..x.x..x..x.', '....x.......x...', 'x.x.x.x.x.x.x.o.', ana)
    return s

def yarisci():
    s = Song('boss_yarisci', 5, 'D D G A D D G A  Bm G D A Bm G E A  G A F#m Bm G A D D  D C G A D C G A', '''
      D5.2 F#5.2 A5.4 r.2 A5.2 B5.2 A5.2 | F#5.6 D5.2 A4.8 | G5.2 B5.2 D6.4 r.2 D6.2 B5.2 G5.2 | A5.6 E5.2 C#5.8
    | D5.2 F#5.2 A5.4 r.2 A5.2 B5.2 C#6.2 | D6.6 A5.2 F#5.8 | G5.2 B5.2 D6.4 B5.4 G5.4 | A5.4 C#6.4 E6.8
    | D6.6 C#6.2 B5.8 | B5.6 A5.2 G5.8 | F#5.4 A5.4 D6.4 A5.4 | E5.12 C#5.4 | D6.6 C#6.2 B5.8 | B5.4 G5.4 D5.8 | E5.4 G#5.4 B5.8 | A5.4 C#6.4 E6.8
    | B5.3 A5.3 D6.2 G5.8 | C#6.3 B5.3 E6.2 A5.8 | A5.3 G#5.3 C#6.2 F#5.8 | D6.3 C#6.3 F#6.2 B5.8 | B5.4 D6.4 G5.8 | A5.4 C#6.4 E5.8 | D5.2 F#5.2 A5.4 D6.8 | r.16
    | D5.4 A5.4 F#5.8 | E5.4 G5.4 C6.8 | B5.4 G5.4 D5.8 | C#5.4 E5.4 A5.8 | D5.4 A5.4 D6.8 | C6.4 G5.4 E5.8 | B5.4 D6.4 G5.8 | A5.4 E5.4 C#5.4 r.4''')
    s.rms = .155; s.lead('LeadInce', 13, 5, 2); s.arp('VRC6Square1', 'Arp', 8, (0, 1, 2, 3), 4); s.arp('VRC6Square2', 'Dolgu', 5, (1,), 3, 16)
    s.bass(['0.000.000.000.88', '0.000.000.005058'], 2); s.drums('x...x...x...x...', '....x.......x...', 'x.xxx.xxx.xxx.xx', sv=11, hv=8)
    return s

def mantar():
    s = Song('boss_mantar', 10, 'F F A# C F F A# C  Dm A# F C Dm A# G C  F A# F C', '''
      C5.2 C5.1 F5.2 A5.1 G5.2 F5.1 C5.3 | r.3 F5.2 A5.1 C6.3 A5.3 | A#5.2 A#5.1 F5.2 D5.1 A#4.3 D5.3 | E5.2 G5.1 C6.2 G5.1 E5.6
    | C5.2 C5.1 F5.2 A5.1 G5.2 F5.1 C5.3 | r.3 F5.2 A5.1 C6.2 D6.1 C6.3 | A#5.2 D6.1 F5.2 A#5.1 D5.6 | C5.2 E5.1 G5.2 E5.1 C5.6
    | D5.3 F5.3 A5.6 | A#5.2 A5.1 F5.3 D5.6 | C5.3 F5.3 A5.6 | G5.2 E5.1 C5.3 G5.6 | D5.3 F5.3 A5.6 | A#5.2 D6.1 A#5.3 F5.6 | G5.3 B5.3 D6.6 | C6.3 G5.3 E5.6
    | A5.2 G5.1 C6.3 F5.6 | D5.2 C5.1 F5.3 A#4.6 | A5.2 G5.1 C6.3 F5.6 | E5.3 G5.3 C5.3 r.3''', 12, 3)
    s.rms = .15; s.lead('Lead', 13, 5, 3, vib=False); s.arp('VRC6Square1', 'Arp', 8, (0, 1, 2, 3, 2, 1), 4); s.arp('VRC6Square2', 'Arp', 7, (2, 1), 3, 3)
    s.bass(['0..5..8..5..', '0..5..8.85.5'], 2); s.drums('x.....x.....', '...x.....x..', 'x.xx.xx.xx.x', hv=8)
    return s

def vezir():
    s = Song('boss_vezir', 7, 'Dm Dm Gm A Dm Dm A# A  Dm C A# A Gm Dm A Dm  F C Gm Dm A# F A A  Dm C A# A Gm A Dm A', '''
      A5.4 D5.4 F5.4 | E5.2 F5.2 D5.8 | A#5.4 G5.4 D5.4 | C#5.4 E5.4 A4.4 | A5.4 D5.4 F5.4 | G5.2 A5.2 F5.8 | D6.4 A#5.4 F5.4 | E5.8 C#5.4
    | D5.2 E5.2 F5.2 G5.2 A5.4 | G5.8 E5.4 | F5.2 G5.2 A#5.2 A5.2 F5.4 | E5.8 A5.4 | A#5.4 G5.4 A#5.4 | A5.4 F5.4 D5.4 | C#5.4 E5.4 G5.4 | D5.8 r.4
    | A5.8 C6.4 | G5.8 E5.4 | A#5.8 D6.4 | A5.8 F5.4 | D5.4 F5.4 A#5.4 | A5.4 F5.4 C5.4 | C#5.4 E5.4 A5.4 | G5.4 E5.4 C#5.4
    | F5.3 E5.3 A5.2 D5.4 | E5.3 D5.3 G5.2 C5.4 | D5.3 C5.3 F5.2 A#4.4 | C#5.4 E5.4 A5.4 | G5.4 A#5.4 D6.4 | C#6.4 A5.4 E5.4 | D6.8 A5.4 | A5.4 C#5.4 E5.4''', 12)
    s.rms = .15; s.lead('LeadInce', 13, 5, 4); s.arp('VRC6Square1', 'Arp', 8, (0, 1, 2, 3, 2, 1), 4); s.arp('VRC6Square2', 'Dolgu', 5, (1,), 3, 12)
    s.bass('0---8-5-8-5-', 2); s.drums('x...........', '....x...x...', 'x.x.x.x.x.xx', sv=9, hv=8)
    return s

def cekirdek():
    s = Song('boss_cekirdek', 5, 'Em Em C D Em Em C B  Em Em C D Em Em C B  Am Em C G Am Em F#7 B  Em C G D Em C B B', '''
      E5.2 r.2 E5.2 G5.2 F#5.2 E5.2 D5.2 B4.2 | E5.2 r.2 E5.2 G5.2 A5.2 G5.2 F#5.2 D5.2 | E5.2 r.2 C5.2 E5.2 G5.4 E5.4 | F#5.2 r.2 D5.2 F#5.2 A5.4 F#5.4
    | E5.2 r.2 E5.2 G5.2 F#5.2 E5.2 D5.2 B4.2 | E5.2 G5.2 B5.4 A5.2 G5.2 E5.4 | C6.4 B5.2 G5.2 E5.4 G5.4 | F#5.4 D#5.4 B4.8
    | E5.2 r.2 E5.2 G5.2 F#5.2 E5.2 D5.2 B4.2 | E5.2 r.2 E5.2 G5.2 A5.2 G5.2 F#5.2 D5.2 | E5.2 r.2 C5.2 E5.2 G5.4 E5.4 | F#5.2 r.2 D5.2 F#5.2 A5.4 F#5.4
    | E5.2 r.2 E5.2 G5.2 F#5.2 E5.2 D5.2 B4.2 | E5.2 G5.2 B5.4 E6.4 B5.4 | C6.4 B5.2 G5.2 E5.4 G5.4 | F#5.4 B5.4 D#6.8
    | E6.6 D6.2 C6.4 A5.4 | B5.6 A5.2 G5.4 E5.4 | C6.6 B5.2 G5.4 E5.4 | D5.4 G5.4 B5.8
    | C6.6 B5.2 A5.4 E5.4 | G5.6 F#5.2 E5.4 B4.4 | F#5.4 A#5.4 C#6.8 | B5.4 F#5.4 D#5.8
    | G5.3 F#5.3 B5.2 E5.8 | G5.3 F#5.3 B5.2 E5.8 | B5.3 A5.3 D6.2 G5.8 | F#5.3 E5.3 A5.2 D5.8 | G5.6 F#5.6 B5.4 | E6.12 C6.4 | F#5.4 B5.4 D#6.4 B5.4 | F#5.2 F#5.2 D#5.2 D#5.2 B4.4 r.4''')
    s.rms = .16; tum, ara = list(range(24)), list(range(24, 32))
    s.lead('Lead', 13, 5, 2); s.arp('VRC6Square1', 'Arp', 8, (0, 1, 2, 1), 4); s.arp('VRC6Square2', 'Dolgu', 6, (2,), 3, 16)
    s.bass(['0000800080005080'], 2, tum); s.bass('0-0-0-0-8-0-0-0-', 2, ara)
    s.drums('x.x...x.x.x...x.', '....x.......x...', 'x.x.x.x.x.x.x.x.', tum); s.drums('x...x...x...x...', '............x...', '..x...x...x...x.', ara[:6]); s.drums('x...x...x...x...', 'x.x.x.x.xxxxxxxx', '................', ara[6:], sv=9)
    return s

def ev():
    s = Song('ev', 10, 'Cmaj7 Am7 Fmaj7 G Cmaj7 Am7 Fmaj7 G  Am7 Em7 Fmaj7 C Dm7 Am7 Fmaj7 G', '''
      E5.6 D5.6 G5.4 | C5.12 r.4 | A4.4 C5.4 F5.4 E5.4 | D5.12 r.4 | E5.6 D5.6 G5.4 | A5.6 G5.2 E5.8 | r.4 C5.4 A4.6 C5.2 | B4.8 r.8
    | C5.4 E5.4 A5.8 | G5.6 E5.2 B4.8 | A4.4 C5.4 F5.6 E5.2 | E5.8 r.8 | D5.4 F5.4 A5.8 | G5.6 E5.2 C5.8 | A4.6 C5.2 E5.8 | D5.12 r.4''')
    s.rms = .085; s.miks = {'Triangle': .5, 'Square2': .4, 'VRC6Square1': .5}
    s.lead('Yumusak', 12, 5, 4); s.arp('VRC6Square1', 'ArpUzun', 7, (0, 2, 3, 1, 4, 3, 2, 1), 4, 2)
    s.bass('0-------5---8---', 2, saw=0, tri=1)
    return s

# ---- Ev için yeni seçenekler (26 Aralık 2026): eskisi çiftlik oyunu gibi duruyordu. Üçü de minör, seyrek ve gece havasında
def ev_arena():
    """Arena ezgisinin evdeki sakin hâli"""
    s = Song('ev_1_arena', 9, 'Am Am F G Am Am F E  C G Am Em F C Dm E  Am F C G Am F Dm E', '''
      A4.6 C5.6 E5.4 | C5.6 B4.2 A4.8 | A4.6 C5.6 F5.4 | D5.8 B4.4 r.4 | A4.6 C5.6 E5.4 | A5.6 G5.2 E5.8 | F5.6 E5.2 C5.8 | B4.8 G#4.4 r.4
    | E5.6 D5.6 G5.4 | D5.8 B4.4 D5.4 | C5.6 E5.6 A5.4 | G5.12 r.4 | A5.6 G5.2 F5.4 C5.4 | E5.6 G5.6 E5.4 | F5.4 A5.4 D5.8 | E5.4 G#5.4 B5.8
    | r.4 A5.4 E5.4 C5.4 | r.4 A5.4 F5.4 C5.4 | r.4 G5.4 E5.4 C5.4 | r.4 G5.4 D5.4 B4.4 | r.4 A5.4 C6.4 A5.4 | A5.8 F5.4 C5.4 | D5.4 F5.4 A5.8 | G#5.8 E5.4 r.4''')
    s.rms = .085; s.miks = {'Noise': .16, 'VRC6Saw': .32}; ana, ara = list(range(16)), list(range(16, 24))
    s.lead('Yumusak', 13, 5, 3); s.arp('VRC6Square1', 'ArpUzun', 8, (0, 1, 2, 3, 4, 3, 2, 1), 4, 2)
    s.bass('0.....0.8...5...', 2, ana, saw=8); s.bass('0-------8-------', 2, ara, saw=0)
    s.drums('x.........x.....', '........x.......', '..x...x...x...x.', ana, sv=7, hv=6); s.drums('................', '................', '....x.......x...', ara, hv=5)
    return s

def ev_ortak(calgi='Yumusak'):
    """Oyunun ortak ezgisi (3-2-5-1: do si mi la) evde, yavaş; bas, arpej ve davul şimdiki ev müziğininki"""
    s = ev_arena(); s.ad = 'ev_ortak_' + calgi.lower()
    s.mel = melody('''C5.6 B4.2 E5.8 | A4.12 r.4 | C5.6 B4.2 F5.8 | D5.12 r.4 | C5.6 B4.2 E5.8 | A4.6 B4.2 C5.8 | F5.6 E5.2 C5.8 | B4.12 r.4
      | E5.6 D5.2 C5.8 | D5.6 C5.2 B4.8 | C5.6 B4.2 E5.8 | B4.12 r.4 | A5.6 G5.2 F5.8 | G5.6 F5.2 E5.8 | F5.6 E5.2 D5.8 | E5.6 D5.2 B4.4 r.4
      | C5.4 B4.4 E5.4 A4.4 | r.8 A4.4 C5.4 | E5.4 D5.4 G5.4 C5.4 | r.8 D5.4 G5.4 | C5.4 B4.4 E5.4 A4.4 | A5.8 F5.4 C5.4 | D5.4 F5.4 A5.8 | G#5.8 E5.4 r.4''', s.bars)
    del s.c['Square1'], s.c['Square2']; s.lead(calgi, 13, 5, 3)
    return s

def ev_gece():
    """Gece ritmi: tıkırdayan bas, soru-cevap melodi"""
    s = Song('ev_2_gece', 8, 'Em Em C D Em Em C B  G D Am Em C G Am B  Em C G D Am Em B B', '''
      r.4 E5.2 G5.2 B5.6 A5.2 | G5.6 F#5.2 E5.8 | r.4 E5.2 G5.2 C6.6 B5.2 | A5.6 G5.2 F#5.8 | r.4 E5.2 G5.2 B5.6 A5.2 | G5.4 B5.4 E5.8 | C5.4 E5.4 G5.6 F#5.2 | F#5.8 D#5.4 r.4
    | B5.6 A5.6 D6.4 | A5.8 F#5.4 D5.4 | C6.6 B5.2 A5.4 E5.4 | G5.12 r.4 | G5.4 E5.4 C5.4 E5.4 | D5.6 G5.6 B5.4 | A5.4 C6.4 B5.2 A5.2 E5.4 | F#5.4 D#5.4 B4.8
    | B4.12 r.4 | G4.4 C5.4 E5.8 | D5.6 B4.6 G4.4 | A4.12 r.4 | C5.4 E5.4 A5.8 | G5.6 E5.2 B4.8 | D#5.4 F#5.4 B5.8 | A5.4 F#5.4 D#5.4 r.4''')
    s.rms = .085; s.miks = {'Noise': .18, 'VRC6Saw': .42}; ana, ara = list(range(16)), list(range(16, 24))
    s.lead('Yumusak', 13, 5, 3); s.arp('VRC6Square1', 'Arp', 7, (0, 2, 1, 3, 2, 1, 3, 2), 4, 2, ana); s.arp('VRC6Square1', 'ArpUzun', 8, (0, 1, 2, 3), 4, 4, ara)
    s.bass(['0..0..8...0.5...', '0..0..8...0.8.5.'], 2, ana, saw=9); s.bass('0-------5-------', 2, ara, saw=0)
    s.drums('x.....x...x.....', '....x.......x...', 'x.x.x.x.x.x.x.x.', ana, sv=7, hv=5)
    return s

def ev_gizem():
    """Üç vuruşlu, müzik kutusu gibi: hüzünlü ve biraz gizemli, davul yok"""
    s = Song('ev_3_gizem', 10, 'Am F C E Am F Dm E  F G Em Am Dm Am F E  Am Em F C Dm Am E E', '''
      E5.6 C5.2 A4.4 | A4.4 C5.4 F5.4 | E5.6 D5.2 G5.4 | G#4.8 B4.4 | E5.6 C5.2 A4.4 | C5.4 F5.4 A5.4 | A5.4 F5.2 E5.2 D5.4 | E5.8 r.4
    | A5.6 G5.2 F5.4 | G5.4 D5.4 B4.4 | B4.4 E5.4 G5.4 | E5.8 C5.4 | F5.6 E5.2 D5.4 | C5.4 E5.4 A5.4 | A5.4 G5.2 F5.2 C5.4 | B4.8 G#4.4
    | A5.12 | G5.4 E5.4 B4.4 | A4.4 C5.4 F5.4 | E5.8 G5.4 | F5.4 D5.4 A4.4 | C5.8 E5.4 | G#5.4 E5.4 B4.4 | E5.8 r.4''', 12)
    s.rms = .085; s.miks = {'Triangle': .5, 'VRC6Square1': .55}
    s.lead('Yumusak', 13, 6, 4); s.arp('VRC6Square1', 'ArpUzun', 9, (0, 2, 3, 4, 3, 2), 5, 2); s.bass('0---5---8---', 2, saw=0)
    return s

# ---- Boss'lar, ikinci tur (26 Aralık 2026). Araştırmadan alınan yapı: hiç durmayan kısa bas cümlesi, katman katman büyüme,
# vuruştan önce bir anlık sessizlik, aydınlık ara bölümde ortak ezgi (3-2-5-1), sonda ton yükselir. Ezgiler özgündür.
def kaydir(akor, mel, n):
    f = lambda m: nam(num(m[0]) + n)
    return ' '.join(re.sub(r'^[A-G]#?', lambda m: N[(N.index(m[0]) + n) % 12], c) for c in akor.split()), re.sub(r'[A-G]#?\d(?=\.)', f, mel)

def dolgu(s, bars):
    """Arena müziği durağan kalmasın: bu ölçülerin son vuruşunu trampet doldurur, her bölümün davulu başka renk alır"""
    nz = s.c['Noise']; bol = [4, 12, 20, 28] if s.bars == 36 else [0, 8, 16, 24]
    def zil(b, k, ins='ZilAcik', v=10, l=.9): # davulun üstüne yazmaz
        t = (b * s.L + k) * s.h
        if t not in nz or nz[t][2].startswith('Zil'): s.add('Noise', b * s.L + k, l, num('A4' if ins == 'ZilAcik' else 'F4'), ins, v)
    for i, b0 in enumerate(bol):
        zil(b0, 0, v=14, l=3) # bölüm başında uzun zil
        for b in range(b0, b0 + 8):
            if i in (1, 3) and b % 2: zil(b, s.L // 2 + 1, 'Trampet', 6); s.add('Triangle', b * s.L + s.L - s.beat - 1, .9, num('C2'), 'Davul') # hafif trampet ve ek davul
            if i == 2: [zil(b, k) for k in range(s.beat // 2, s.L, s.beat)] # vuruş arasında açık zil
    for b in bars:
        for k in ([s.L - 4, s.L - 2, s.L - 1] if s.beat == 4 else [s.L - 3, s.L - 2, s.L - 1]): s.add('Noise', b * s.L + k, .9, num('F4'), 'Trampet', 11)
        s.add('Triangle', b * s.L + s.L - s.beat, .9, num('C2'), 'Davul')

def boss2(ad, hiz, A, a, B, b, riff, rifB, kick, snare, hat, yuksel=2, L=16, beat=4, rms=.155, ins='Lead', alcak=False, arp=(0, 1, 2, 1), canli=False):
    """giriş 4 (yalnız bas ve zil) + A 8 + A 8 (ikinci ses, sık davul) + B 8 (ferah) + A 8 (yüksek ton)"""
    r0 = A.split()[0]; au, mu = kaydir(A, a, yuksel); a1 = kaydir(A, a, -12)[1] if alcak else a
    s = Song(ad, hiz, ' '.join([r0] * 4 + [A, A, B, au]), ' | '.join([f'r.{L}'] * 4 + [a1, a, b, mu]), L, beat); s.rms = rms; s.giris = 4
    gir, A1, A2, Bb, A3 = [list(range(i, j)) for i, j in ((0, 4), (4, 12), (12, 20), (20, 28), (28, 36))]
    s.lead(ins, 13, 5, 2 if hiz < 7 else 3, vib=beat == 4)
    s.bass(riff, 2, gir + A1 + A2 + A3); s.bass(rifB, 2, Bb)
    s.arp('VRC6Square1', 'Arp', 6, arp, 4, 1, A1); s.arp('VRC6Square1', 'Arp', 8, arp, 4, 1, A2 + A3); s.arp('VRC6Square1', 'ArpUzun', 9, (0, 1, 2, 3, 4, 3, 2, 1), 4, 2, Bb)
    for t, l, n in s.mel: # ikinci ses: ezginin altındaki en yakın akor sesi
        bar = t // L
        if bar in A2 + A3 and l >= 2:
            r, iv = chord(s.ch[bar]); alt = next(x for x in range(n - 3, n - 13, -1) if (x - r) % 12 in iv); s.add('VRC6Square2', t, l * .9, alt, 'ArpUzun', 9)
    s.arp('VRC6Square2', 'Dolgu', 6, (1,), 3, L, A1 + Bb)
    bos = '.' * L; az = ''.join(x if i % (beat * 2) == 0 else '.' for i, x in enumerate(kick))
    s.drums(bos, bos, hat, gir[:2], hv=7); s.drums(az, bos, hat, gir[2:3], hv=8); s.drums(kick, ''.join('x' if i >= L // 2 else '.' for i in range(L)), bos, gir[3:], sv=10)
    s.drums(kick, snare, hat, A1 + A2 + A3, hv=9); s.drums(az, ''.join('x' if i == L - beat else '.' for i in range(L)), hat, Bb, sv=9, hv=7)
    if canli: s.drums(kick, snare, hat, gir, hv=9); s.drums(kick, snare, hat, Bb, hv=8)
    for son in (A2[-1], Bb[-1], A3[-1]): # sus: son vuruşta her şey kesilir
        for ch, ev in s.c.items():
            for t in [t for t in ev if (son + 1) * L * hiz - beat * hiz <= t < (son + 1) * L * hiz]: del ev[t]
            for t in [t for t in ev if son * L * hiz <= t < (son + 1) * L * hiz]: v = ev[t]; ev[t] = (min(v[0], (son + 1) * L * hiz - beat * hiz - t), *v[1:])
    if canli: dolgu(s, range(3, 36, 4))
    return s

def dev2():
    return boss2('boss_dev_2', 7, 'Gm Gm D# F Gm Gm D# D', '''G5.3 G5.3 D5.2 A#4.3 C5.1 D5.4 | G4.2 A#4.2 D5.2 r.2 D5.3 C5.1 A#4.4 | D#5.3 D#5.3 G5.2 A#5.4 G5.4 | F5.3 F5.3 A5.2 C6.4 A5.4
    | G5.3 G5.3 D5.2 A#4.3 C5.1 D5.4 | D5.2 G5.2 A#5.2 r.2 A#5.3 A5.1 G5.4 | D#5.4 G5.4 A#5.4 G5.4 | F#5.6 A5.2 D6.4 r.4''',
    'A# F Gm D# Cm Gm D# D', 'D5.6 C5.6 F5.4 | A5.8 F5.4 C5.4 | A#4.4 D5.4 G5.8 | G5.6 F5.2 D#5.8 | C5.4 D#5.4 G5.8 | A#5.6 A5.2 G5.4 D5.4 | G5.4 A#5.4 D#6.8 | D6.8 F#5.4 r.4',
    ['0-.0-.7-0-.0-.5-', '0-.0-.7-0-8-7-5-'], '0---5---8---5---', 'x..x....x..x....', '....x.......x...', 'x.x.x.x.x.x.x.o.', 1, rms=.16)

def yarisci2():
    return boss2('boss_yarisci_2', 5, 'Em G D A Em G C B', '''E5.2 G5.2 B5.2 E6.4 D6.2 B5.4 | B5.2 D6.2 B5.2 G5.6 D5.4 | A5.2 F#5.2 D5.2 F#5.4 A5.2 D6.4 | C#6.4 A5.4 E5.8
    | E5.2 G5.2 B5.2 E6.4 D6.2 B5.4 | G5.2 B5.2 D6.2 G6.4 F#6.2 D6.4 | E6.4 C6.4 G5.4 C6.4 | D#6.4 B5.4 F#5.4 r.4''',
    'C D G Em C D B B', 'E5.4 G5.4 C6.8 | D6.6 A5.2 F#5.8 | B5.6 A5.6 D6.4 | G5.12 B5.4 | C6.6 B5.2 G5.4 E5.4 | F#5.4 A5.4 D6.8 | D#6.6 B5.2 F#5.8 | B5.4 D#6.4 F#6.4 r.4',
    ['0.000.000.005.55', '0.000.000.008.75'], '0.0.8.0.0.0.8.5.', 'x...x...x...x...', '....x.......x.x.', 'x.xxx.xxx.xxx.xx', 2, ins='LeadInce', arp=(0, 1, 2, 3))

def mantar2():
    return boss2('boss_mantar_2', 9, 'Dm Dm A# A Dm Dm Gm A', '''D5.2 F5.1 A5.2 F5.1 D5.3 r.3 | D5.2 F5.1 A5.2 A#5.1 A5.3 F5.3 | A#5.2 F5.1 D5.2 F5.1 A#5.6 | A5.2 E5.1 C#5.3 E5.6
    | D5.2 F5.1 A5.2 F5.1 D5.3 r.3 | A5.2 C6.1 D6.3 A5.3 F5.3 | A#5.2 A5.1 G5.3 D5.3 G5.3 | C#6.3 A5.3 E5.3 r.3''',
    'F C Dm A# Gm Dm A A', 'A5.3 G5.3 C6.6 | E5.3 G5.3 C6.3 G5.3 | F5.3 A5.3 D6.6 | D6.2 C6.1 A#5.3 F5.6 | G5.3 A#5.3 D6.6 | A5.3 F5.3 D5.6 | C#5.3 E5.3 A5.6 | G5.3 E5.3 C#5.3 r.3',
    ['0..5..8.85..', '0..5..7..5.4'], '0..5..8..5..', 'x.....x.....', '...x.....x..', 'x.xx.xx.xx.x', 1, 12, 3, arp=(0, 1, 2))

def vezir2():
    return boss2('boss_vezir_2', 6, 'Cm G# Fm G Cm D# Fm G', '''C5.2 D#5.2 G5.2 C6.2 G5.4 D#5.4 | G#5.2 G5.2 G#5.2 C6.2 D#6.4 C6.4 | G#5.2 F5.2 C5.2 F5.2 G#5.4 C6.4 | B5.2 G5.2 D5.2 G5.2 B5.4 D6.4
    | D#6.2 D6.2 C6.2 G5.2 D#5.4 G5.4 | A#5.2 G5.2 D#5.2 G5.2 A#5.4 D#6.4 | C6.2 G#5.2 F5.2 G#5.2 C6.8 | B5.4 D6.4 G5.4 r.4''',
    'G# A# D# Cm Fm Cm G G', 'C6.6 A#5.2 G#5.8 | D6.6 C6.2 A#5.8 | G5.6 F5.6 A#5.4 | D#5.12 G5.4 | G#5.4 C6.4 F6.8 | D#6.6 D6.2 C6.4 G5.4 | B5.4 D6.4 G6.8 | F6.4 D6.4 B5.4 r.4',
    ['0.5.8.5.0.5.8.5.', '0.5.8.5.0.5.8.85'], '0---8---5---8---', 'x.......x.x.....', '....x.......x...', 'x...x.x.x...x.x.', 2, ins='LeadInce', arp=(0, 2, 1, 3))

def cekirdek2():
    """Arena ezgisinin çevrimi alçaktan başlar, ikinci turda bir oktav yükselir"""
    return boss2('boss_cekirdek_2', 5, 'Am Am F G Am C F E', '''A5.3 C6.3 E6.2 D6.3 C6.1 A5.4 | E5.2 A5.2 r.2 C6.2 B5.2 A5.2 E5.4 | F5.3 A5.3 C6.2 B5.3 A5.1 F5.4 | G5.2 B5.2 r.2 D6.2 G6.4 D6.4
    | E6.3 E6.3 C6.2 A5.3 B5.1 C6.4 | G5.2 C6.2 r.2 E6.2 D6.2 C6.2 G5.4 | A5.3 C6.3 F6.2 E6.4 C6.4 | B5.4 G#5.4 E5.4 r.4''',
    'F G C Am Dm Am E E', 'A5.6 G5.2 F5.4 C6.4 | B5.6 A5.2 G5.4 D6.4 | E6.6 D6.6 G6.4 | C6.12 A5.4 | F6.6 E6.2 D6.4 A5.4 | C6.4 E6.4 A5.8 | G#5.4 B5.4 E6.8 | D6.4 B5.4 G#5.4 r.4',
    ['0.00800.0.007.5.', '0.00800.0.008.75'], '0.0.8.0.0.0.8.8.', 'x.x...x.x.x...x.', '....x.......x...', 'x.x.x.x.x.x.x.x.', 2, rms=.16, alcak=True)

def cekirdek_ortak():
    """Aynı savaş müziği, ezgisi oyunun ortak ezgisi: evdeki sakin dört nota burada hızlı ve sert. Altıncı ölçüde majör hâli"""
    return boss2('boss_cekirdek_ortak', 5, 'Am Am F G Am C F E', '''C6.3 B5.3 E6.4 A5.6 | A5.2 A5.2 r.2 B5.2 C6.2 B5.2 A5.4 | C6.3 B5.3 F6.4 A5.6 | B5.2 B5.2 r.2 C6.2 D6.2 C6.2 B5.4
    | C6.3 B5.3 E6.4 A5.6 | E6.3 D6.3 G6.4 C6.6 | A5.2 C6.2 F6.4 E6.2 D6.2 C6.4 | B5.3 D6.3 E6.6 r.4''',
    'F G C Am Dm Am E E', 'A5.6 G5.2 C6.8 | B5.6 A5.2 D6.8 | E6.6 D6.2 C6.8 | C6.6 B5.2 A5.8 | F6.6 E6.2 D6.8 | E6.6 D6.2 C6.8 | G#5.4 B5.4 E6.8 | D6.4 B5.4 G#5.4 r.4',
    ['0.00800.0.007.5.', '0.00800.0.008.75'], '0.0.8.0.0.0.8.8.', 'x.x...x.x.x...x.', '....x.......x...', 'x.x.x.x.x.x.x.x.', 2, rms=.16, alcak=True)

# ---- Ek arena müzikleri (26 Aralık 2026): turlar hep aynı müzikle geçmesin
EZGI = { # Mızrak ve Koşu için ezgi denemeleri: (A, B). Bas, davul ve akorlar aynı; oyunun ortak ezgisi bilerek yok
    'mizrak_1': ("""B5.2 B5.1 B5.1 B5.4 C#6.2 D6.2 B5.4 | D6.6 C#6.2 B5.8 | A5.2 A5.1 A5.1 A5.4 B5.2 C#6.2 A5.4 | C#6.6 B5.2 A#5.8 | B5.2 B5.1 B5.1 B5.4 C#6.2 D6.2 B5.4 | F#6.6 E6.2 D6.8 | E6.2 E6.1 E6.1 E6.4 D6.2 C#6.2 B5.4 | C#6.4 A#5.4 F#5.4 r.4""",
                 'B5.8 D6.8 | C#6.6 B5.2 A5.8 | A5.8 C#6.8 | B5.12 F#5.4 | D6.6 C#6.2 B5.8 | E6.6 D6.2 C#6.8 | C#6.6 D6.2 C#6.4 A#5.4 | F#6.4 C#6.4 A#5.4 r.4'),
    'mizrak_2': ("""F#5.2 B5.6 C#6.2 D6.6 | D6.2 C#6.2 B5.4 G5.8 | E5.2 A5.6 B5.2 C#6.6 | C#6.2 B5.2 A#5.4 F#5.8 | F#5.2 B5.6 C#6.2 D6.6 | F#6.2 E6.2 D6.4 A5.8 | G6.2 F#6.2 E6.4 B5.8 | A#5.4 C#6.4 F#6.4 r.4""",
                 'D6.4 B5.4 G5.8 | E6.4 C#6.4 A5.8 | C#6.6 B5.2 A5.8 | B5.12 D6.4 | D6.4 B5.4 G6.8 | E6.6 D6.2 C#6.8 | A#5.6 B5.2 C#6.8 | C#6.4 A#5.4 F#5.4 r.4'),
    'kosu_1': ("""B5.3 B5.3 A5.2 B5.4 G5.4 | A5.3 A5.3 G5.2 A5.4 F#5.4 | G5.3 G5.3 F#5.2 G5.4 E5.4 | F#5.3 G5.3 A5.10 | B5.3 B5.3 A5.2 B5.4 E6.4 | D6.3 D6.3 C6.2 D6.4 B5.4 | C6.3 C6.3 B5.2 C6.4 E6.4 | D#6.4 B5.4 F#5.4 r.4""",
               'D6.8 B5.8 | A5.6 B5.2 A5.4 F#5.4 | G5.6 A5.2 B5.8 | C6.6 B5.2 G5.8 | D6.6 E6.2 D6.8 | F#6.6 E6.2 D6.8 | E6.6 D6.2 C6.8 | B5.4 D#6.4 F#6.4 r.4'),
    'kosu_2': ("""E5.2 F#5.2 G5.4 B5.8 | A5.6 G5.2 F#5.8 | E5.2 F#5.2 G5.4 C6.8 | A5.6 B5.2 A5.4 F#5.4 | E5.2 F#5.2 G5.4 B5.8 | D6.6 C6.2 B5.8 | C6.2 B5.2 A5.4 E6.8 | D#6.4 F#6.4 B5.4 r.4""",
               'B5.4 B5.4 D6.8 | A5.4 A5.4 F#5.8 | G5.4 G5.4 B5.8 | E6.6 D6.2 C6.8 | B5.4 B5.4 D6.8 | D6.4 F#6.4 A5.8 | E6.4 D6.4 C6.8 | D#6.6 C#6.2 B5.4 r.4')}

def arena_c(k=''):
    """Koşan arena: açık ve kararlı"""
    a, b = EZGI['kosu_' + k] if k else ('''E5.4 B5.4 A5.2 G5.2 E5.4 | D5.2 F#5.2 A5.4 F#5.8 | E5.4 G5.4 C6.4 B5.2 G5.2 | A5.6 F#5.2 D5.8
    | E5.4 B5.4 A5.2 G5.2 E5.4 | G5.4 B5.4 D6.6 B5.2 | C6.4 A5.4 E5.4 A5.4 | F#5.4 B5.4 D#5.4 r.4''',
        'B5.6 A5.6 D6.4 | A5.12 F#5.4 | G5.4 B5.4 E6.8 | C6.6 B5.2 G5.8 | D6.6 B5.2 G5.8 | F#5.4 A5.4 D6.8 | C6.4 E6.4 A5.8 | B5.4 F#5.4 D#5.4 r.4')
    return boss2('arena_3' + (k and '_' + k), 6, 'Em D C D Em G Am B', a,
    'G D Em C G D Am B', b,
    ['0.0.8.0.0.0.8.5.', '0.0.8.0.0.5.7.8.'], '0---8---0---8---', 'x.....x.x.......', '....x.......x...', 'x.x.x.x.x.x.x.o.', 2, rms=.15, arp=(0, 1, 2, 3), canli=True)

def arena_d():
    """Gece arenası: vuruş arasına düşen, sallanan ezgi"""
    return boss2('arena_4', 6, 'Cm Cm G# A# Cm D# Fm G', '''r.2 C5.2 D#5.2 G5.4 r.2 D#5.4 | r.2 C5.2 D#5.2 G5.4 r.2 C6.4 | G#5.4 D#5.4 C5.4 D#5.4 | F5.6 D5.2 A#4.8
    | r.2 C5.2 D#5.2 G5.4 r.2 D#5.4 | A#5.4 G5.4 D#5.4 G5.4 | G#5.4 C6.4 F5.8 | G5.4 B5.4 D5.4 r.4''',
    'D# A# Cm G# Fm Cm G G', 'G5.6 F5.6 A#5.4 | F5.8 D5.4 A#4.4 | D#5.4 G5.4 C6.8 | C6.6 A#5.2 G#5.8 | G#5.4 F5.4 C5.8 | D#5.4 G5.4 C6.8 | B5.6 G5.2 D5.8 | F5.4 D5.4 B4.4 r.4',
    ['0.80.080.0800.85', '0.80.080.0807.8.'], '0-----8---5-----', 'x...x...x...x...', '....x.......x..x', '..o...o...o...o.', 2, rms=.15, ins='LeadInce', arp=(0, 2, 1, 3), canli=True)

# ---- Tarz tarz arena müzikleri (26 Aralık 2026). Kullanıcının sevdiği Undertale parçalarının yalnız havası: ölçü, çalgı, vuruş. Ezgiler özgün
def tarz(ad, hiz, A, a, B, b, bas, basB, kick, snare, hat, L=16, beat=4, ins='Lead', insB='Boru', gir='bas', arp=(0, 1, 2, 1), arpIns='Arp', adim=1, vur=None, yuksel=2, saw=11, echo=5, yarim=False, rms=.15):
    """giriş 4 + A 8 + A 8 (ikinci ses) + B 8 (başka çalgı) + A 8 (yüksek ton). gir: girişte çalan (bas, arp, vur, davul). vur: akorun kısa vurduğu yerler. yarim: B'de davul yarı hız. Girişte de davul ve bas var, her dört ölçüde bir dolgu"""
    r0 = A.split(); au, mu = kaydir(A, a, yuksel)
    s = Song(ad, hiz, ' '.join(r0[:4] + [A, A, B, au]), ' | '.join([f'r.{L}'] * 4 + [a, a, b, mu]), L, beat); s.rms = rms; s.giris = 4; s.tepe = True
    G, A1, A2, Bb, A3 = [list(range(i, j)) for i, j in ((0, 4), (4, 12), (12, 20), (20, 28), (28, 36))]
    for t, l, n in s.mel:
        q = insB if t // L in Bb else ins; vib = l >= 6 and q in ('Lead', 'LeadInce', 'Boru'); kw = dict(VibratoSpeed=6 if vib else 0, VibratoDepth=2 if vib else 0)
        s.add('Square1', t, l * .92, n, q, 13, **kw)
        if echo: s.add('Square2', t + (2 if hiz < 7 else 3), l * .85, n, q, echo)
        if t // L in A2 + A3 and l >= 2:
            r, iv = chord(s.ch[t // L]); alt = next(x for x in range(n - 3, n - 13, -1) if (x - r) % 12 in iv); s.add('VRC6Square2', t, l * .9, alt, 'ArpUzun', 9)
    s.bass(bas, 2, G + A1 + A2 + A3, saw); s.bass(basB, 2, Bb, saw)
    def vurus(bars, v):
        for bar in bars:
            r, iv = chord(s.ch[bar])
            for k, x in enumerate(vur):
                if x == 'x': s.add('VRC6Square1', bar * L + k, .9, 48 + r + iv[1], 'Vurus', v); bar in A2 + A3 or s.add('VRC6Square2', bar * L + k, .9, 48 + r + iv[2], 'Vurus', v)
    if vur: vurus((G if gir == 'vur' else G[2:]) + A1 + A2 + A3, 10)
    else: s.arp('VRC6Square1', arpIns, 8 if gir == 'arp' else 6, arp, 4, adim, G if gir == 'arp' else G[2:]); s.arp('VRC6Square1', arpIns, 7, arp, 4, adim, A1 + A2 + A3); s.arp('VRC6Square2', 'Dolgu', 6, (1,), 3, L, A1)
    s.arp('VRC6Square1', 'ArpUzun', 9, (0, 1, 2, 3, 4, 3, 2, 1), 4, max(2, adim), Bb); s.arp('VRC6Square2', 'Dolgu', 6, (1,), 3, L, Bb)
    az = ''.join(x if i % (beat * 2) == 0 else '.' for i, x in enumerate(kick)); son = ''.join('x' if i == L - beat else '.' for i in range(L))
    s.drums(kick, snare, hat, G, hv=9)
    s.drums(kick, snare, hat, A1 + A2 + A3, hv=9); s.drums(az if yarim else kick, son if yarim else snare, hat, Bb, sv=9 if yarim else 11, hv=7)
    for x in (A2[-1], Bb[-1], A3[-1]): # bölüm sonunda bir vuruş sus
        for ev in s.c.values():
            ust, kes = (x + 1) * L * hiz, (x + 1) * L * hiz - beat * hiz
            for t in [t for t in ev if kes <= t < ust]: del ev[t]
            for t in [t for t in ev if x * L * hiz <= t < kes]: v = ev[t]; ev[t] = (min(v[0], kes - t), *v[1:])
    dolgu(s, range(3, 36, 4))
    return s

def t_yurek():
    """Heartache havası: hiç durmayan piyano, dramatik"""
    return tarz('a_yurek', 6, 'Fm Fm C# D# Fm G# A#m C', '''F5.2 G#5.2 C6.2 G#5.2 F5.2 G5.2 G#5.4 | D#6.4 C6.2 G#5.2 F5.8 | F5.2 G#5.2 C#6.2 G#5.2 F5.2 G#5.2 F6.4 | D#6.4 A#5.2 G5.2 D#5.8
    | C6.2 G#5.2 F5.2 G#5.2 C6.2 C#6.2 C6.4 | D#6.4 C6.2 G#5.2 C6.8 | C#6.2 A#5.2 F5.2 A#5.2 C#6.4 F6.4 | E6.4 C6.4 G5.4 r.4''',
    'C# D# Cm Fm A#m Fm C C', 'F5.8 G#5.4 C#6.4 | D#6.6 C#6.2 A#5.8 | C6.6 G5.6 D#6.4 | C6.12 G#5.4 | C#6.4 F6.4 A#5.8 | C6.4 G#5.4 F5.8 | E5.4 G5.4 C6.8 | A#5.4 G5.4 E5.4 r.4',
    ['0---5---8---5---', '0---8---5---3---'], '0-------5-------', 'x.....x.x.....x.', '....x.......x...', 'x.x.x.x.x.x.x.x.', ins='Piyano', gir='arp', arp=(0, 2, 1, 2, 3, 2, 1, 2), saw=9)

YUREK = { # akılda kalan ezgi denemeleri: kısa kalıp, sık tekrar, basamak basamak yürüyüş; altındaki müzik aynı
    '1': ("""G#5.3 G5.3 C6.6 F5.4 | F5.3 G5.3 G#5.10 | G#5.3 G5.3 C#6.6 F5.4 | F5.3 G5.3 A#5.10 | G#5.3 G5.3 C6.6 F5.4 | G#5.3 A#5.3 C6.6 D#6.4 | C#6.3 C6.3 A#5.6 F5.4 | G5.3 A#5.3 C6.6 r.4""",
          'F5.8 G#5.8 | G5.6 F5.2 D#5.8 | G5.8 C6.8 | C6.6 A#5.2 G#5.8 | A#5.6 C6.2 C#6.8 | C6.6 A#5.2 G#5.8 | G5.4 A#5.4 C6.8 | E6.4 C6.4 G5.4 r.4'),
    '2': ("""C6.2 C6.2 C6.4 A#5.2 G#5.2 A#5.4 | G#5.4 G5.4 F5.8 | C#6.2 C#6.2 C#6.4 C6.2 A#5.2 C6.4 | A#5.4 G#5.2 F5.2 G5.8 | C6.2 C6.2 C6.4 A#5.2 G#5.2 A#5.4 | C6.4 D#6.12 | F6.4 D#6.2 C#6.2 C#6.8 | C6.4 A#5.2 G#5.2 G5.4 r.4""",
          'G#5.12 F5.4 | G5.12 A#5.4 | C6.12 G5.4 | G#5.12 C6.4 | C#6.10 C6.2 A#5.4 | C6.8 G#5.8 | E5.4 G5.4 A#5.8 | C6.4 A#5.4 G5.4 r.4'),
    '3': ("""F5.4 G5.2 G#5.6 C6.4 | C6.10 A#5.2 G#5.4 | F5.4 G5.2 G#5.6 C#6.4 | A#5.12 G5.4 | F5.4 G5.2 G#5.6 C6.4 | D#6.10 C#6.2 C6.4 | C#6.4 C6.2 A#5.6 F5.4 | E5.4 G5.4 C6.4 r.4""",
          'C#6.6 C6.2 G#5.8 | A#5.6 G#5.2 G5.8 | C6.6 A#5.2 G5.8 | G#5.6 G5.2 F5.8 | F5.4 A#5.4 C#6.8 | G#5.4 C6.4 F6.8 | E6.6 D6.2 C6.8 | A#5.4 G5.4 E5.4 r.4')}

def t_yurek_yeni(k):
    """Yürek'in vuruşu, bası ve durmayan arpeji aynı; ezgi yeni ve sesi uzayan çalgıda"""
    a, b = YUREK[k]
    return tarz('a_yurek_' + k, 6, 'Fm Fm C# D# Fm G# A#m C', a, 'C# D# Cm Fm A#m Fm C C', b, ['0---5---8---5---', '0---8---5---3---'], '0-------5-------', 'x.....x.x.....x.', '....x.......x...', 'x.x.x.x.x.x.x.x.',
                gir='arp', arp=(0, 2, 1, 2, 3, 2, 1, 2), saw=9)

def t_kac():
    """Run! havası: kısa, telaşlı, kesik kesik"""
    return tarz('a_kac', 5, 'Dm Dm F F Gm Gm A A', '''D5.2 r.2 D5.2 A5.2 r.2 G#5.2 A5.4 | D5.2 r.2 D5.2 F5.2 r.2 E5.2 D5.4 | F5.2 r.2 F5.2 C6.2 r.2 A#5.2 C6.4 | F5.2 r.2 A5.2 C6.2 r.2 A5.2 F5.4
    | G5.2 r.2 G5.2 D6.2 r.2 C#6.2 D6.4 | G5.2 r.2 A#5.2 D6.2 r.2 A#5.2 G5.4 | A5.2 r.2 C#6.2 E6.2 r.2 C#6.2 A5.4 | E6.4 C#6.4 A5.4 r.4''',
    'A# C Am Dm A# C A A', 'D6.6 C6.2 A#5.8 | E6.6 D6.2 C6.8 | C6.4 A5.4 E5.8 | F5.12 A5.4 | A#5.4 D6.4 F6.8 | E6.4 C6.4 G5.8 | C#6.6 E6.2 A5.8 | G5.4 E5.4 C#5.4 r.4',
    ['0.0.0.0.0.0.0.0.', '0.0.0.0.0.0.5.7.'], '0.0.0.0.0.0.0.0.', 'x...x...x...x...', '..x...x...x...x.', 'x.x.x.x.x.x.x.x.', ins='Kisa', insB='LeadInce', gir='davul', vur='..x...x...x...x.', yuksel=1, echo=4)

def t_selale():
    """Waterfall havası: üçlü sallanan, su gibi çınlayan"""
    return tarz('a_selale', 9, 'Am Fmaj7 C G Am Fmaj7 Dm E', '''E5.6 A5.3 C6.3 | C6.6 A5.3 E5.3 | G5.6 C6.3 E6.3 | D6.9 B5.3 | C6.6 B5.3 A5.3 | E5.6 A5.3 C6.3 | D6.6 A5.3 F5.3 | G#5.6 B5.3 r.3''',
    'F G Em Am F G Am E', 'A5.3 C6.3 F6.6 | G6.6 D6.3 B5.3 | B5.6 E6.6 | C6.9 A5.3 | C6.3 A5.3 F5.6 | D6.3 B5.3 G5.6 | A5.3 C6.3 E6.6 | D6.3 B5.3 G#5.3 r.3',
    ['0-----5--8--', '0-----8--5--'], '0-----5-----', 'x.....x..x..', '...x.....x..', 'x.xx.xx.xx.o', 12, 3, 'Can', 'Can', 'arp', (0, 1, 2, 3, 4, 2), 'ArpUzun', saw=7, yuksel=3, echo=7, yarim=True)

def t_sakaci():
    """Komik iskeletin havası: zıp zıp, kısa kesilen"""
    return tarz('a_sakaci', 6, 'Gm Gm D D Gm Gm Cm D', '''G5.2 r.2 D5.2 G5.2 A5.2 A#5.2 G5.4 | A#5.2 r.2 G5.2 A#5.2 C6.2 D6.2 A#5.4 | A5.2 r.2 F#5.2 A5.2 C6.2 A5.2 F#5.4 | D5.2 F#5.2 A5.2 D6.2 C6.2 A5.2 D5.4
    | G5.2 r.2 D5.2 G5.2 A5.2 A#5.2 G5.4 | D6.2 r.2 D6.2 C#6.2 D6.2 A#5.2 G5.4 | C6.2 A#5.2 C6.2 D#6.2 D6.2 C6.2 G5.4 | F#5.4 A5.4 D5.4 r.4''',
    'D# F A# Gm Cm Gm D D', 'G5.4 A#5.4 D#6.8 | C6.6 A5.2 F5.8 | D6.4 A#5.4 F5.8 | G5.12 A#5.4 | D#6.4 C6.4 G5.8 | D6.4 A#5.4 G5.8 | F#5.4 A5.4 D6.8 | C6.4 A5.4 F#5.4 r.4',
    ['0.......5.......', '0.......5...6.7.'], '0---5---8---5---', 'x.......x.......', '....x.......x.xx', '..x...x...x...x.', ins='Kisa', insB='Piyano', gir='vur', vur='....x.......x...', yuksel=2)

def t_mizrak(k=''):
    """Spear of Justice havası: dörtnala, kahramanca"""
    a, b = EZGI['mizrak_' + k] if k else ('''B5.6 F#5.2 B5.4 D6.4 | D6.6 B5.2 G5.8 | C#6.6 A5.2 C#6.4 E6.4 | C#6.8 A#5.8 | B5.6 F#5.2 B5.2 C#6.2 D6.4 | F#6.6 D6.2 A5.8 | G6.4 E6.4 B5.4 E6.4 | F#6.4 C#6.4 A#5.4 r.4''',
        'B5.4 D6.4 G6.8 | E6.6 C#6.2 A5.8 | A5.4 C#6.4 F#6.8 | D6.12 B5.4 | D6.6 B5.2 G5.8 | E6.6 C#6.2 A5.8 | A#5.4 C#6.4 F#6.8 | E6.4 C#6.4 A#5.4 r.4')
    return tarz('a_mizrak' + (k and '_' + k), 6, 'Bm G A F# Bm D Em F#', a,
    'G A F#m Bm G A F# F#', b,
    ['0.000.000.000.00', '0.000.000.008.75'], '0.0.0.0.0.0.0.0.', 'x.xx..x.x.xx..x.', '....x.......x...', 'x...x...x...x...', ins='Boru', insB='Lead', gir='bas', arp=(0, 1, 2, 3, 4, 3, 2, 1))

def t_disli():
    """Another Medium havası: serin, makine gibi işleyen"""
    return tarz('a_disli', 7, 'F#m F#m D E F#m A Bm C#', '''F#5.3 A5.3 C#6.2 B5.2 A5.2 F#5.4 | r.4 C#6.3 B5.3 A5.2 F#5.4 | D5.3 F#5.3 A5.2 D6.4 A5.4 | B5.3 G#5.3 E5.2 B5.8
    | F#5.3 A5.3 C#6.2 E6.2 C#6.2 A5.4 | C#6.3 E6.3 A5.2 E6.4 C#6.4 | D6.3 B5.3 F#5.2 B5.4 D6.4 | F5.4 G#5.4 C#6.4 r.4''',
    'D E C#m F#m Bm F#m C# C#', 'F#5.6 A5.6 D6.4 | E6.6 B5.2 G#5.8 | G#5.6 C#6.6 E6.4 | C#6.12 A5.4 | D6.4 B5.4 F#5.8 | C#6.4 A5.4 F#5.8 | F5.6 G#5.2 C#6.8 | B5.4 G#5.4 F5.4 r.4',
    ['0..0..0...0.0.7.', '0..0..0...5.7.8.'], '0..0..0.0..0..0.', 'x...x...x...x...', '....x..x....x...', 'x.xxx.xxx.xxx.xx', ins='LeadInce', insB='Can', gir='arp', arp=(0, 3, 1, 2, 4, 2, 3, 1), yuksel=2, saw=9)

def t_dans():
    """Spider Dance'in yalnız vuruşu: kıvrak dans, yarım ses oyunları"""
    return tarz('a_dans', 7, 'Dm Dm A A Gm Dm A A', '''A5.2 G#5.2 A5.2 F5.2 r.2 D5.2 F5.4 | A5.2 G#5.2 A5.2 D6.2 r.2 A5.2 F5.4 | G5.2 F#5.2 G5.2 E5.2 r.2 C#5.2 E5.4 | A5.4 C#6.2 E6.2 C#6.4 A5.4
    | A#5.2 A5.2 A#5.2 G5.2 r.2 D5.2 G5.4 | F5.2 E5.2 F5.2 A5.2 r.2 D6.2 A5.4 | C#6.2 C6.2 C#6.2 E6.2 r.2 A5.2 C#6.4 | E6.4 C#6.4 A5.4 r.4''',
    'A# F Gm Dm A# F A A', 'D6.6 A#5.2 F5.8 | C6.6 A5.2 F5.8 | A#5.4 D6.4 G6.8 | F6.12 D6.4 | D6.4 F6.4 A#5.8 | C6.4 A5.4 F5.8 | E6.6 C#6.2 A5.8 | G5.4 E5.4 C#5.4 r.4',
    ['0-....5.8---5-..', '0-....5.8---5.3.'], '0-....5.8---5-..', 'x.....x.x.......', '....x.......x.x.', '..x...x...x...xx', ins='Piyano', insB='LeadInce', gir='vur', vur='..x...x...x...x.', yuksel=3)

def t_kral():
    """ASGORE havası: üç vuruşlu, görkemli"""
    return tarz('a_kral', 7, 'C#m A E B C#m A F#m G#', '''G#5.4 C#6.6 B5.2 | E6.4 C#6.4 A5.4 | G#5.6 B5.2 E6.4 | D#6.8 B5.4 | G#5.4 C#6.4 E6.4 | E6.6 C#6.2 A5.4 | A5.4 C#6.4 F#6.4 | D#6.4 C6.4 r.4''',
    'A B G#m C#m A B G# G#', 'C#6.8 E6.4 | D#6.8 F#6.4 | B5.8 D#6.4 | E6.8 C#6.4 | A5.4 C#6.4 E6.4 | F#6.4 D#6.4 B5.4 | C6.8 D#6.4 | G#5.4 C6.4 r.4',
    ['0---5.5.8.5.', '0---8.8.5.3.'], '0-------5---', 'x.....x.....', '....x...x...', 'x...x.x.x.x.', 12, 4, 'Boru', 'Can', 'bas', (0, 1, 2, 3, 2, 1), yarim=True)

def t_santral():
    """CORE havası: cazımsı, sallanan"""
    return tarz('a_santral', 7, 'Dm7 G7 Dm7 G7 A#maj7 C7 Dm7 A7', '''D5.2 F5.1 A5.2 C6.1 r.3 A5.3 | B5.3 r.2 G5.1 F5.3 D5.3 | D5.2 F5.1 A5.2 C6.1 D6.3 C6.3 | B5.2 A5.1 G5.3 B5.3 r.3
    | D6.3 A#5.3 F5.3 A5.3 | C6.3 A#5.2 G5.1 E5.6 | F5.2 A5.1 D6.3 C6.2 A5.1 F5.3 | G5.3 E5.3 C#5.3 r.3''',
    'Gm7 C7 Fmaj7 Dm7 Gm7 C7 A7 A7', 'F5.3 A#5.3 D6.6 | E6.3 C6.3 A#5.6 | A5.3 C6.3 E6.6 | D6.9 A5.3 | A#5.3 D6.3 F6.6 | E6.3 D6.3 C6.6 | C#6.3 E6.3 G6.6 | E6.3 C#6.3 A5.3 r.3',
    ['0..3..5..7..', '0..5..7..5..'], '0..5..8..5..', 'x....xx.....', '...x.....x.x', 'x.xx.xx.xx.x', 12, 3, 'LeadInce', 'Boru', 'bas', vur='..x..x....x.', yuksel=2)

def arena_a_tarz(k):
    """Arena 1'in ezgisi aynı, çalgısı ve vuruşu başka. p: piyanolu, sallanan; g: ağır, dörtnala"""
    s = arena_a(); s.ad = 'a_arena1_' + k; s.tepe = True; s.c = {}; tum, ara = list(range(24)), list(range(24, 32))
    if k == 'p':
        s.h = 7; s.lead('Piyano', 13, 6, 3, vib=False)
        for bar in tum:
            r, iv = chord(s.ch[bar])
            for x in (3, 6, 11, 14): s.add('VRC6Square1', bar * 16 + x, .9, 48 + r + iv[1], 'Vurus', 10); s.add('VRC6Square2', bar * 16 + x, .9, 48 + r + iv[2], 'Vurus', 10)
        s.arp('VRC6Square1', 'ArpUzun', 9, (0, 1, 2, 3, 4, 3, 2, 1), 4, 2, ara); s.arp('VRC6Square2', 'Dolgu', 6, (1,), 3, 16, ara)
        s.bass(['0--0--5-8---5---', '0--0--5-8-7-5-3-'], 2, tum, 9); s.bass('0-------5-------', 2, ara, 8)
        s.drums('x.....x...x.....', '....x.......x..x', 'x.xxx.xxx.xxx.xx', tum); s.drums('x.........x.....', '............x...', 'x...x...x...x...', ara, sv=9, hv=8)
    else:
        s.h = 6; s.lead('Boru', 13, 5, 2)
        s.arp('VRC6Square1', 'Arp', 7, (0, 2, 3, 2), 4, 1, tum); s.arp('VRC6Square1', 'ArpUzun', 9, (0, 1, 2, 3, 4, 3, 2, 1), 4, 2, ara)
        for t, l, n in s.mel:
            r, iv = chord(s.ch[t // 16]); s.add('VRC6Square2', t, l * .9, next(x for x in range(n - 3, n - 13, -1) if (x - r) % 12 in iv), 'ArpUzun', 9)
        s.bass(['0.000.000.000.00', '0.000.000.005.78'], 2, tum); s.bass('0---0---0---5---', 2, ara)
        s.drums('x.x...x.x.x...x.', '....x.......x...', 'x...x...x...x...', tum, hv=11); s.drums('x.x...x.x.x...x.', '....x.......x...', 'x.x.x.x.x.x.x.x.', ara, hv=9); dolgu(s, range(3, 32, 4))
    return s

TARZ = [('a_yurek', 'Yürek'), ('a_kac', 'Kaç'), ('a_selale', 'Şelale'), ('a_sakaci', 'Şakacı'), ('a_mizrak', 'Mızrak'), ('a_disli', 'Dişli'), ('a_dans', 'Dans'), ('a_kral', 'Kral'), ('a_santral', 'Santral')]

def sayfa(dosya, baslik, AD):
    import base64
    veri = ','.join(f'"{k}":"{base64.b64encode(open(os.path.join(OUT, k + ".mp3"), "rb").read()).decode()}"' for _, g in AD for k, _ in g)
    govde = ''.join(f'<h2>{b}</h2><div>' + ''.join(f'<button data-k="{k}"><i></i>{n}</button>' for k, n in g) + '</div>' for b, g in AD)
    open(os.path.join(OUT, '..', dosya), 'w', encoding='utf-8').write('''<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>''' + baslik + '''</title>
<style>body{background:#171a21;color:#e6e6e6;font:17px system-ui;max-width:680px;margin:32px auto;padding:0 16px}h2{font-size:18px;margin:28px 0 10px}
div{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px}button{position:relative;overflow:hidden;min-height:60px;font:600 17px system-ui;color:#e6e6e6;background:#2a2f3a;border:2px solid #444b5a;border-radius:6px;cursor:pointer}
button:hover{background:#363d4b}button.on{border-color:#e6e6e6;background:#3d4657}i{position:absolute;left:0;bottom:0;height:5px;width:0;background:#e6e6e6}button:focus-visible{outline:3px solid #ffd27a}</style>
<h1>''' + baslik + '''</h1><p>Basınca çalar, yeniden basınca durur.</p>''' + govde + '''<script>const D={''' + veri + '''};let cur,btn;
function dur(){if(cur){cur.pause();btn.classList.remove('on');btn.firstChild.style.width=0;cur=null}}
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{const ayni=btn===b&&cur;dur();if(ayni)return;const a=new Audio('data:audio/mpeg;base64,'+D[b.dataset.k]);a.loop=true;
a.ontimeupdate=()=>{if(cur===a)b.firstChild.style.width=100*a.currentTime/a.duration+'%'};cur=a;btn=b;b.classList.add('on');a.play()});</script></html>''')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    if '--ev' in sys.argv:
        with ProcessPoolExecutor(3) as ex: print(*ex.map(export, [ev_arena(), ev_gece(), ev_gizem()]), sep='\n')
        sayfa('ev_muzik.html', 'Ev müziği seçenekleri', [('Yeni', [('ev_1_arena', '1 Sakin arena'), ('ev_2_gece', '2 Gece ritmi'), ('ev_3_gizem', '3 Müzik kutusu')]), ('Şu an oyunda', [('ev', 'Ev'), ('arena_1', 'Arena')])]); sys.exit()
    if '--arena' in sys.argv:
        with ProcessPoolExecutor(2) as ex: print(*ex.map(export, [arena_c(), arena_d()]), sep='\n')
        sayfa('arena_muzik.html', 'Arena müzikleri', [('Yeni', [('arena_3', '3 Koşu'), ('arena_4', '4 Gece')]), ('Daha önce dinlediklerin', [('arena_1', '1 (oyunda)'), ('arena_2', '2')])]); sys.exit()
    if '--tarz' in sys.argv:
        with ProcessPoolExecutor(4) as ex: print(*ex.map(export, [t_yurek(), t_kac(), t_selale(), t_sakaci(), t_mizrak(), t_disli(), t_dans(), t_kral(), t_santral(), arena_a_tarz('p'), arena_a_tarz('g')]), sep='\n')
        sayfa('arena_tarz.html', 'Yeni arena müzikleri', [('Yeni tarzlar', TARZ), ("Arena 1'in yeni hâlleri", [('a_arena1_p', 'Piyanolu'), ('a_arena1_g', 'Ağır')]), ('Şu an oyunda', [('arena_1', 'Arena 1'), ('arena_3', 'Koşu'), ('arena_4', 'Gece')])]); sys.exit()
    if '--yurek' in sys.argv:
        with ProcessPoolExecutor(3) as ex: print(*ex.map(export, [t_yurek_yeni(k) for k in YUREK]), sep='\n')
        sayfa('yurek_ezgi.html', 'Yürek için yeni ezgi', [('Yeni ezgiler', [('a_yurek_1', '1 Oyunun ezgisi'), ('a_yurek_2', '2 Tezahürat'), ('a_yurek_3', '3 Şarkı')]), ('Eski hâli', [('a_yurek', 'Yürek')])]); sys.exit()
    if '--ezgi' in sys.argv:
        with ProcessPoolExecutor(4) as ex: print(*ex.map(export, [t_mizrak('1'), t_mizrak('2'), arena_c('1'), arena_c('2')]), sep='\n')
        sayfa('mizrak_kosu_ezgi.html', 'Mızrak ve Koşu için yeni ezgiler', [('Mızrak', [('a_mizrak_1', '1 Dörtnala'), ('a_mizrak_2', '2 Kahraman'), ('a_mizrak', 'Şimdiki')]), ('Koşu', [('arena_3_1', '1 Koşar adım'), ('arena_3_2', '2 Tırmanış'), ('arena_3', 'Şimdiki')])]); sys.exit()
    if '--ortak' in sys.argv:
        with ProcessPoolExecutor(3) as ex: print(*ex.map(export, [ev_ortak(), ev_ortak('Can'), cekirdek_ortak()]), sep='\n')
        sayfa('ortak_ezgi.html', 'Oyunun ezgisi: ev ve son boss', [('Ev, yeni ezgi', [('ev_ortak_yumusak', 'Ev, yumuşak'), ('ev_ortak_can', 'Ev, çan sesli')]), ('Son boss, yeni ezgi', [('boss_cekirdek_ortak', 'Son boss')]),
              ('Eski hâlleri', [('ev_1_arena', 'Ev'), ('boss_cekirdek_2', 'Son boss')]), ('Aynı ezgi arenada', [('a_yurek_1', 'Yürek')])]); sys.exit()
    if '--sekiz' in sys.argv: # arenada çalan sekiz müzik
        with ProcessPoolExecutor(4) as ex: print(*ex.map(export, [arena_d(), t_santral(), t_dans(), arena_c('2'), t_yurek_yeni('1'), arena_a_tarz('g'), t_mizrak('1'), t_kac()]), sep='\n')
        sayfa('arena_sekiz.html', 'Arenadaki sekiz müzik', [('Sakin: 1. dalga', [('arena_4', 'Gece'), ('a_santral', 'Santral'), ('a_dans', 'Dans')]), ('Orta: 2. ve 3. dalga', [('arena_3_2', 'Koşu'), ('a_yurek_1', 'Yürek'), ('a_arena1_g', 'Arena 1 Ağır')]),
              ('Sert: 4. dalgadan sonra', [('a_mizrak_1', 'Mızrak'), ('a_kac', 'Kaç')])]); sys.exit()
    if '--boss' in sys.argv:
        with ProcessPoolExecutor(4) as ex: print(*ex.map(export, [dev2(), yarisci2(), mantar2(), vezir2(), cekirdek2()]), sep='\n')
        B = [('dev', 'Dev'), ('yarisci', 'Yarışçı'), ('mantar', 'Mantar'), ('vezir', 'Vezir'), ('cekirdek', 'Çekirdek')]
        sayfa('boss_muzik.html', 'Boss müzikleri', [('Yeni', [(f'boss_{k}_2', a) for k, a in B]), ('Şu an oyunda', [(f'boss_{k}', a) for k, a in B])]); sys.exit()
    with ProcessPoolExecutor(4) as ex: print(*ex.map(export, [ev(), arena_a(), arena_b(), dev(), yarisci(), mantar(), vezir(), cekirdek()]), sep='\n')
    sayfa('muzik.html', 'Müzikler', [('Ev', [('ev', 'Ev')]), ('Arena', [('arena_1', 'Arena 1'), ('arena_2', 'Arena 2')]),
          ("Boss'lar", [('boss_dev', 'Dev'), ('boss_yarisci', 'Yarışçı'), ('boss_mantar', 'Mantar'), ('boss_vezir', 'Vezir'), ('boss_cekirdek', 'Çekirdek')])])
