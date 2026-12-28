"""효과음 합성 + 나레이션 배치 → 오디오 트랙 wav"""
import json, subprocess, sys, wave
import numpy as np
SR = 44100
rng = np.random.default_rng(7)

def env(n, a=0.005, d=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e

def lp(x, k):  # 간단 저역통과(이동평균)
    return np.convolve(x, np.ones(k) / k, mode="same")

def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))

def whoosh(dur=0.4):
    n = int(SR * dur); x = rng.normal(size=n)
    t = np.linspace(0, 1, n)
    out = np.zeros(n)
    for i, (lo, hi) in enumerate([(300, 900), (700, 2000), (1500, 4000)]):
        seg = bp(x, lo, hi) * np.sin(np.pi * np.clip(t * 3 - i * 0.6, 0, 1)) ** 2
        out += seg
    return out / np.abs(out).max() * 0.35

def pop(f0=900):
    n = int(SR * 0.09); t = np.arange(n) / SR
    f = f0 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.03) * 0.35

def tick():
    n = int(SR * 0.025); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) + 0.5 * rng.normal(size=n)) * env(n, 0.0005, 0.006) * 0.25

def thud(f0=90, amp=0.6):
    n = int(SR * 0.25); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - 0.3 * t)) + 0.3 * lp(rng.normal(size=n), 20)) * env(n, 0.002, 0.06) * amp

def slide(dur=1.1):
    n = int(SR * dur); x = bp(rng.normal(size=n), 1500, 6000)
    t = np.linspace(0, 1, n)
    return x / np.abs(x).max() * np.sin(np.pi * t) ** 1.5 * 0.12

def roll(dur, amp=0.35):
    n = int(SR * dur); t = np.arange(n) / SR
    x = lp(rng.normal(size=n), 60)
    x = x / np.abs(x).max()
    rumble = np.sin(2 * np.pi * 55 * t) * 0.4 + np.sin(2 * np.pi * 7 * t) * 0.2
    e = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.2)
    return (x * 0.8 + rumble * 0.3) * e * amp

def pin_crash():
    n = int(SR * 1.4); out = np.zeros(n); t = np.arange(n) / SR
    # 첫 충격
    out[:int(SR * 0.3)] += thud(70, 1.0)[:int(SR * 0.3)] if len(thud()) >= int(SR * 0.3) else 0
    imp = bp(rng.normal(size=int(SR * 0.12)), 200, 5000) * env(int(SR * 0.12), 0.0005, 0.03)
    out[:len(imp)] += imp / np.abs(imp).max() * 0.9
    # 핀끼리 부딪히는 나무 소리 여러 개
    for k in range(26):
        st = int(SR * (0.02 + rng.exponential(0.18)))
        if st >= n - 4000: continue
        f = rng.uniform(900, 2600); m = int(SR * 0.08); tt = np.arange(m) / SR
        clack = (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 2.3 * tt)) * env(m, 0.0005, 0.018)
        clack += bp(rng.normal(size=m), 800, 4000) * env(m, 0.0003, 0.008) * 0.6
        out[st:st + m] += clack * rng.uniform(0.25, 0.7) * np.exp(-st / SR * 1.5)
    # 핀이 바닥에 떨어지는 둔탁한 소리
    for k in range(6):
        st = int(SR * rng.uniform(0.25, 0.9)); b = thud(rng.uniform(110, 170), 0.35)
        out[st:st + len(b)] += b[:max(0, n - st)]
    return out / np.abs(out).max() * 0.9

def drip():
    n = int(SR * 0.12); t = np.arange(n) / SR
    f = 600 + 1400 * t / 0.12
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.04) * 0.18

def heartbeat():
    a = thud(55, 0.5); b = thud(50, 0.35)
    out = np.zeros(int(SR * 0.45)); out[:len(a)] += a; out[int(SR * 0.2):int(SR * 0.2) + len(b)] += b[:len(out) - int(SR * 0.2)]
    return out

def rise(dur=0.6):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 300 + 900 * (t / dur) ** 1.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) * 0.12

def chime():
    out = np.zeros(int(SR * 1.2))
    for i, f in enumerate((880, 1318.5)):
        n = int(SR * 0.9); t = np.arange(n) / SR
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * env(n, 0.003, 0.35) * 0.25
        st = int(SR * 0.12 * i); out[st:st + n] += s
    return out


