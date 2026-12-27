"""영화 예고편풍 웅장한 곡 (코드 합성, 외부 음원 없음). EP.27 새해 인사용.
72 BPM, 한 마디 3.333초. audio.json: {"track": "epic", "duration": 27.3, "crest": 10.0, "hit": 13.333}
  0~6.7   낮은 현 지속음 + 바람
  6.7~10  현 스타카토 + 큰북이 점점 빨라지고 커짐 → crest 에서 터짐
  10~13.3 넓게 열린 화음, 곧 숨을 멈춤 → hit 에서 금관·합창·심벌·팀파니
  16.7~   행진하듯 이어지다 20.0 에 마지막 화음, 23.3 종소리 한 번, 긴 여운
"""
import json
import sys
import wave

import numpy as np

SR = 44100
rng = np.random.default_rng(27)
B = 60 / 72
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"])}


def hz(n):
    return 440 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)


def T(d):
    return np.arange(int(SR * d)) / SR


def filt(x, lo=0, hi=None, k=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    if hi: X = X / np.sqrt(1 + (f / hi) ** (2 * k))
    if lo: X = X / np.sqrt(1 + (lo / f) ** (2 * k))
    return np.fft.irfft(X, len(x))


def adsr(t, d, a, r):
    """a 초에 걸쳐 올라가고, d 초에 놓은 뒤 r 초에 걸쳐 사라짐"""
    up = np.clip(t / a, 0, 1); up = up * up * (3 - 2 * up)
    return up * np.where(t > d, np.exp(-(t - d) / (r / 3)), 1.0)


def tone(f, d, a, r, fc, players=4, det=5.0, vib=.004, tilt=1.0, form=None, swell=0.0, tail=None):
    """배음 합성 합주: 연주자마다 음높이·떨림이 조금씩 다르고, 세기에 따라 음색이 밝아진다. 스테레오."""
    t = T(d + (tail or r) + .05); e = adsr(t, d, a, r) * (1 + swell * np.clip(t / d, 0, 1))
    out = np.zeros((2, len(t)))
    K = int(min(26, 9000 / f))
    br = fc * (.35 + .65 * np.clip(e, 0, 1.4))
    for p in range(players):
        c = 2 ** (rng.normal(0, det) / 1200)
        v = vib * np.clip(t / .6, 0, 1) * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.uniform(0, 6))
        drift = .0012 * np.sin(2 * np.pi * rng.uniform(.2, .6) * t + rng.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f * c * (1 + v + drift)) / SR + rng.uniform(0, 6)
        s = np.zeros(len(t))
        for k in range(1, K + 1):
            w = k ** -tilt
            if form:
                fk = k * f
                w = sum(g * np.exp(-((fk - F) / bw) ** 2) for F, bw, g in form) + .06 / k
            s += w * np.exp(-k * f / br) * np.sin(k * ph + (p * k) % 3)
        pan = (p + .5) / players * .8 + .1
        dl = int(rng.uniform(0, .018) * SR); s = np.concatenate([np.zeros(dl), s[:len(s) - dl]])
        out[0] += s * np.cos(pan * np.pi / 2); out[1] += s * np.sin(pan * np.pi / 2)
    return out * e / np.sqrt(players)


def strings(n, d, a=.5, r=.8, fc=2200, **k): return tone(hz(n), d, a, r, fc, 6, 7, .005, 1.0, **k)
def brass(n, d, a=.07, r=.6, fc=3000, **k): return tone(hz(n), d, a, r, fc, 4, 4, .003, .62, **k)
AH = [(700, 160, 1.0), (1120, 200, .65), (2650, 350, .22), (300, 200, .5)]
OH = [(430, 140, 1.0), (820, 180, .45), (2500, 350, .10), (250, 160, .6)]
def choir(n, d, a=.35, r=1.2, f=AH, **k): return tone(hz(n), d, a, r, 7000, 7, 11, .007, 1.0, form=f, **k)


def st(x, pan=.5):
    return np.stack([x * np.cos(pan * np.pi / 2), x * np.sin(pan * np.pi / 2)]) * 1.414


def taiko(vel=1.0, f0=62, pan=.5):
    t = T(1.6); f = f0 * (1 + 1.1 * np.exp(-t / .028))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (.30 + .15 * vel))
    m2 = np.sin(2 * np.pi * np.cumsum(f * 1.59) / SR) * np.exp(-t / .13) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2.3) / SR) * np.exp(-t / .07) * .35
    slap = filt(rng.normal(size=len(t)), 180, 1400 + 2600 * vel) * np.exp(-t / .022) * 1.5
    rattle = filt(rng.normal(size=len(t)), 90, 420) * np.exp(-t / .14) * .9
    return st(np.tanh((body * 1.3 + m2 + slap * (.7 + .8 * vel) + rattle) * (1 + vel)) * vel * .6, pan)


