"""코드로 만드는 저작권 걱정 없는 배경음.
make(total, style, seed): style 은 STYLES 중 하나. 릴스마다 다른 장르를 쓰고(최근 3편과 겹치지 않게),
seed 를 바꾸면 같은 장르라도 멜로디·리듬 변주가 달라진다. 기본 lofi 는 기존 곡 그대로.
  lofi       96 BPM  로파이 (EP07)
  pizzicato  108 BPM 현 튕기기·첼레스타·우드블록, 조사·실험 느낌 (단조)
  funk       112 BPM 슬랩 베이스·클라비넷·브라스 스탭
  synthwave  100 BPM 80년대 신스 패드·아르페지오·게이트 스네어
  chiptune   140 BPM 8비트 사각파·삼각파 베이스·노이즈 드럼
  gugak      126 BPM 가야금·장구·꽹과리·피리, 통통 튀는 자진모리 (EP27 새해 인사)
  bossa      132 BPM 나일론 기타 보사 리듬·브러시·업라이트 베이스
"""
import numpy as np, sys, wave
SR = 44100
rng = np.random.default_rng(7)

def t_(n): return np.arange(n) / SR
def env_ad(n, a, d):
    t = t_(n); e = np.minimum(1, t / max(a, 1e-4)); return e * np.exp(-t / d)
def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def lp_fast(x, fc, k=2):  # 일차 저역통과를 벡터로(필터 계수 근사 대신 FFT)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** (2 * k)) ** 0.5, len(x))
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

def kick():
    n = int(0.35 * SR); t = t_(n); f = 50 + 90 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
def snare():
    n = int(0.25 * SR); t = t_(n)
    nz = lp_fast(rng.standard_normal(n), 6000) * np.exp(-t / 0.07)
    return 0.6 * nz + 0.3 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); t = t_(n)
    x = rng.standard_normal(n); x = x - lp_fast(x, 7000)
    return x * np.exp(-t / (0.06 if open_ else 0.015))
def epiano(m, dur):  # 부드러운 전자 피아노
    n = int(dur * SR); t = t_(n); f = mtof(m)
    mod = np.sin(2 * np.pi * f * t) * 1.2 * np.exp(-t / 0.4)
    x = np.sin(2 * np.pi * f * t + mod) + 0.2 * np.sin(2 * np.pi * 2 * f * t)
    return x * env_ad(n, 0.01, 0.9) * (1 - np.clip((t - dur + 0.08) / 0.08, 0, 1))
def bass(m, dur):
    n = int(dur * SR); t = t_(n); f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return np.tanh(1.5 * x) * env_ad(n, 0.005, 0.5) * (1 - np.clip((t - dur + 0.05) / 0.05, 0, 1))
def pluck(m, dur):
    n = int(dur * SR); t = t_(n); f = mtof(m)
    x = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t)
    return lp_fast(x, 2500) * env_ad(n, 0.003, 0.18)

def reverb(x, sec=1.6, mix=0.22):
    n = int(sec * SR); ir = rng.standard_normal(n) * np.exp(-t_(n) / (sec / 5))
    ir = lp_fast(ir, 4000); ir /= np.abs(ir).sum() ** 0.5 * 8
    N = 1 << int(np.ceil(np.log2(len(x) + n)))
    w = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return x + mix * w / (np.abs(w).max() + 1e-9) * np.abs(x).max()

