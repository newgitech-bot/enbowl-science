"""말풍선 옹알이 만들기 (EP.27, 2026-12-28 준서님: 더 귀엽게).
준서님 목소리도, 게임 음원도 쓰지 않는다. 구글 음성합성으로 글자를 하나씩 읽힌 소리를 잘라
WORLD 보코더(pyworld)로 음높이·입 크기·길이를 따로 바꾼 뒤, 말풍선 글자가 나오는 속도에 맞춰 이어 붙인다.
  style "A" 글자마다 또박또박 짧게 (글자 하나 = 소리 하나)
  style "B" 문장을 통째로 읽은 말투를 꼬마 목소리로
  style "C" 목소리 대신 통통 튀는 물방울 소리
사용법: python babble.py 음성폴더 POST_DIR STYLE OUT_DIR   → OUT_DIR/00.wav ... (sfx.py 의 voice 이벤트로 넣는다)
음높이는 배경음(gugak)의 다섯 음(레·미·솔·라·시)에 맞춰서 노래하듯 들리게 한다.
"""
import glob
import json
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
SCALE = np.array([2, 4, 7, 9, 11])            # D E G A B
# 목소리: (중심 음, 입 크기 배율(클수록 작은 몸), 흔들림, 문장용 화자)
CAST = {"leader": (67, 1.30, 0, "aoede"), "nerv": (76, 1.52, .035, "leda"), "smug": (62, 1.20, 0, "puck"), "enbowl": (71, 1.40, 0, "leda"), "grandpa": (55, 1.10, .02, "puck"), "crowd": (71, 1.42, 0, "leda")}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)     # noqa: E731


def rd(f):
    w = wave.open(str(f)); x = np.frombuffer(w.readframes(-1), "<i2").astype(float) / 32768
    return x.reshape(-1, w.getnchannels()).mean(1), w.getframerate()


def segments(x, sr, gap=.09, th=.035):
    h = int(sr * .005); e = np.array([np.sqrt((x[i:i + h * 3] ** 2).mean()) for i in range(0, len(x) - h * 3, h)]); on = e > th * e.max(); o, s, last = [], None, 0
    for i, v in enumerate(on):
        if v:
            s = i if s is None else s; last = i
        elif s is not None and (i - last) * .005 > gap:
            o.append((s * h, (last + 3) * h)); s = None
    if s is not None:
        o.append((s * h, min(len(x), (last + 3) * h)))
    return [(a, b) for a, b in o if b - a > sr * .05]


def bank(root, voice="neural", only=None):
    out = {}
    for f in sorted(glob.glob(f"{root}/babble-{voice}/narration/*syl_*.wav")):
        chars = f.split("syl_")[1][:-4]
        if only and only not in chars:
            continue
        x, sr = rd(f); seg = segments(x, sr)
        assert len(seg) == len(chars), (f, len(seg))
        for c, (a, b) in zip(chars, seg):
            out[c] = x[max(0, a - int(.004 * sr)):b]
    return out, sr


def world(x, sr):
    import pyworld as pw
    x = np.ascontiguousarray(np.concatenate([np.zeros(int(.02 * sr)), x, np.zeros(int(.02 * sr))]))
    f0, t = pw.harvest(x, sr, f0_floor=90, f0_ceil=600, frame_period=2.0); f0 = pw.stonemask(x, f0, t, sr)
    return f0, pw.cheaptrick(x, f0, t, sr), pw.d4c(x, f0, t, sr)


def warp(sp, k):
    """스펙트럼 모양을 위로 늘림 = 입과 목이 작아짐"""
    n = sp.shape[1]; q = np.arange(n) / k; i = np.minimum(q.astype(int), n - 2); u = q - i
    return np.ascontiguousarray(sp[:, i] * (1 - u) + sp[:, i + 1] * u)