def timp(n, vel=1.0, pan=.4):
    t = T(2.6); f = hz(n)
    x = sum(a * np.sin(2 * np.pi * f * m * (1 + .015 * np.exp(-t / .05)) * t) * np.exp(-t / d)
            for m, a, d in ((1, 1, .95), (1.504, .6, .7), (1.742, .25, .4), (2.0, .4, .55), (2.44, .2, .35), (.5, .3, .3)))
    return st((x + filt(rng.normal(size=len(t)), 100, 900) * np.exp(-t / .03)) * vel * .45, pan)


def boom(vel=1.0):
    """화면을 때리는 아주 낮은 충격음 (휴대폰에서도 들리게 배음을 섞음)"""
    t = T(3.6); f = 31 + 62 * np.exp(-t / .10)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .95)
    x = np.tanh(x * 2.6) * .8 + filt(rng.normal(size=len(t)), 60, 260) * np.exp(-t / .35) * 1.3
    return st(x * vel * .75)


def crash(vel=1.0, d=4.2):
    t = T(d); o = []
    for _ in (0, 1):
        x = filt(rng.normal(size=len(t)), 3200, 13000) * np.exp(-t / .95) + filt(rng.normal(size=len(t)), 900, 5000) * np.exp(-t / .35) * .7
        for _k in range(26):
            f = rng.uniform(1700, 9000); x += .06 * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / rng.uniform(.3, 1.4))
        o.append(x)
    return np.stack(o) * vel * .42


def swell(d, vel=1.0):
    t = T(d); u = t / d
    x = [filt(rng.normal(size=len(t)), 1800, 11000) * u ** 3.2 for _ in (0, 1)]
    return np.stack(x) * vel * .40


def riser(d):
    t = T(d); u = t / d
    f = 110 * 2 ** (2.0 * u ** 1.6)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * c) / SR + c) for c in (1, 1.006, 1.5, 1.993, 2.01)) * u ** 2.4
    return st(x * .11)


def bell(n, vel=1.0):
    t = T(6.5); f = hz(n)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / d) for m, a, d in
            ((.5, .5, 3.4), (1, 1, 2.8), (1.19, .45, 1.9), (1.5, .3, 1.6), (2, .7, 1.7), (2.52, .28, 1.0), (3.01, .25, .8), (4.1, .15, .5), (5.4, .1, .3)))
    return st(x * np.clip(t / .002, 0, 1) * vel * .28, .55)


def wind(total):
    t = T(total); o = []
    for s in (0, 1):
        n = rng.normal(size=len(t))
        g = .5 + .5 * np.interp(t, np.linspace(0, total, 26), rng.random(26))
        o.append(filt(n, 220, 700) * g + filt(n, 900, 2600) * g ** 3 * .45)
    e = np.interp(t, [0, .8, 6, 9.6, 10.2, 13, 13.4, 17, 24, total], [0, .9, 1, .75, .55, .3, .22, .35, .45, 0])
    return np.stack(o) * e * .15


def reverb(x, sec=3.6, mix=.36, dark=4200):
    n = int(sec * SR); t = np.arange(n) / SR; pre = int(.024 * SR); o = []
    N = 1 << int(np.ceil(np.log2(x.shape[1] + n + pre)))
    for ch in (0, 1):
        r = rng.normal(size=n)
        ir = filt(r, 160, dark) * np.exp(-t / (sec / 6.0)) + filt(r, 160, 1300) * np.exp(-t / (sec / 3.9)) * .55
        ir = np.concatenate([np.zeros(pre), ir]); ir /= np.sqrt((ir ** 2).sum())
        src = x[ch] * .8 + x[1 - ch] * .2
        o.append(np.fft.irfft(np.fft.rfft(src, N) * np.fft.rfft(ir, N), N)[:x.shape[1]])
    return x + mix * np.stack(o)