def make_lofi(total, bpm=96, seed=0):
    beat = 60 / bpm; bar = 4 * beat
    L = int((total + 2) * SR)
    drums = np.zeros(L); keys = np.zeros(L); bs = np.zeros(L); lead = np.zeros(L)
    def put(buf, sig, t, g=1.0):
        s = int(t * SR); e = min(L, s + len(sig))
        if s < L: buf[s:e] += sig[:e - s] * g
    # 코드: Fmaj9 - Em7 - Dm9 - G13sus (밝고 편한 진행)
    chords = [[53, 57, 60, 64, 67], [52, 55, 59, 62, 66], [50, 53, 57, 60, 64], [55, 57, 60, 62, 65]]
    roots = [41, 40, 38, 43]
    melody = [[72, None, 69, 67], [71, None, 67, None], [69, 72, None, 74], [72, None, None, None]]
    nbars = int(np.ceil(total / bar)) + 1
    K, S, H, HO = kick(), snare(), hat(), hat(True)
    for b in range(nbars):
        t0 = b * bar; ci = b % 4
        intro = t0 < 1 * bar
        for k, m in enumerate(chords[ci]):  # 코드는 반박자 늦게 스윙
            put(keys, epiano(m, bar * 0.95), t0 + 0.012 * k, 0.16)
        put(keys, epiano(chords[ci][2] + 12, beat), t0 + 2.5 * beat, 0.08)
        if not intro:
            put(bs, bass(roots[ci], beat * 1.4), t0, 0.5)
            put(bs, bass(roots[ci], beat * 0.45), t0 + 1.75 * beat, 0.35)
            put(bs, bass(roots[ci] + 7, beat * 0.9), t0 + 2.5 * beat, 0.4)
            for st in range(8):  # 8분음표 하이햇, 스윙
                tt = t0 + st * beat / 2 + (0.06 * beat if st % 2 else 0)
                put(drums, HO if st == 7 else H, tt, 0.13 if st % 2 else 0.2)
            put(drums, K, t0, 0.9); put(drums, K, t0 + 2.5 * beat, 0.7)
            if b % 2: put(drums, K, t0 + 3.25 * beat, 0.45)
            put(drums, S, t0 + beat, 0.45); put(drums, S, t0 + 3 * beat, 0.45)
        else:
            put(drums, H, t0 + beat, 0.08); put(drums, H, t0 + 3 * beat, 0.08)
        if b >= 4 and b % 8 >= 4:  # 중간중간 짧은 멜로디
            for q, m in enumerate(melody[ci]):
                if m: put(lead, pluck(m, beat * 0.9), t0 + q * beat, 0.22)
    keys = lp_fast(keys, 3200)
    mix = drums * 0.9 + reverb(keys, 1.8, 0.35) + bs * 0.8 + reverb(lead, 1.4, 0.4)
    # 로파이 질감: 약한 테이프 흔들림 대신 잡음 한 겹
    mix += lp_fast(rng.standard_normal(L), 3000) * 0.004
    mix = np.tanh(mix * 1.2)
    mix = mix[:int(total * SR)]
    fi, fo = int(0.8 * SR), int(2.0 * SR)
    mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
    return mix / np.abs(mix).max() * 0.9

# ---------------- 다른 장르들 ----------------
def pluck2(m, dur, bright=1.0, decay=0.6):
    """현 튕기는 소리: 배음마다 감쇠를 다르게 (카플러스-스트롱 근사, 벡터 연산)"""
    n = int(dur * SR); t = t_(n); f = mtof(m); x = np.zeros(n)
    for h in range(1, 9):
        if f * h > 9000: break
        x += np.sin(2 * np.pi * f * h * t + h) / h ** (1.6 / bright) * np.exp(-t * h ** 0.9 / decay * 3)
    return x * env_ad(n, 0.002, 10) * (1 - np.clip((t - dur + 0.02) / 0.02, 0, 1))
def bell(m, dur):
    n = int(dur * SR); t = t_(n); f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4.07 * t) * np.exp(-t / 0.15) + 0.2 * np.sin(2 * np.pi * f * 2.76 * t)
    return x * env_ad(n, 0.002, 0.7)
def wood(f0=1100):
    n = int(0.06 * SR); t = t_(n)
    return np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.012) + 0.3 * np.sin(2 * np.pi * f0 * 2.6 * t) * np.exp(-t / 0.006)
def shaker():
    n = int(0.07 * SR); t = t_(n); x = rng.standard_normal(n)
    x = x - lp_fast(x, 5000)
    return x * np.sin(np.pi * np.clip(t / 0.07, 0, 1)) ** 2
def snap():
    n = int(0.12 * SR); t = t_(n); x = lp_fast(rng.standard_normal(n), 5000) - lp_fast(rng.standard_normal(n), 1200)
    return x * np.exp(-t / 0.03)