# ---- POV 절망편(EP.15)용 효과음 (2026-12-08) ----
def dryer(dur=3.0):
    """핸드드라이어 약한 바람: 낮은 바람 소리 + 희미한 모터 웅웅, 힘없이 들쭉날쭉"""
    n = int(SR * dur); t = np.arange(n) / SR
    x = bp(rng.normal(size=n), 180, 1400); x = x / np.abs(x).max()
    flutter = 0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * t) * np.sin(2 * np.pi * 2.3 * t)
    hum = np.sin(2 * np.pi * 118 * t) * 0.25 + np.sin(2 * np.pi * 236 * t) * 0.08
    e = np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.3)
    return (x * 0.5 * flutter + hum * 0.4) * e * 0.22

def clunk():
    """핀세터 '철컥': 쇠붙이 두 번 + 둔탁한 받침"""
    n = int(SR * 0.6); out = np.zeros(n)
    for st_, fs, a in ((0.0, (1850, 3150, 4700), 0.6), (0.075, (1500, 2600, 4100), 0.8)):
        m = int(SR * 0.35); tt = np.arange(m) / SR
        s = sum(np.sin(2 * np.pi * f * tt) * (0.6 ** j) for j, f in enumerate(fs)) * env(m, 0.0004, 0.05)
        s += bp(rng.normal(size=m), 1500, 7000) * env(m, 0.0002, 0.006) * 1.5
        st = int(SR * st_); out[st:st + m] += s[:n - st] * a
    b = thud(75, 0.9); st = int(SR * 0.075); out[st:st + len(b)] += b[:n - st]
    return out / np.abs(out).max() * 0.8

def knock():
    """볼끼리 '딱': 단단한 플라스틱 충돌"""
    n = int(SR * 0.3); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1350 * t) + 0.5 * np.sin(2 * np.pi * 2900 * t)) * env(n, 0.0002, 0.025)
    s += bp(rng.normal(size=n), 800, 8000) * env(n, 0.0001, 0.004) * 2.0
    s += thud(140, 0.7)[:n] if len(thud()) >= n else np.pad(thud(140, 0.7), (0, n - len(thud())))[:n]
    return s / np.abs(s).max() * 0.95

def fall():
    """사람이 넘어지는 소리: 크고 둔탁한 쿵 + 옷 스치는 소리"""
    n = int(SR * 0.9); out = np.zeros(n)
    r = bp(rng.normal(size=int(SR * 0.25)), 1500, 6000) * env(int(SR * 0.25), 0.02, 0.08) * 0.3
    out[:len(r)] += r
    for st_, f0, a in ((0.18, 60, 1.0), (0.3, 85, 0.6)):
        b = thud(f0, a); st = int(SR * st_); out[st:st + len(b)] += b[:n - st]
    return out / np.abs(out).max() * 0.85

def gutter(dur=2.5):
    """가터로 '도르르': 홈통을 굴러가는 덜덜거림이 점점 멀어짐"""
    n = int(SR * dur); t = np.arange(n) / SR
    x = lp(rng.normal(size=n), 40); x = x / np.abs(x).max()
    bump = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (11 - 4 * t / dur) * t))
    ring = np.sin(2 * np.pi * 420 * t) * 0.15 * bump
    e = np.minimum(1, t / 0.08) * np.exp(-t / (dur * 0.6))
    return (x * 0.7 * bump + ring + np.sin(2 * np.pi * 60 * t) * 0.2) * e * 0.4

def crowd(dur=10.0):
    """볼링장 웅성거림: 말소리 대역 소음이 천천히 출렁 + 먼 레인 핀 소리"""
    n = int(SR * dur); t = np.arange(n) / SR
    x = bp(rng.normal(size=n), 250, 2200); x = x / np.abs(x).max()
    m = 0.7 + 0.15 * np.sin(2 * np.pi * 0.31 * t) + 0.15 * np.sin(2 * np.pi * 0.83 * t + 1)
    out = x * m * 0.07
    for k in range(int(dur / 3.5)):
        st = int(SR * (1.2 + k * 3.5 + rng.uniform(-0.8, 0.8)))
        pc = pin_crash() * 0.12
        out[st:st + len(pc)] += pc[:max(0, n - st)]
    e = np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.5)
    return out * e