def make(spec):
    total, C, H = spec["duration"], spec["crest"], spec["hit"]
    L = int(SR * total); dry, drum = np.zeros((2, L)), np.zeros((2, L))

    def put(bus, x, at, g=1.0):
        s = int(at * SR)
        if s < 0: x = x[:, -s:]; s = 0
        e = min(L, s + x.shape[1])
        if e > s: bus[:, s:e] += x[:, :e - s] * g

    def chord(fn, notes, at, d, g, **k):
        for n in notes: put(dry, fn(n, d, **k), at, g / np.sqrt(len(notes)))
    A0 = C - 4 * B                                     # 능선 오르기 시작 마디
    # 1) 새벽: 낮은 지속음
    chord(strings, ["D1", "D2", "A2"], 0, A0 + .4, .62, a=2.6, r=1.6, fc=700, swell=.5)
    chord(strings, ["F3", "A3"], 2 * B, A0 - 2 * B, .34, a=2.4, r=1.2, fc=1900, swell=.8)
    chord(strings, ["D4"], 4 * B, 2 * B, .22, a=1.0, r=1.2, fc=2400); chord(strings, ["E4"], 6 * B, 2 * B, .24, a=.7, r=1.0, fc=2600)
    chord(choir, ["D3", "A3"], 4 * B, 4 * B, .22, a=2.2, f=OH)
    put(drum, boom(.45), 0.05); put(drum, boom(.55), 4 * B); put(drum, taiko(.35, 55), 6 * B); put(drum, taiko(.45, 55), 7 * B)
    # 2) 능선: 현 스타카토 + 북 가속
    for i in range(16):
        bar = i // 8; v = .34 + .66 * i / 15
        lo, hi = (("Bb1", "Bb2"), ("C2", "C3"))[bar]
        mid = (("D3", "F3", "D3", "Bb2"), ("E3", "G3", "E3", "C3"))[bar][i % 4]
        for n in (lo, hi, mid): put(dry, strings(n, .12, a=.012, r=.22, fc=1500 + 2200 * v), A0 + i * B / 4, .52 * v)
    chord(strings, ["Bb2", "F3", "Bb3", "D4"], A0, 2 * B, .40, a=.7, fc=1800, swell=.4)
    chord(strings, ["C3", "G3", "C4", "E4"], A0 + 2 * B, 2 * B, .52, a=.4, fc=2600, swell=.7)
    chord(brass, ["Bb2", "F3"], A0, 2 * B, .30, a=.5, fc=1100, swell=.6); chord(brass, ["C3", "G3"], A0 + 2 * B, 2 * B - .05, .42, a=.4, fc=1700, swell=.9)
    hits = [0, 1, 1.5, 2, 2.25, 2.5, 2.75] + list(np.arange(3, 4, 1 / 6))
    for q in hits:
        v = .42 + .55 * (q / 4) ** 1.3
        put(drum, taiko(v, 60 + 10 * (len(hits) % 2), .35 + .3 * rng.random()), A0 + q * B, .85)
    for i, tt in enumerate(np.arange(A0 + 2 * B, C - .02, .062)):   # 팀파니 굴림
        put(drum, timp("C2", .12 + .42 * ((tt - A0 - 2 * B) / (2 * B)) ** 2), tt, .6)
    put(dry, swell(2.6 * B, .9), C - 2.6 * B)
    # 3) 꼭대기: 확 열리는 화음
    put(drum, boom(.95), C); put(drum, taiko(1.0, 56), C); put(drum, timp("D2", .9), C); put(drum, crash(.62), C)
    gap = H - .42                                      # hit 직전 숨 멈춤
    d3 = gap - C
    chord(strings, ["D2", "A2", "D3", "A3", "D4", "E4", "A4"], C, d3, .62, a=.05, r=.35, fc=2900)
    chord(brass, ["D3", "A3", "D4"], C, 1.7 * B, .50, a=.05, r=1.0, fc=2300)
    chord(choir, ["D3", "A3", "D4", "E4"], C + .1, d3 - .1, .42, a=.5, r=.35, f=OH, swell=.5)
    put(dry, strings("A5", d3 - .4, a=1.2, r=.3, fc=5000, swell=1.0), C + .4, .16)
    for q, v in ((1.5, .5), (2, .55), (2.5, .6), (2.75, .7), (3, .8), (3.17, .85), (3.33, .95)): put(drum, taiko(v, 58), C + q * B, .8)
    put(dry, riser(gap - C - B), C + B, 1.0); put(dry, swell(gap - C - 1.2 * B, .8), C + 1.2 * B)
    # 4) 해가 드러남: 전부
    put(drum, boom(1.25), H); put(drum, taiko(1.0, 52, .4), H); put(drum, taiko(1.0, 60, .6), H + .012); put(drum, timp("D2", 1.1), H); put(drum, crash(1.05, 5), H)
    prog = [(0, 2, ["D2", "D3", "F#3", "A3", "D4"], "D1"), (2, 2, ["C#3", "A2", "E3", "A3", "C#4"], "A1"),
            (4, 2, ["Bb2", "F3", "Bb3", "D4", "F4"], "Bb1"), (6, 2, ["C3", "G3", "C4", "E4", "G4"], "C2")]
    for q, d, ns, bs in prog:
        at = H + q * B; dd = d * B
        chord(brass, ns, at, dd - .06, .95, a=.045, r=.45, fc=3300)
        chord(strings, ns + [ns[-1][:-1] + str(int(ns[-1][-1]) + 1)], at, dd, .62, a=.09, r=.5, fc=3600)
        chord(choir, ns[1:], at, dd, .80, a=.14, r=.8)
        for n in (bs, bs[:-1] + str(int(bs[-1]) + 1)): put(dry, brass(n, dd - .05, a=.05, r=.4, fc=900), at, .42); put(dry, strings(n, dd, a=.05, fc=900), at, .34)
        for i in range(int(d * 4)):                    # 현 16분 달림
            n = ns[[1, 2, 3, 2][i % 4]]; put(dry, strings(n, .1, a=.01, r=.16, fc=3800), at + i * B / 4, .26)
    mel = [(0, 1.5, "A4"), (1.5, .5, "B4"), (2, 1, "C#5"), (3, 1, "A4"), (4, 1.5, "D5"), (5.5, .5, "C5"), (6, 1, "E5"), (7, 1, "G5")]
    for q, d, n in mel:
        put(dry, brass(n, d * B - .03, a=.05, r=.35, fc=4200), H + q * B, .50); put(dry, strings(n, d * B, a=.06, r=.4, fc=5200), H + q * B, .30)
        put(dry, choir(n, d * B, a=.1, r=.5), H + q * B, .30)
    for q, v in ((1, .7), (1.5, .6), (2, .95), (2.75, .6), (3, .8), (3.5, .7), (4, 1), (5, .75), (5.5, .65), (6, .95), (6.5, .7), (6.75, .75),
                 (7, .85), (7.25, .85), (7.5, .92), (7.75, 1.0)):
        put(drum, taiko(v, 56 if v > .9 else 66, .3 + .4 * rng.random()), H + q * B, .85)
        if v > .9: put(drum, timp("D2" if q < 4 else "C2", .7), H + q * B)
    put(drum, crash(.5), H + 4 * B); put(dry, swell(2 * B, .8), H + 6 * B)
    # 5) 마지막 화음과 여운
    E = H + 8 * B
    put(drum, boom(1.1), E); put(drum, taiko(1.0, 52), E); put(drum, timp("D2", 1.0), E); put(drum, crash(.85, 5), E)
    fin = ["D2", "A2", "D3", "F#3", "A3", "D4"]
    chord(brass, fin, E, 2.6 * B, .95, a=.05, r=2.6, fc=3000)
    chord(strings, fin + ["F#4", "A4", "D5"], E, 4.6 * B, .72, a=.08, r=3.4, fc=3000)
    chord(choir, ["D3", "A3", "D4", "F#4", "A4"], E, 4.2 * B, .85, a=.15, r=3.6)
    put(dry, brass("F#5", 2.4 * B, a=.06, r=2.0, fc=3800), E, .36); put(dry, strings("D1", 5 * B, a=.1, r=3, fc=700), E, .5)
    put(drum, bell("D5", 1.15), E + 4 * B); put(drum, bell("A4", .5), E + 4 * B + .015)
    # 섞기
    w = wind(total)
    m = reverb(dry * .30, 3.8, .55) + reverb(drum * 1.05, 3.0, .30, 3600)
    m[:, :w.shape[1]] += w[:, :L]
    t = np.arange(L) / SR
    m *= np.where((t > gap + .06) & (t < H), np.maximum(.16, np.exp(-(t - gap - .06) / .10)), 1.0)     # 숨 멈춤
    m = np.stack([c + 1.1 * filt(c, 2000, k=1) + .25 * filt(c, 300, 1200, 1) for c in (filt(c, 30) for c in m)])   # 휴대폰에서도 또렷하게 윗소리 보강
    side = (m[0] - m[1]) / 2; mid = (m[0] + m[1]) / 2; side = filt(side, 140) * 1.15                 # 저음은 가운데로
    m = np.stack([mid + side, mid - side])
    m = np.tanh(m / np.percentile(np.abs(m), 99.9) * 1.15)
    m *= np.minimum(1, (total - t) / 1.3) * np.minimum(1, t / .05)
    return m / np.abs(m).max() * .93


def write(spec, path):
    m = make(spec)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m.T * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    write(json.load(open(sys.argv[1])), sys.argv[2])
