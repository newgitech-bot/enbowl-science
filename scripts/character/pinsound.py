"""볼링 핀 쓰러지는 소리 (물리 기반 합성, 2026-12-27 준서님: 더 현실감 있게).
예전 pin_crash 는 단순한 사인파 '딱' 소리를 겹친 것이라 장난감 같았다. 여기서는
  1) 핀 10개와 볼의 충돌을 2차원으로 실제로 굴려 부딪히는 시각과 세기를 얻고 (볼-핀, 핀-핀, 핀-옆벽, 핀-바닥, 핀-뒤 커튼)
  2) 충돌마다 단풍나무 핀·플라스틱 볼·마루의 고유 진동(여러 개, 빨리 사라짐)을 맞은 세기에 맞는 짧은 망치 펄스로 울리고
  3) 핀 덱 상자 안의 짧은 반사와 볼링장 잔향을 입힌다.
녹음·외부 음원을 쓰지 않는다. strike(leave_ten=True) 는 10번 핀만 남는 소리.
"""
import numpy as np

SR = 44100


def _pins():
    sp = .3048
    return np.array([(x * sp, r * sp * .866) for r, row in enumerate([[0], [-.5, .5], [-1, 0, 1], [-1.5, -.5, .5, 1.5]]) for x in row], float)


def simulate(seed=3, v0=7.6, off=.065, ang=4.5, leave_ten=False, T=1.6):
    """핀 덱 위 원판 충돌. 돌려주는 값: [(시각, 종류, 세기 0~1, 좌우 -1~1, 핀 번호)]"""
    r = np.random.default_rng(seed); P = _pins(); n = 10
    pos = np.vstack([P, [off + .55 * np.tan(np.radians(ang)), -.55]]); vel = np.zeros((11, 2)); a = np.radians(ang); vel[10] = v0 * np.array([-np.sin(a), np.cos(a)])
    m = np.array([1.6] * n + [6.8]); rad = np.array([.060] * n + [.108]); down = np.full(n, np.inf); ev = []; dt = 2e-4
    last = {}; gone = np.zeros(11, bool)
    for k in range(int(T / dt)):
        t = k * dt; pos += vel * dt
        vel[:n] *= np.exp(-dt * 1.5)
        for i in range(11):
            for j in range(i + 1, 11):
                if gone[i] or gone[j]:
                    continue
                if leave_ten and 9 in (i, j):
                    continue
                d = pos[j] - pos[i]; L = np.hypot(*d)
                # 넘어지는 핀은 팔이 길어져 더 넓게 부딪힌다
                reach = rad[i] + rad[j] + sum(min(.085, .35 * max(0, t - down[q])) for q in (i, j) if q < n and np.isfinite(down[q])) * (1 if L > 0 else 0)
                if L < reach and L > 1e-6:
                    u = d / L; rel = np.dot(vel[i] - vel[j], u)
                    if rel > .05:
                        J = (1 + (.62 if j == 10 else .55)) * rel / (1 / m[i] + 1 / m[j]); vel[i] -= J / m[i] * u; vel[j] += J / m[j] * u
                        s = np.array([-u[1], u[0]]) * r.normal(0, .22) * rel; vel[i] += s / m[i]; vel[j] -= s / m[j]
                        for q in (i, j):
                            if q < n and not np.isfinite(down[q]):
                                down[q] = t
                        if t - last.get((i, j), -1) > .012:
                            ev.append((t, "ball" if j == 10 else "pin", min(1, rel / v0), np.clip((pos[i][0] + pos[j][0]) / 1.2, -1, 1), i)); last[(i, j)] = t
        for i in range(n):
            if abs(pos[i][0]) > .74 and vel[i][0] * pos[i][0] > 0:
                ev.append((t, "wall", min(1, abs(vel[i][0]) / 5), np.sign(pos[i][0]) * .9, i)); vel[i][0] *= -.42; vel[i][1] *= .8
            if pos[i][1] > 1.55 and vel[i][1] > 0 and not gone[i]:
                ev.append((t, "pit", min(1, abs(vel[i][1]) / 6), pos[i][0], i)); gone[i] = True; vel[i] *= 0
        if pos[10][1] > 1.75 and vel[10][1] > 0 and not gone[10]:
            gone[10] = True
            ev.append((t, "pitball", 1, 0, 0)); vel[10] *= 0
    for i in range(n):                                       # 넘어진 핀이 바닥을 치고 몇 번 구르며 튐
        if np.isfinite(down[i]):
            t = down[i] + r.uniform(.20, .52); s = r.uniform(.45, .9)
            for _ in range(int(r.integers(3, 7))):
                ev.append((t, "floor", s, np.clip(pos[i][0], -1, 1), i)); t += r.uniform(.035, .16) * (.6 + s); s *= r.uniform(.45, .75)
    # 공중에서 뒤엉키고 바닥에 쏟아지며 핀끼리 다시 부딪히는 소리 (평면 계산에는 안 나오는 몫). 처음에 촘촘하고 점점 뜸해짐
    t0 = min(e[0] for e in ev); t = t0 + .05
    while t < t0 + 1.25:
        q = (t - t0) / 1.25; t += r.exponential(.0125 + .085 * q ** 1.5)
        ev.append((t, "pin", float(np.clip(r.gamma(2.2, .19) * (1 - .72 * q), .05, .95)), r.uniform(-.8, .8), int(r.integers(0, 10))))
    return sorted(ev, key=lambda e: e[0])