def synth(f0, sp, ap, sr):
    import pyworld as pw
    y = pw.synthesize(np.ascontiguousarray(f0), np.ascontiguousarray(sp), np.ascontiguousarray(ap), sr, frame_period=2.0)
    n = int(len(y) * SR / sr); N = len(y); Y = np.fft.rfft(y); Z = np.zeros(n // 2 + 1, complex); m = min(len(Y), len(Z)); Z[:m] = Y[:m]
    return np.fft.irfft(Z, n) * n / N


def melody(n, base, r, q, ex):
    """다섯 음 위를 살짝살짝 오르내리는 가락. 물음표는 끝이 오르고, 느낌표는 전체가 조금 높다."""
    ladder = np.array([o * 12 + s for o in range(2, 9) for s in SCALE]); k = int(np.argmin(abs(ladder - base))) + (1 if ex else 0); p, out = 0, []
    for i in range(n):
        p = int(np.clip(p + r.choice([-2, -1, -1, 0, 1, 1, 2]), -2, 3)); e = 0
        if i == n - 1:
            e = 3 if q else 2 if ex else -1
        out.append(ladder[k + p + e])
    return out


def syllable(x, sr, note, fs, dur, r, wob=0.0, bend=0.0, cache={}):
    k = id(x)
    if k not in cache:
        cache[k] = world(x, sr)
    f0, sp, ap = cache[k]; v = np.where(f0 > 0)[0]
    a = max(0, (v[0] if len(v) else 10) - 14); b = min(len(f0) - 1, (v[-1] if len(v) else len(f0) - 1)); n = int(dur / .002)
    on = min(18, n // 3); body = a + on + (np.linspace(0, 1, n - on) ** 1.0) * max(1, (b - a - on) * .72)      # 첫소리는 그대로, 모음은 짧게
    idx = np.concatenate([np.arange(a, a + on), body]).clip(0, len(f0) - 1).astype(int); u = np.linspace(0, 1, n)
    g = hz(note) * 2 ** ((-1.6 * np.exp(-u * 9) + bend * u ** 2 + .35 * np.sin(np.pi * u)) / 12) * (1 + wob * np.sin(2 * np.pi * 13 * u * dur + r.uniform(0, 6)))
    vo = f0[idx] > 0; vo[on + 4:] = True; y = synth(np.where(vo, g, 0), warp(sp[idx], fs), warp(ap[idx], fs), sr)
    t = np.arange(len(y)) / SR; T = len(y) / SR
    y = y * np.minimum(1, t / .003) * np.clip((T - t) / .028, 0, 1) ** .8
    return y / (np.sqrt((y ** 2).mean()) + 1e-9) * .16


def soften(x):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    return np.fft.irfft(X / np.sqrt(1 + (f / 7800) ** 6) / np.sqrt(1 + (170 / f) ** 4), len(x))


def room(x):
    y = x.copy()
    for ms, g in ((11, .16), (19, .11), (31, .07), (47, .045)):
        d = int(SR * ms / 1000); y[d:] += x[:-d] * g
    return y


def say_A(text, who, cps, bk, sr, r):
    base, fs, wob, _ = CAST[who]; ch = [(i, c) for i, c in enumerate(text) if "가" <= c <= "힣" or c in "ㅎ"]; q, ex = "?" in text, "!" in text or "~" in text; out = np.zeros(int(SR * (len(text) / cps + .7)))
    for det, k, dl, g in (((0, 1, 0, 1.0),) if who != "crowd" else ((-5, .93, .010, .62), (0, 1, 0, .75), (4, 1.08, .016, .55))):
        for j, ((i, c), note) in enumerate(zip(ch, melody(len(ch), base + det, r, q, ex))):
            c = {"ㅎ": "흐"}.get(c, c); last = j == len(ch) - 1; d = .20 if last else .098
            y = syllable(bk[c], sr, note, fs * k, d, r, wob, bend=(3.0 if q or ex else -2.0) if last else 0); a = int(SR * (i / cps + dl)); out[a:a + len(y)] += y[:len(out) - a] * g
    return out


def tidy(x, sr, gap=.14):
    """앞뒤의 숨소리·빈틈을 자르고, 문장 중간의 긴 쉼은 gap 초로 줄인다."""
    seg = segments(x, sr, .06, .09); out = []
    for k, (a, b) in enumerate(seg):
        a = max(0, a - int(.012 * sr)); b = min(len(x), b + int(.025 * sr))
        if k:
            out.append(np.zeros(int(min(gap, max(0, (a - prev) / sr)) * sr)))
        out.append(x[a:b]); prev = b
    return np.concatenate(out)


def line_voice(root, v, idx, text):
    """문장 음성. 너무 짧은 감탄사(...아!)는 합성이 비어 나올 때가 있어 글자별 음성에서 가져온다."""
    if len([c for c in text if "가" <= c <= "힣"]) == 1:
        bk, sr = bank(root, v, only=text.strip(".!~ ")); return bk[text.strip(".!~ ")], sr
    x, sr = rd(glob.glob(f"{root}/babble-{v}/narration/*line{idx}.wav")[0]); return tidy(x, sr), sr


def say_B(idx, text, who, cps, root, r):
    base, fs, wob, vo = CAST[who]; lim = max(.42, len(text) / cps * 1.32); out = np.zeros(int(SR * (lim + .5))); cast = ((vo, 0, 1, 0, 1.0),) if who != "crowd" else (("leda", 0, 1, 0, .8), ("aoede", -3, .94, .018, .6), ("puck", 3, 1.08, .030, .5))
    T = None
    for v, det, k, dl, g in cast:
        x, sr = line_voice(root, v, idx, text); f0, sp, ap = world(x, sr); T = T or min(lim, len(x) / sr)      # 합창은 길이를 맞춘다
        n = int(T / .002); q = np.linspace(0, len(f0) - 1, n).astype(int); vv = f0[f0 > 0]; assert len(vv) > 20, (text, v, "목소리가 비어 있음")
        m = np.exp(np.log(vv).mean()); t = hz(base + det + 1); g0 = np.where(f0[q] > 0, t * (np.maximum(f0[q], 1) / m) ** 1.35, 0) * (1 + wob * np.sin(np.arange(n) * .002 * 2 * np.pi * 9))
        if n * .002 < .45:                        # 감탄사는 끝을 올려 깜짝 놀라게
            g0 = g0 * 2 ** (np.linspace(-1, 4, n) / 12)
        y = synth(np.clip(g0, 0, 1050), warp(sp[q], fs * k), warp(ap[q], fs * k), sr); y = y / np.sqrt((y ** 2).mean()) * .15; a = int(SR * dl); out[a:a + len(y)] += y[:len(out) - a] * g
    return out


def say_C(text, who, cps, r):
    base, _, wob, _ = CAST[who]; ch = [(i, c) for i, c in enumerate(text) if "가" <= c <= "힣" or c in "ㅎ"]; q, ex = "?" in text, "!" in text or "~" in text; out = np.zeros(int(SR * (len(text) / cps + .7)))
    for det, g in (((0, 1.0),) if who != "crowd" else ((-5, .6), (0, .8), (4, .5))):
        for (i, c), note in zip(ch, melody(len(ch), base + det + 7, r, q, ex)):
            jung = (ord(c) - 0xAC00) % 588 // 28 if c != "ㅎ" else 0; n = int(SR * .13); t = np.arange(n) / SR; f = hz(note) * (1 - .34 * np.exp(-t / .013)) * (1 + wob * np.sin(2 * np.pi * 13 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
            o = .10 + .22 * (jung in (0, 2, 4, 6)) ; y = (np.sin(ph) + o * np.sin(2 * ph) + .10 * np.sin(3 * ph) * np.exp(-t / .02)) * np.minimum(1, t / .003) * np.exp(-t / .042) * np.clip((t[-1] - t) / .03, 0, 1); a = int(SR * i / cps); out[a:a + n] += y[:len(out) - a] * .34 * g
    return out


def make(root, post, style):
    au = json.loads((Path(post) / "audio.json").read_text(encoding="utf-8")); ev = [e for e in au["events"] if e[0] == "babble"]; bk, sr = bank(root); res = []
    for i, (_, t, text, who, cps) in enumerate(ev):
        r = np.random.default_rng(100 + i)
        y = say_A(text, who, cps, bk, sr, r) if style == "A" else say_B(i, text, who, cps, root, r) if style == "B" else say_C(text, who, cps, r)
        y = room(soften(y)); act = y[np.abs(y) > .02 * np.abs(y).max()]; y = y / np.sqrt((act ** 2).mean()) * {"A": .150, "B": .150, "C": .125}[style]
        res.append((t, np.tanh(y * 1.15) / 1.15))
    return res


if __name__ == "__main__":
    root, post, style, out = sys.argv[1:5]; Path(out).mkdir(parents=True, exist_ok=True)
    for i, (t, y) in enumerate(make(root, post, style)):
        with wave.open(f"{out}/{i:02d}.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