def saw(m, dur, det=0.0, n_h=24):
    n = int(dur * SR); t = t_(n); f = mtof(m) * (1 + det); x = np.zeros(n)
    for h in range(1, n_h):
        if f * h > 12000: break
        x += np.sin(2 * np.pi * f * h * t) / h
    return x
def pad(chord, dur):
    n = int(dur * SR); t = t_(n); x = np.zeros(n)
    for m in chord:
        for d in (-0.006, 0.0, 0.007):
            x += saw(m, dur, d, 10)
    x = lp_fast(x, 1800)
    a = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
    return x * a / (len(chord) * 3)
def square(m, dur, duty=0.5):
    n = int(dur * SR); t = t_(n); f = mtof(m)
    ph = (f * t) % 1
    return np.where(ph < duty, 1.0, -1.0) * (1 - np.clip((t - dur + 0.01) / 0.01, 0, 1))
def tri(m, dur):
    n = int(dur * SR); t = t_(n); f = mtof(m); ph = (f * t) % 1
    return (4 * np.abs(ph - 0.5) - 1) * (1 - np.clip((t - dur + 0.01) / 0.01, 0, 1))
def noise_hit(dur, fc, d):
    n = int(dur * SR); t = t_(n); x = rng.standard_normal(n)
    return (x - lp_fast(x, fc)) * np.exp(-t / d)
def clav(m, dur):
    n = int(dur * SR); t = t_(n)
    x = square(m, dur, 0.25)
    return lp_fast(x, 2600) * env_ad(n, 0.002, 0.09)
def slap(m, dur):
    n = int(dur * SR); t = t_(n); f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.04)
    return np.tanh(2 * x) * env_ad(n, 0.002, 0.22)


def _scale_line(rs, scale, nbars, beat, seed_shift, density):
    """마디마다 짧은 동기(모티프)를 만들고 조금씩 변주"""
    motif = [rs.choice(scale) if rs.random() < density else None for _ in range(8)]
    out = []
    for b in range(nbars):
        m = list(motif)
        if b % 4 == 3:
            m = [x if rs.random() < 0.5 else None for x in m]
        elif b % 2 == 1:
            i = rs.integers(0, 8); m[i] = rs.choice(scale)
        out.append(m)
    return out