# ---- POV 희망편(EP.19)용 효과음 (2026-12-15) ----
def clap(dur=3.0):
    """박수: 여러 사람이 손뼉 (짧은 잡음 터짐을 촘촘히, 점점 잦아듦)"""
    n = int(SR * dur); out = np.zeros(n)
    m = int(SR * 0.05)
    base = bp(rng.normal(size=m * 40), 700, 5000)
    for k in range(int(dur * 38)):
        st = int(SR * rng.uniform(0, dur - 0.06))
        o = rng.integers(0, m * 39)
        c = base[o:o + m] * env(m, 0.0005, 0.012) * rng.uniform(0.4, 1.0) * np.exp(-st / SR / (dur * 0.8))
        out[st:st + m] += c[:n - st]
    e = np.minimum(1, np.arange(n) / SR / 0.15)
    return out / (np.abs(out).max() + 1e-9) * 0.55 * e

def cheer(dur=2.5):
    """환호: 말소리 대역 소음이 확 올라왔다 잦아듦"""
    n = int(SR * dur); t = np.arange(n) / SR
    x = bp(rng.normal(size=n), 300, 3000); x = x / np.abs(x).max()
    vib = 1 + 0.2 * np.sin(2 * np.pi * 5.5 * t)
    e = np.minimum(1, t / 0.25) * np.exp(-np.maximum(0, t - 0.6) / (dur * 0.5))
    return x * vib * e * 0.32

def rattle():
    """캡슐끼리 '달그락': 가벼운 플라스틱 딸깍 여러 번"""
    n = int(SR * 0.7); out = np.zeros(n)
    for k in range(14):
        st = int(SR * rng.uniform(0, 0.6)); m = int(SR * 0.04); tt = np.arange(m) / SR
        f = rng.uniform(1800, 3600)
        c = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 1.7 * tt)) * env(m, 0.0003, 0.008)
        out[st:st + m] += c[:n - st] * rng.uniform(0.3, 0.8)
    return out / np.abs(out).max() * 0.5

def capopen():
    """캡슐 여는 '뽁'"""
    n = int(SR * 0.16); t = np.arange(n) / SR
    f = 380 + 900 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04)
    s += bp(rng.normal(size=n), 1000, 6000) * env(n, 0.0005, 0.006) * 0.8
    return s / np.abs(s).max() * 0.6

def paper():
    """종이 펼치는 '사각'"""
    n = int(SR * 0.35); t = np.arange(n) / SR
    x = bp(rng.normal(size=n), 2500, 9000); x = x / np.abs(x).max()
    g = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * t))
    return x * g * np.sin(np.pi * t / 0.35) ** 0.8 * 0.28

def sparkle():
    """반짝: 높은 종소리 아르페지오"""
    out = np.zeros(int(SR * 0.9))
    for i, f in enumerate((1568, 2093, 2637, 3136)):
        m = int(SR * 0.5); tt = np.arange(m) / SR
        s = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2.01 * tt)) * env(m, 0.002, 0.12) * 0.16
        st = int(SR * 0.055 * i); out[st:st + m] += s
    return out

def pyong():
    """하트 '뿅': 위로 미끄러지는 동그란 소리"""
    n = int(SR * 0.28); t = np.arange(n) / SR
    f = 500 + 1100 * (t / 0.28) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.28) ** 0.6 * 0.3

def clack():
    """핀끼리 '딱': 마른 나무 소리"""
    n = int(SR * 0.25); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1650 * t) + 0.6 * np.sin(2 * np.pi * 3900 * t)) * env(n, 0.0003, 0.02)
    s += bp(rng.normal(size=n), 900, 6000) * env(n, 0.0002, 0.005) * 1.5
    return s / np.abs(s).max() * 0.9

def giggle():
    """짧은 웃음 숨소리 '흐흐'"""
    out = np.zeros(int(SR * 0.5))
    for st_ in (0.0, 0.17):
        m = int(SR * 0.12); tt = np.arange(m) / SR
        x = bp(rng.normal(size=m), 500, 2600) * np.sin(np.pi * tt / 0.12) ** 1.5
        st = int(SR * st_); out[st:st + m] += x / np.abs(x).max() * 0.16
    return out

