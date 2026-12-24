# Ses üretmenin ortak parçaları: ton, gürültü, süzgeç, yükseklik eşitleme, wav yazma
import base64, io, math, random, struct, wave
SR = 44100

def tri(p): p %= 1; return 4 * abs(p - 0.5) - 1
def sq(duty): return lambda p: 1.0 if p % 1 < duty else -1.0
def sin(p): return math.sin(2 * math.pi * p)

def tone(f0, f1, dur, wav=tri, vol=1.0, att=0.003, curve=4.0, start=0.0):
    """f0'dan f1'e kayan, sönen ton"""
    n, out, ph = int(dur * SR), [0.0] * int(start * SR), 0.0
    for i in range(n):
        k = i / n
        ph += f0 * (f1 / f0) ** k / SR
        out.append(wav(ph) * vol * min(1, i / (att * SR)) * math.exp(-curve * k) * min(1, (1 - k) * 12))
    return out

def noise(dur, lo, hi, vol=1.0, att=0.002, curve=5.0, start=0.0, seed=1, hold=1):
    """lo-hi arası süzülmüş hışırtı; hold>1 eski konsolun kaba gürültüsü"""
    r, n, out = random.Random(seed), int(dur * SR), [0.0] * int(start * SR)
    a, b, l, h, x = 1 - math.exp(-2 * math.pi * hi / SR), 1 - math.exp(-2 * math.pi * lo / SR), 0.0, 0.0, 0.0
    for i in range(n):
        if i % hold == 0: x = r.uniform(-1, 1)
        l += a * (x - l); h += b * (l - h); k = i / n
        out.append((l - h) * vol * min(1, i / (att * SR)) * math.exp(-curve * k) * min(1, (1 - k) * 12))
    return out

def mix(*parts):
    out = [0.0] * max(map(len, parts))
    for p in parts:
        for i, v in enumerate(p): out[i] += v
    return out

def low(s, f):
    a, y, out = 1 - math.exp(-2 * math.pi * f / SR), 0.0, []
    for v in s: y += a * (v - y); out.append(y)
    return out

def level(s, rms):
    """Seçenekler aynı yükseklikte duyulsun: en güçlü 50 ms'ye göre eşitle"""
    w = int(0.05 * SR)
    best = max(math.sqrt(sum(v * v for v in s[i:i + w]) / w) for i in range(0, max(1, len(s) - w // 2), w // 4))
    g = rms / best; g = min(g, 0.85 / max(map(abs, s)))
    return [v * g for v in s]

def save(s, path):
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v)) * 32767)) for v in s))
    open(path, 'wb').write(b.getvalue())
    return base64.b64encode(b.getvalue()).decode()