def make_gugak(total, seed=0, bpm=126):
    """통통 튀는 국악풍: 가야금 뜯기(평조 다섯 음)·장구·꽹과리·소고, 피리 한 가락. 12/8 자진모리."""
    rs = np.random.default_rng(seed); beat = 60 / bpm; e8 = beat / 3; bar = 4 * beat
    L = int((total + 2) * SR); mel, dr, lo, pi = (np.zeros(L) for _ in range(4))
    def put(buf, sig, t, g=1.0):
        s = int(t * SR); e = min(L, s + len(sig))
        if 0 <= s < L: buf[s:e] += sig[:e - s] * g
    def gaya(m, d):            # 가야금: 튕긴 뒤 음이 살짝 휘어 올랐다 떨림(농현)
        n = int(d * SR); t = t_(n); f = mtof(m) * (1 + .018 * np.exp(-t / .03) + .006 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - .12) / .1, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(n)
        for h in range(1, 12):
            if mtof(m) * h > 9000: break
            x += np.sin(h * ph + h * .7) / h ** 1.05 * np.exp(-t * h ** .85 / .28)
        return x * env_ad(n, .0015, 9) * (1 - np.clip((t - d + .03) / .03, 0, 1))
    def kung():                # 장구 북편 '쿵'
        n = int(.35 * SR); t = t_(n); f = 95 + 60 * np.exp(-t / .02)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .11) + lp_fast(rng.standard_normal(n), 900) * np.exp(-t / .015) * .8
    def tak():                 # 채편 '덕'
        n = int(.12 * SR); t = t_(n)
        return np.sin(2 * np.pi * 620 * t) * np.exp(-t / .022) + noise_hit(.12, 1800, .012) * .7
    def kkwaeng():             # 꽹과리
        n = int(.22 * SR); t = t_(n)
        return sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((1180, 1730, 2390, 3310, 4120))) * np.exp(-t / .045) / 5
    def piri(m, d):            # 피리풍
        n = int(d * SR); t = t_(n); f = mtof(m) * (1 - .05 * np.exp(-t / .035) + .010 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .15) / .15, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
        x = sum(np.sin(h * ph) / h ** (.9 if h % 2 else 1.5) for h in range(1, 9))
        return x * np.minimum(1, t / .025) * np.clip((d - t) / .06, 0, 1) * .4
    # 솔 음계(평조): D E G A B
    tune = [[(0, 74, 2), (2, 71, 1), (3, 69, 2), (5, 71, 1), (6, 74, 1), (7, 76, 1), (8, 74, 1), (9, 71, 3)], [(0, 69, 1), (1, 71, 1), (2, 69, 1), (3, 67, 2), (5, 64, 1), (6, 67, 3), (9, 62, 2)],
            [(0, 74, 1), (1, 76, 1), (2, 79, 1), (3, 76, 2), (5, 74, 1), (6, 76, 1), (7, 74, 1), (8, 71, 1), (9, 69, 3)], [(0, 71, 2), (2, 69, 1), (3, 67, 2), (5, 69, 1), (6, 67, 2), (8, 64, 1), (9, 67, 3)]]
    root = [43, 40, 43, 38]
    for b in range(int(np.ceil(total / bar)) + 1):
        t0 = b * bar; k = b % 4
        for st, m, d in tune[k]:
            put(mel, gaya(m, max(.35, d * e8 + .25)), t0 + st * e8 + rs.uniform(0, .006), .50)
            if d >= 2 and rs.random() < .6: put(mel, gaya(m - 12, .4), t0 + (st + 1) * e8, .22)
        for st, dm in ((0, 0), (3, 7), (6, 12), (9, 7)):
            put(lo, bass(root[k] + dm - (12 if root[k] + dm > 50 else 0), e8 * 2.2), t0 + st * e8, .42)
        for st, kind, g_ in ((0, "k", 1), (0, "t", .5), (2, "t", .45), (3, "k", .7), (5, "t", .7), (6, "k", .85), (6, "t", .4), (8, "t", .7), (9, "k", .5), (9, "t", .4), (10, "t", .4), (11, "t", .6)):
            put(dr, kung() if kind == "k" else tak(), t0 + st * e8, g_ * (.55 if kind == "k" else .30))
        for st, g_ in ((0, 1), (3, .5), (5, .5), (6, .8), (9, .5), (11, .5)): put(dr, kkwaeng(), t0 + st * e8, .16 * g_)
        if b % 4 in (2, 3) or b >= 10:
            for st, m, d in tune[k]:
                if d >= 2: put(pi, piri(m + (0 if m > 70 else 12), d * e8 * .95), t0 + st * e8, .20)
    mix = reverb(mel, 1.1, .22) + lo * .75 + reverb(dr, .8, .14) + reverb(pi, 1.3, .3)
    mix = np.tanh(mix * 1.1)[:int(total * SR)]
    fo = int(.7 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
    return mix / np.abs(mix).max() * .9


def make_style(total, style, seed=0):
    rs = np.random.default_rng(seed + 101)
    cfg = {
        "pizzicato": dict(bpm=108, chords=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], roots=[45, 41, 38, 40],
                          scale=[69, 71, 72, 74, 76, 77, 79, 81]),
        "funk": dict(bpm=112, chords=[[52, 55, 59, 62], [52, 55, 59, 62], [57, 60, 64, 67], [55, 59, 62, 65]], roots=[40, 40, 45, 43],
                     scale=[64, 67, 69, 71, 74, 76]),
        "synthwave": dict(bpm=100, chords=[[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]], roots=[38, 34, 41, 36],
                          scale=[62, 64, 65, 67, 69, 72, 74]),
        "chiptune": dict(bpm=140, chords=[[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]], roots=[48, 45, 41, 43],
                         scale=[72, 74, 76, 79, 81, 84]),
        "bossa": dict(bpm=132, chords=[[50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 59], [57, 61, 64, 67]], roots=[38, 43, 36, 45],
                      scale=[69, 71, 72, 74, 76, 77, 79]),
    }[style]
    bpm = cfg["bpm"]; beat = 60 / bpm; bar = 4 * beat
    L = int((total + 3) * SR)
    dr, ky, bs, ld = (np.zeros(L) for _ in range(4))
    def put(buf, sig, t, g=1.0):
        s_ = int(t * SR); e = min(L, s_ + len(sig))
        if 0 <= s_ < L: buf[s_:e] += sig[:e - s_] * g
    nbars = int(np.ceil(total / bar)) + 1
    mel = _scale_line(rs, cfg["scale"], nbars, beat, seed, 0.55)
    K, S_, H = kick(), snare(), hat()
    for b in range(nbars):
        t0 = b * bar; ci = b % 4; ch = cfg["chords"][ci]; r = cfg["roots"][ci]
        intro = b == 0
        if style == "pizzicato":
            for q in range(8):   # 현 튕기기 8분음표 아르페지오
                m = ch[(q * 2 + (q // 4)) % len(ch)] + (12 if q % 4 == 3 else 0)
                put(ky, pluck2(m, beat * 0.6, 0.8, 0.35), t0 + q * beat / 2, 0.22 if q % 2 == 0 else 0.15)
            if not intro:
                put(bs, pluck2(r, beat, 0.5, 0.5), t0, 0.55); put(bs, pluck2(r + 7, beat, 0.5, 0.5), t0 + 2 * beat, 0.45)
                put(bs, pluck2(r + 12, beat * 0.5, 0.5, 0.4), t0 + 3.5 * beat, 0.3)
                for q in range(16):
                    if q % 4 in (0, 3) or rs.random() < 0.15:
                        put(dr, wood(1300 if q % 4 == 0 else 900), t0 + q * beat / 4, 0.18)
                    put(dr, shaker(), t0 + q * beat / 4, 0.06 if q % 2 else 0.1)
                put(dr, K, t0, 0.55); put(dr, snap(), t0 + beat, 0.35); put(dr, snap(), t0 + 3 * beat, 0.35)
            if b >= 2 and b % 8 in (2, 3, 6, 7):
                for q, m in enumerate(mel[b]):
                    if m: put(ld, bell(m + 12, beat * 1.2), t0 + q * beat / 2, 0.16)
        elif style == "funk":
            for q in range(16):
                if q in (2, 6, 10, 11, 14):
                    put(ky, clav(ch[q % len(ch)] + 12, beat * 0.25), t0 + q * beat / 4, 0.22)
            if not intro:
                for q, iv in [(0, 0), (3, 12), (6, 0), (7, 10), (10, 7), (12, 12), (14, 10)]:
                    put(bs, slap(r + iv, beat * 0.4), t0 + q * beat / 4, 0.5)
                for q in range(16):
                    put(dr, H, t0 + q * beat / 4, 0.16 if q % 2 == 0 else 0.08)
                for q in (0, 6, 10):
                    put(dr, K, t0 + q * beat / 4, 0.85)
                put(dr, S_, t0 + beat, 0.55); put(dr, S_, t0 + 3 * beat, 0.55)
            if b % 4 == 3:   # 브라스 스탭
                for m in ch:
                    put(ld, lp_fast(saw(m + 12, beat * 0.3), 3000) * env_ad(int(beat * 0.3 * SR), 0.01, 0.12), t0 + 3.5 * beat, 0.07)
        elif style == "synthwave":
            put(ky, pad(ch, bar), t0, 0.5)
            for q in range(16):
                m = ch[q % 3] + 12 * (1 + (q // 3) % 2)
                put(ld, lp_fast(square(m, beat / 4 * 0.9, 0.3), 3500) * env_ad(int(beat / 4 * 0.9 * SR), 0.003, 0.08), t0 + q * beat / 4, 0.07)
            if not intro:
                for q in range(8):
                    put(bs, lp_fast(saw(r, beat / 2 * 0.9), 900) * env_ad(int(beat / 2 * 0.9 * SR), 0.003, 0.2), t0 + q * beat / 2, 0.25)
                put(dr, K, t0, 0.9); put(dr, K, t0 + 2 * beat, 0.9)
                gs = reverb(S_, 0.5, 0.8)
                put(dr, gs, t0 + beat, 0.5); put(dr, gs, t0 + 3 * beat, 0.5)
                for q in range(8):
                    put(dr, H, t0 + q * beat / 2, 0.1)
        elif style == "chiptune":
            for q in range(8):
                put(ky, square(ch[q % 3] + 12, beat / 2 * 0.5, 0.25), t0 + q * beat / 2, 0.05)
            if not intro:
                for q in range(8):
                    put(bs, tri(r + (12 if q % 2 else 0), beat / 2 * 0.9), t0 + q * beat / 2, 0.3)
                put(dr, kick(), t0, 0.7); put(dr, kick(), t0 + 2 * beat, 0.7)
                put(dr, noise_hit(0.15, 1500, 0.05), t0 + beat, 0.4); put(dr, noise_hit(0.15, 1500, 0.05), t0 + 3 * beat, 0.4)
                for q in range(8):
                    put(dr, noise_hit(0.03, 7000, 0.01), t0 + q * beat / 2, 0.12)
            if b >= 1:
                for q, m in enumerate(mel[b]):
                    if m: put(ld, square(m, beat / 2 * 0.85, 0.5), t0 + q * beat / 2, 0.06)
        elif style == "bossa":
            for q in [0, 3, 6, 10, 13]:   # 보사 기타 리듬
                for k, m in enumerate(ch):
                    put(ky, pluck2(m, beat * 0.9, 0.7, 0.5), t0 + q * beat / 4 + 0.008 * k, 0.1)
            if not intro:
                put(bs, pluck2(r, beat * 1.4, 0.4, 0.8), t0, 0.5); put(bs, pluck2(r + 7, beat * 0.9, 0.4, 0.8), t0 + 1.5 * beat, 0.4)
                put(bs, pluck2(r + 7, beat * 1.4, 0.4, 0.8), t0 + 2 * beat, 0.45); put(bs, pluck2(r, beat * 0.9, 0.4, 0.8), t0 + 3.5 * beat, 0.4)
                for q in range(16):
                    put(dr, shaker(), t0 + q * beat / 4, 0.07 if q % 2 else 0.11)
                for q in (0, 3, 6, 10, 12):
                    put(dr, wood(1800), t0 + q * beat / 4, 0.12)
                put(dr, K, t0, 0.4); put(dr, K, t0 + 2.5 * beat, 0.3)
            if b >= 2 and b % 8 >= 4:
                for q, m in enumerate(mel[b]):
                    if m: put(ld, epiano(m, beat * 0.8), t0 + q * beat / 2, 0.12)
    mix = dr * 0.9 + reverb(ky, 1.6, 0.3) + bs * 0.8 + reverb(ld, 1.6, 0.4)
    mix = np.tanh(mix * 1.2)[:int(total * SR)]
    fi, fo = int(0.8 * SR), int(2.0 * SR)
    mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
    return mix / (np.abs(mix).max() + 1e-9) * 0.9


STYLES = ["lofi", "pizzicato", "funk", "synthwave", "chiptune", "bossa", "gugak", "epic"]


def make_epic(total, seed=0, bpm=144):
    """웅장한 예고편풍 (볼링 인커전). 낮은 현 오스티나토 + 큰북 + 금관풍 화음 + 합창풍 패드. 라단조, 한 마디 1.667초, 10초 = 6마디.
    멜로디는 새로 만든 것이고 특정 영화 음악을 옮기지 않았다."""
    rs = np.random.default_rng(seed + 9); beat = 60 / bpm; L_ = int((total + 4) * SR); st, br, dr, ch = (np.zeros(L_) for _ in range(4))

    def put(buf, x, t, g=1.0):
        a = int(t * SR); e = min(L_, a + len(x))
        if 0 <= a < L_: buf[a:e] += x[:e - a] * g

    def bow(m, d, g=1.0):                          # 짧게 긋는 낮은 현
        n = int(SR * d); t = np.arange(n) / SR; x = np.zeros(n)
        for det in (-.07, .0, .08):
            f = mtof(m + det); x += sum(np.sin(2 * np.pi * f * k * t + rs.uniform(0, 6)) / k * np.exp(-k * .10) for k in range(1, 16))
        return x * np.minimum(1, t / .008) * np.exp(-t / (d * .55)) * .10 * g

    def brass(ns, d, g=1.0):                       # 금관풍: 배음이 서서히 열림
        n = int(SR * d); t = np.arange(n) / SR; x = np.zeros(n); o = np.minimum(1, t / .16) * np.exp(-t / (d * .75))
        for m in ns:
            for det in (-.06, .05):
                f = mtof(m + det); x += sum(np.sin(2 * np.pi * f * k * t + rs.uniform(0, 6)) / k * o ** (1 + k * .16) for k in range(1, 18))
        return np.tanh(x * .11 * g) * np.clip((d - t) / .15, 0, 1) * .8

    def taiko(g=1.0, f0=62):
        n = int(SR * 1.0); t = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(f0 + 74 * np.exp(-t / .025)) / SR) * np.exp(-t / .22); k = rs.standard_normal(n) * np.exp(-t / .012); return (x + .35 * lp_fast(k, 1800)) * g * .8

    def choir(ns, d, g=1.0):
        n = int(SR * d); t = np.arange(n) / SR; x = np.zeros(n)
        for m in ns:
            for j in range(4):
                f = mtof(m + rs.uniform(-.13, .13)); v = 2 * np.pi * f * t + .35 * np.sin(2 * np.pi * rs.uniform(4.6, 5.8) * t + j)
                for k in range(1, 12):
                    fk = f * k; a = np.exp(-((fk - 640) / 260) ** 2) + .7 * np.exp(-((fk - 1080) / 320) ** 2) + .18 * np.exp(-((fk - 2700) / 600) ** 2) + .06; x += a / k ** .5 * np.sin(k * v)
        return x * np.minimum(1, t / .30) * np.clip((d - t) / .4, 0, 1) * .020 * g
    bar = 4 * beat; prog = [(38, (50, 57, 62)), (38, (50, 57, 65)), (34, (46, 53, 58)), (36, (48, 55, 60)), (38, (50, 57, 62)), (39, (51, 58, 63))]      # Dm Dm Bb C Dm Eb
    for b in range(int(np.ceil(total / bar)) + 1):
        r, c = prog[b % 6]; t0 = b * bar; inten = .55 + .45 * min(1, (b % 6) / 4.0)
        for q in range(16 if b % 6 >= 3 else 8):   # 뒤로 갈수록 두 배 촘촘하게
            step = bar / (16 if b % 6 >= 3 else 8); m = r + (0, 0, 12, 0, 0, 7, 0, 12)[q % 8]; put(st, bow(m, step * 1.5, 1.25 if q % 4 == 0 else .85), t0 + q * step, inten)
        put(br, brass((r, r + 7, *c), bar * 1.05, 1.0), t0, .9 * inten); put(ch, choir([x + 12 for x in c], bar * 1.15), t0, inten * 1.1)
        hits = [(0, 1.0), (1.5, .6), (2, .85), (3, .7), (3.5, .6)] if b % 6 < 3 else [(0, 1), (.5, .55), (1, .8), (1.5, .6), (2, .95), (2.5, .6), (3, .85), (3.25, .6), (3.5, .75), (3.75, .7)]
        for h, g in hits:
            put(dr, taiko(g, 62 if h in (0, 2) else 84), t0 + h * beat, 1.0)
    x = st * 1.05 + br * .75 + dr * .95 + ch * .9; x = reverb(x, 2.4, .30)[:int(total * SR)]; x = np.tanh(x / (np.abs(x).max() + 1e-9) * 1.9); return x / (np.abs(x).max() + 1e-9) * .86


def make(total, style="lofi", seed=0):
    if style == "epic":
        return make_epic(total, seed)
    if style == "lofi":
        return make_lofi(total)
    if style == "gugak":
        return make_gugak(total, seed)
    return make_style(total, style, seed)


if __name__ == "__main__":
    total = float(sys.argv[1]); out = sys.argv[2]
    x = make(total, sys.argv[3] if len(sys.argv) > 3 else "lofi", int(sys.argv[4]) if len(sys.argv) > 4 else 0)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