# ---- 핀들의 세배(EP.27)용 (2026-12-27 준서님: 말풍선에 옹알이 효과음) ----
# 한글 모음마다 입 모양(공명 주파수)을 달리한 짧은 소리를 글자마다 하나씩 낸다. 녹음·외부 음원 없이 합성.
_VOW = {"ㅏ": (850, 1400), "ㅐ": (600, 2000), "ㅓ": (620, 1050), "ㅔ": (560, 2050), "ㅗ": (450, 850), "ㅚ": (480, 1800), "ㅜ": (370, 900), "ㅟ": (330, 2000),
        "ㅡ": (380, 1450), "ㅣ": (320, 2500), "ㅢ": (350, 1900)}
_JUNG = ["ㅏ", "ㅐ", "ㅏ", "ㅐ", "ㅓ", "ㅔ", "ㅓ", "ㅔ", "ㅗ", "ㅏ", "ㅐ", "ㅚ", "ㅗ", "ㅜ", "ㅓ", "ㅔ", "ㅟ", "ㅜ", "ㅡ", "ㅢ", "ㅣ"]
_SOFT = {2, 3, 5, 6, 11}                    # ㄴ ㄷ ㄹ ㅁ ㅇ: 부드럽게 시작
_HISS = {9, 10, 12, 13, 14, 18}             # ㅅ ㅆ ㅈ ㅉ ㅊ ㅎ: 바람 소리로 시작
# 목소리: (기본 높이 Hz, 입 크기 배율, 높낮이 흔들림(반음))
BABBLE = {"leader": (330, 1.18, 2.0), "nerv": (470, 1.32, 3.0), "smug": (262, 1.10, 2.4), "enbowl": (392, 1.22, 2.6), "crowd": (400, 1.26, 2.4)}

def _syll(code, f0, fs, dur, r):
    cho, jung = code // 588, (code % 588) // 28
    n = int(SR * dur * 1.35); t = np.arange(n) / SR
    f = f0 * (1 + .05 * np.exp(-t / .012) - .05 * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    F1, F2 = (x * fs for x in _VOW[_JUNG[jung]]); x = np.zeros(n)
    for k in range(1, int(7500 / f0) + 1):
        h = k * f0
        a = np.exp(-((h - F1) / 190) ** 2) + .62 * np.exp(-((h - F2) / 260) ** 2) + .16 * np.exp(-((h - 3300 * fs) / 420) ** 2) + .05 / k
        x += a * np.sin(k * ph)
    e = np.minimum(1, t / (.010 if cho in _SOFT else .004)) * np.where(t < dur * .72, 1, np.exp(-(t - dur * .72) / (dur * .11)))
    x = np.tanh(x * 1.3) * e
    if cho in _HISS:
        x += bp(r.normal(size=n), 3000, 9000) * np.exp(-t / .014) * .55
    return x

def babble(text, who="crowd", cps=13.0):
    """말풍선 옹알이: 글자마다 짧은 소리 하나. 물음표는 끝을 올리고, 느낌표는 높고 크게. crowd 는 셋이 합창."""
    f0, fs, wob = BABBLE[who]; r = np.random.default_rng(sum(map(ord, text)) + len(who))
    out = np.zeros(int(SR * (len(text) / cps + .5)))
    N = len(text); q, ex = "?" in text, "!" in text
    for p, det, dl, g in (((0, 0, 0, 1),) if who != "crowd" else ((0, 0, 0, .8), (1, 4.1, .012, .6), (2, -4.9, .020, .65))):
        for i, ch in enumerate(text):
            if not "가" <= ch <= "힣":
                continue
            st = r.uniform(-wob, wob) + det + (1.5 if ex else 0) + (5 * max(0, i / N - .6) / .4 if q else 0)
            s = _syll(ord(ch) - 0xAC00, f0 * 2 ** (st / 12), fs * (1 + .05 * p), 1 / cps, r)
            a = int(SR * (i / cps + dl)); out[a:a + len(s)] += s[:len(out) - a] * g * (1.15 if ex else 1)
    return out / (np.abs(out).max() + 1e-9) * (.50 if who == "crowd" else .42)

def gong():
    """징: 낮고 길게 울리는 쇳소리"""
    n = int(SR * 2.6); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * (1 + .006 * np.exp(-t / .25)) * t + a * 9) * np.exp(-t / d) for f, a, d in
            ((146, 1, 1.1), (219, .6, .9), (297, .7, .8), (412, .5, .6), (561, .4, .45), (733, .3, .35), (1010, .22, .2), (1490, .15, .12)))
    return x * np.minimum(1, t / .004) * (1 + .25 * np.sin(2 * np.pi * 4.5 * t)) / 3.2 * .75