def _modes(freqs, qs, gains, dur):
    t = np.arange(int(SR * dur)) / SR; x = np.zeros(len(t))
    for f, q, g in zip(freqs, qs, gains):
        if f < SR * .45:
            x += g * np.sin(2 * np.pi * f * t) * np.exp(-t * np.pi * f / q)
    return x


def _pulse(ms):
    """접촉 시간 ms 인 부드러운 망치 펄스. 세게 맞을수록 짧고 밝다."""
    n = max(4, int(SR * ms / 1000)); return np.sin(np.pi * (np.arange(n) + .5) / n) ** 1.5


def _conv(a, b):
    N = 1 << int(np.ceil(np.log2(len(a) + len(b)))); return np.fft.irfft(np.fft.rfft(a, N) * np.fft.rfft(b, N), N)[:len(a) + len(b) - 1]


def _bp(x, lo, hi, k=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    return np.fft.irfft(X / np.sqrt(1 + (lo / f) ** (2 * k)) / np.sqrt(1 + (f / hi) ** (2 * k)), len(x))


def hit(kind, s, pin, r):
    """충돌 하나의 소리"""
    tune = 1 + .022 * ((pin * 7) % 10 - 4.5) / 4.5                # 핀마다 조금씩 다른 음
    # 단풍나무 핀의 굽힘 진동. 자유로운 막대 비율에서 목이 가늘어 벗어난 값. 나무라서 Q 가 낮다.
    PF = np.array([1130, 1980, 2870, 3920, 5150, 6700, 8300]) * tune; PQ = np.array([17, 20, 21, 21, 20, 18, 16.])
    if kind == "pin":
        g = np.array([1, .95, .85, .62, .42, .26, .14]) * r.uniform(.35, 1.25, 7); a = _modes(PF, PQ * r.uniform(.8, 1.15), g, .06)
        b = _modes(PF * r.uniform(.955, 1.05), PQ, g[::-1] * .4 + g * .5, .06); x = _conv(a + b, _pulse(.36 - .20 * s))
        body = _modes([318 * tune, 540 * tune], [6, 7], [.9, .6], .06)
        nz = r.normal(size=len(x)) * np.exp(-np.arange(len(x)) / SR / .0032); x = x / np.abs(x).max() + .42 * _bp(nz, 900, 9000); x[:len(body)] += .42 * body
    elif kind == "ball":
        g = np.array([1, .9, .8, .55, .4, .22, .12]) * r.uniform(.5, 1.2, 7); a = _modes(PF, PQ, g, .08); x = _conv(a, _pulse(.55 - .22 * s)); x /= np.abs(x).max()
        low = _modes([96, 168, 262, 415], [4.5, 5, 6, 7], [1.3, 1.1, .9, .7], .16); y = np.zeros(max(len(x), len(low))); y[:len(x)] += x; y[:len(low)] += .40 * low
        nz = r.normal(size=len(y)) * np.exp(-np.arange(len(y)) / SR / .005); x = y + .5 * _bp(nz, 500, 7000)
    elif kind == "wall":                                          # 옆 칸막이: 속이 빈 판자
        x = _modes(np.array([172, 266, 401, 590, 905, 1420]) * r.uniform(.94, 1.06), [9, 10, 11, 11, 10, 9], np.array([1, .95, .8, .6, .4, .25]) * r.uniform(.6, 1.2, 6), .16)
        a = _modes(PF[:5], PQ[:5], [.5, .5, .4, .25, .15], .05); x[:len(a)] += 1.1 * a
    elif kind == "floor":                                         # 마루에 떨어져 구름: 둔한 '통' + 핀 소리 조금
        x = _modes(np.array([118, 196, 305, 470, 720]) * r.uniform(.92, 1.08), [5, 6, 7, 7, 7], np.array([1, .9, .75, .5, .3]) * r.uniform(.6, 1.2, 5), .14)
        a = _conv(_modes(PF[:6], PQ[:6] * .9, np.array([.75, .7, .5, .32, .2, .1]) * r.uniform(.4, 1.2, 6), .05), _pulse(.5 - .2 * s)); a /= np.abs(a).max(); x[:len(a)] += 1.0 * a
    else:                                                         # 뒤 커튼·쿠션: 먹먹한 '퍽'
        d = .22 if kind == "pit" else .4; t = np.arange(int(SR * d)) / SR; x = _bp(r.normal(size=len(t)), 45, 330) * np.exp(-t / (.045 if kind == "pit" else .085)); x = x / np.abs(x).max()
        x += np.sin(2 * np.pi * (72 if kind == "pit" else 52) * t) * np.exp(-t / .06) * .8
    return x / (np.abs(x).max() + 1e-9)


GAIN = {"ball": 1.0, "pin": 1.0, "wall": .34, "floor": .30, "pit": .13, "pitball": .34}


def _room(x, r, rt=.95, mix=.30):
    """핀 덱 상자(가까운 벽·후드) 초기 반사 + 넓은 볼링장 잔향"""
    y = x.copy()
    for ms, g in ((2.3, .42), (3.9, -.30), (5.6, .30), (8.4, .24), (11.9, -.18), (17.3, .16), (24.0, .12)):
        d = int(SR * ms / 1000); y[d:] += x[:-d] * g
    n = int(SR * rt * 1.3); t = np.arange(n) / SR; ir = np.zeros(n)
    for lo, hi, k in ((120, 500, 1.0), (500, 2000, .92), (2000, 8000, .55)):      # 높은 소리일수록 빨리 사라짐
        ir += _bp(r.normal(size=n), lo, hi) * np.exp(-6.9 * t / (rt * k)) * (1.0 if lo < 2000 else .7)
    ir[:int(SR * .012)] = 0; ir /= np.sqrt((ir ** 2).sum()); w = _conv(y, ir)[:len(y)]
    return y + mix * w * np.sqrt((y ** 2).mean() / ((w ** 2).mean() + 1e-12)) * 1.0


def strike(seed=3, leave_ten=False, dur=2.6):
    r = np.random.default_rng(seed + 100); x = np.zeros(int(SR * dur)); ev = simulate(seed, leave_ten=leave_ten); t0 = min(e[0] for e in ev)
    for t, kind, s, pan, pin in ev:
        a = int((t - t0 + .004) * SR); h = hit(kind, s, pin, r); g = GAIN[kind] * (.12 + .88 * s ** 1.15)
        e = min(len(x), a + len(h))
        if a < len(x):
            x[a:e] += h[:e - a] * g
    x = _room(x, r); x = _bp(x, 85, 12500, 1); x = x + .9 * _bp(x, 900, 4200, 1) + .5 * _bp(x, 3500, 12000, 1)
    k = np.exp(-np.arange(int(SR * .05)) / SR / .012); env = np.sqrt(_conv(x ** 2, k / k.sum())[:len(x)])       # 큰 충돌만 살짝 눌러 잔소리가 들리게
    x = x / np.maximum(1, (env / (np.percentile(env, 97) + 1e-9)) ** .45)
    x = np.tanh(x / np.abs(x).max() * 3.4); x *= np.minimum(1, (dur - np.arange(len(x)) / SR) / .25)
    return x / np.abs(x).max()


def topple(seed=1):
    """핀 하나가 천천히 넘어지는 소리: 딱 - 통, 데구르르"""
    r = np.random.default_rng(seed); x = np.zeros(int(SR * 1.5)); t, s = .0, 1.0; k = 0
    while s > .05 and t < 1.0:
        h = hit("floor", s, 9, r) * s ** 1.1 * .9; a = int(SR * t); x[a:a + len(h)] += h[:len(x) - a]
        if k == 0:
            h = hit("pin", .7, 9, r) * .85; x[a:a + len(h)] += h
        t += .115 * s ** .5 + .018; s *= .66; k += 1
    x = _bp(_room(x, r, .8, .26), 110, 12000, 1); x = x + 1.4 * _bp(x, 900, 4500, 1); x = np.tanh(x / np.abs(x).max() * 3)
    return x / np.abs(x).max()


if __name__ == "__main__":
    import sys, wave
    parts = {"strike": lambda: strike(), "strike9": lambda: strike(leave_ten=True), "topple": lambda: topple()}
    x = parts[sys.argv[1]]() * .9
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