def boing():
    """휘청 '띠용'"""
    n = int(SR * .55); t = np.arange(n) / SR
    f = 230 + 120 * np.exp(-t / .22) * np.sin(2 * np.pi * 13 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * env(n, .002, .20) * .38

def cricket():
    """정적: 귀뚜라미 두 번 + 휑한 바람"""
    n = int(SR * 2.6); t = np.arange(n) / SR; x = bp(rng.normal(size=n), 250, 700); x = x / np.abs(x).max() * .05 * np.sin(np.pi * t / 2.6)
    for s in (.10, 1.70):
        for k in range(3):
            m = int(SR * .055); tt = np.arange(m) / SR; a = int(SR * (s + k * .085))
            x[a:a + m] += np.sin(2 * np.pi * 4300 * tt) * np.sin(np.pi * tt / .055) * (.6 + .4 * np.sin(2 * np.pi * 70 * tt)) * .16
    return x

def shuffle():
    """총총총 종종걸음"""
    out = np.zeros(int(SR * .95))
    for k in range(17):
        m = int(SR * .05); tt = np.arange(m) / SR; f = rng.uniform(700, 1250); a = int(SR * (.02 + k * .050 + rng.uniform(0, .012)))
        s = (np.sin(2 * np.pi * f * tt) + bp(rng.normal(size=m), 600, 3000) * .5) * env(m, .001, .010)
        out[a:a + m] += s[:len(out) - a] * rng.uniform(.15, .28)
    return out

def dawn(dur=3.2):
    """해가 떠오르는 소리: 낮은 화음이 차오르며 밝아지는 반짝임 (솔·레·솔·시·레)"""
    n = int(SR * dur); t = np.arange(n) / SR; u = t / dur; x = np.zeros(n)
    for i, f in enumerate((98, 146.8, 196, 246.9, 293.7, 392, 587.3)):
        a = np.clip(u * 7 - i * .75, 0, 1)
        for d in (-.004, .003):
            ph = 2 * np.pi * f * (1 + d) * t
            x += a * sum(np.sin(h * ph + i) / h ** 1.5 * np.clip(u * 5 - h * .5, 0, 1) for h in range(1, 7)) * (.8 if i < 3 else .55)
    x = x / np.abs(x).max() * (u ** 1.1) * np.minimum(1, (dur - t) / .25)
    for k in range(10):
        m = int(SR * .5); tt = np.arange(m) / SR; f = (784, 987.8, 1174.7, 1568, 1975.5)[k % 5] * (1 + (k > 5)); a = int(SR * dur * (.35 + .055 * k)); s = np.sin(2 * np.pi * f * tt) * env(m, .002, .14) * .10
        x[a:a + m] += s[:max(0, n - a)]
    return x * .42

def strike9():
    """와장창 (10번 핀만 남음): pinsound.py 의 물리 기반 합성"""
    import pinsound; return pinsound.strike(3, True) * .95

def strike10():
    import pinsound; return pinsound.strike(3) * .95

def topple():
    """핀 하나가 콰당 넘어져 구르는 소리"""
    import pinsound; return pinsound.topple() * .85

DUR_KINDS = ("rumble", "riser", "alleyroom", "slide", "dawn", "dryer", "gutter", "crowd", "clap", "cheer")

def _seed(k): return np.random.default_rng(k)

def boom():
    """땅이 울리는 큰 저음 (볼링 인커전)"""
    n = int(SR * 2.6); t = np.arange(n) / SR; f = 30 + 62 * np.exp(-t / .09); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .75); x += .35 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * np.exp(-t / .28)
    r = bp(_seed(3).standard_normal(n), 40, 420) * np.exp(-t / .5); return np.tanh((x + .9 * r / (np.abs(r).max() + 1e-9)) * 1.5) * .62

def riser(dur=1.7):
    """점점 높아지고 커지는 긴장음"""
    n = int(SR * dur); t = np.arange(n) / SR; u = t / dur; y = np.zeros(n)
    for m, a in ((110, .5), (165, .35), (220.7, .4), (331, .25)):
        y += a * np.sin(2 * np.pi * np.cumsum(m * 2 ** (1.6 * u ** 1.6)) / SR + 2.2 * np.sin(2 * np.pi * 5.5 * t * (1 + u)))
    nz = _seed(5).standard_normal(n); nz = bp(nz, 900, 7000); y += 1.1 * nz / (np.abs(nz).max() + 1e-9) * u ** 2; return y * u ** 1.7 * np.clip((dur - t) / .012, 0, 1) * .33

def rumble(dur=10.0):
    """계속 깔리는 땅울림. 뒤로 갈수록 커진다"""
    n = int(SR * dur); t = np.arange(n) / SR; u = t / dur; x = bp(_seed(31).standard_normal(n), 28, 130); x = x / (np.abs(x).max() + 1e-9); y = bp(_seed(32).standard_normal(n), 130, 600); y = y / (np.abs(y).max() + 1e-9)
    w = .6 + .4 * np.sin(2 * np.pi * 7.3 * t + 2 * np.sin(2 * np.pi * .7 * t)); return np.tanh((x * 1.6 + y * .35 * w) * (.45 + .75 * u ** 1.5)) * .34 * np.clip(t / .05, 0, 1) * np.clip((dur - t) / .02, 0, 1)

def crumble(k=0):
    """빌딩이 부러져 무너지는 소리: 뚝 + 돌 구르는 소리"""
    r = _seed(40 + int(k)); n = int(SR * 1.5); t = np.arange(n) / SR; x = bp(r.standard_normal(n), 60, 900) ; x = x / (np.abs(x).max() + 1e-9) * np.minimum(1, t / .10) * np.exp(-t / .42) * .8
    for _ in range(26):
        a = r.uniform(0, 1.0); i = int(a * SR); m = int(SR * r.uniform(.02, .07)); q = np.arange(m) / SR; h = bp(r.standard_normal(m + 64), 200, r.uniform(900, 3200))[:m]; x[i:i + m] += h / (np.abs(h).max() + 1e-9) * np.exp(-q / .014) * r.uniform(.2, .75) * np.exp(-a / .6)
    return np.tanh(x * 1.3) * .46

def thunder(k=0):
    """번개: 찢어지는 소리 + 낮은 울림"""
    r = _seed(70 + int(k)); n = int(SR * 1.8); t = np.arange(n) / SR; c = bp(r.standard_normal(n), 700, 7500); c = c / (np.abs(c).max() + 1e-9) * np.exp(-t / .055) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 46 * t + r.uniform(0, 6)))); l = bp(r.standard_normal(n), 35, 260); l = l / (np.abs(l).max() + 1e-9) * np.minimum(1, t / .05) * np.exp(-t / .45); return np.tanh((c * .8 + l * 1.1) * 1.2) * .42

def crash():
    """두 도시가 부딪히는 순간"""
    n = int(SR * 1.2); t = np.arange(n) / SR; x = boom(); y = np.zeros(n); y[:min(n, len(x))] += x[:n] * 1.3; c = crumble(9); y[:min(n, len(c))] += c[:n] * 1.2; g = bp(_seed(90).standard_normal(n), 1500, 9000); y += g / (np.abs(g).max() + 1e-9) * np.exp(-t / .12) * .5; return np.tanh(y * 1.5) * .7

def tickdown():
    """카운트다운 똑"""
    n = int(SR * .12); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1180 * t) + .5 * np.sin(2 * np.pi * 2360 * t)) * np.exp(-t / .016) * .24

def clack2():
    """볼링공 두 개가 살짝 '딱' 부딪히는 소리: 짧고 단단하고 마른 소리"""
    n = int(SR * .35); t = np.arange(n) / SR; x = np.zeros(n)
    for f, a, d in ((1420, .9, .016), (2310, .7, .010), (3650, .45, .006), (760, .55, .024), (210, .5, .045)):
        x += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    c = _seed(8).standard_normal(n) * np.exp(-t / .0022); x += .8 * c; y = x * .55
    k = int(SR * .115); y[k:] += x[:n - k] * .15; return y            # 살짝 되튐

def alleyroom(dur=7.0):
    """조용한 볼링장 배경음: 낮은 환기 소리 + 멀리서 구르는 볼과 핀"""
    n = int(SR * dur); t = np.arange(n) / SR; a = bp(_seed(12).standard_normal(n), 90, 700); y = a / (np.abs(a).max() + 1e-9) * .10
    for at, g in ((1.9, .10), (5.1, .08)):
        c = lp(pin_crash(), 14); k = int(SR * at)
        if k < n: e = min(n, k + len(c)); y[k:e] += c[:e - k] * g
    return y * np.clip(t / .25, 0, 1) * np.clip((dur - t) / .3, 0, 1)

def load_voice(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)

def build(spec, out_path):
    total = spec["duration"]; mix = np.zeros(int(SR * (total + 1)))
    def put(sig, t, gain=1.0):
        st = int(SR * t)
        if st >= len(mix): return
        e = min(len(mix), st + len(sig)); mix[st:e] += sig[:e - st] * gain
    for ev in spec["events"]:
        kind, t = ev[0], ev[1]
        g = ev[2] if len(ev) > 2 and not isinstance(ev[2], str) else 1.0
        if kind == "voice": put(load_voice(ev[2]), t, 1.0)
        elif kind == "babble": put(babble(ev[2], ev[3], ev[4]), t, 1.0)
        elif kind == "roll": put(roll(ev[2]), t, ev[3] if len(ev) > 3 else 1.0)
        elif kind in DUR_KINDS: put(globals()[kind](ev[2]), t, ev[3] if len(ev) > 3 else 1.0)
        elif kind in ("crumble", "thunder"): put(globals()[kind](ev[3] if len(ev) > 3 else 0), t, g)
        else: put(globals()[kind](), t, g)
    mix = mix[:int(SR * total)]
    for a, b in spec.get("mutes", []):            # 완전한 정적 (효과음·목소리 여운까지 끊음)
        t = np.arange(len(mix)) / SR; mix = mix * (1 - np.clip((t - a) / .03, 0, 1) * (t < b))
    peak = np.abs(mix).max(); mix = mix / peak * 0.95 if peak > 0.95 else mix
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def add_bgm(spec, path):
    """배경음(bgm.py, 코드로 만든 곡)을 깔고, 목소리·효과음이 나올 때는 자동으로 줄인다.
    audio.json 에 "bgm": false 를 넣으면 끈다. "bgm_db" 로 기본 크기(-11dB)를 바꿀 수 있다.
    "bgm_style" (bgm.STYLES 중 하나, 기본 lofi) 와 "bgm_seed" 로 장르·변주를 고른다. 릴스마다 장르를 바꾼다."""
    if spec.get("bgm") is False: return
    import os, tempfile
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import bgm
    x = bgm.make(spec["duration"], spec.get("bgm_style", "lofi"), spec.get("bgm_seed", 0))
    cuts = np.ones(len(x)); tt = np.arange(len(x)) / bgm.SR      # "bgm_cuts": [[시작, 끝]] 동안 뚝 끊음 (개그의 정적)
    for a, b_ in spec.get("bgm_cuts", []):
        cuts *= 1 - np.clip((tt - a) / .05, 0, 1) * np.clip((b_ - tt) / .02, 0, 1)
    x = x * cuts
    tmp = tempfile.mkdtemp(); b, v = f"{tmp}/bgm.wav", f"{tmp}/voice.wav"
    os.replace(path, v)
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(bgm.SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    db = spec.get("bgm_db", -11)
    fc = (f"[1:a]volume={db}dB[b];[0:a]asplit=2[v][k];"
          "[b][k]sidechaincompress=threshold=0.06:ratio=2.5:attack=20:release=500[bd];"
          "[v][bd]amix=inputs=2:normalize=0," + (f"volume={spec['gain_db']}dB," if spec.get("gain_db") else "") + (f"alimiter=limit={spec['limit']}:level=false[o]" if spec.get("limit") else "alimiter=limit=0.95[o]"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", v, "-i", b, "-filter_complex", fc,
                    "-map", "[o]", "-ac", "1", "-ar", str(SR), path], check=True)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    build(spec, sys.argv[2])
    add_bgm(spec, sys.argv[2])
