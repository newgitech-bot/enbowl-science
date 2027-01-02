#!/usr/bin/env python3
"""복제 목소리의 말끝을 재고, 후보 중 가장 자연스러운 것을 고르고, 남은 어색함만 살짝 다듬는다 (praat-parselmouth).
준서님 실제 녹음 기준(2026-11-23): 평서문 끝은 보통 높이보다 7~10반음 아래로 가라앉고, 끝의 올라감은 1반음 이하, 약 0.2초에 걸쳐 사라진다. 쉼표 앞에서도 크게 올라가지 않는다."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np, parselmouth as pm
from parselmouth.praat import call
SR = 24000


def load(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(raw, np.float32).astype(float)


def db(x, w=.015):
    n = int(SR * w); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))[::120]; return 20 * np.log10(e / (np.percentile(e, 98) + 1e-9) + 1e-6)     # 5ms 간격


def pitch(x):
    p = pm.Sound(x, SR).to_pitch_ac(time_step=.005, pitch_floor=65, pitch_ceiling=330, octave_jump_cost=.9, voiced_unvoiced_cost=.14); return p.xs(), p.selected_array["frequency"]


def norm(t): return re.sub(r"[^가-힣0-9]", "", t)


DIG = "영일이삼사오육칠팔구"; NAT = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"]


def ko(t):
    t = re.sub(r"(?<=\d)\s*(bit|px|pt|ft|p)(?![A-Za-z])|(?<=\d)\s*비트", "피트", t)      # 받아쓰기가 '피트' 를 이렇게 적곤 한다
    def nat(m): n = int(m.group(1)); return (["", "열", "스물", "서른"][n // 10] + NAT[n % 10] if 0 < n < 40 else m.group(1)) + m.group(2)
    def sino(m):
        n = int(m.group(0)); o = ""
        for v, u in ((1000, "천"), (100, "백"), (10, "십")): q, n = divmod(n, v); o += ("" if q == 1 else DIG[q]) + u if q else ""
        return o + (DIG[n] if n or not o else "")
    return re.sub(r"\d+", sino, re.sub(r"(\d+)\s*(쪽|명|개|살|번째|가지|마리|시간|시)", nat, t.replace("%", "퍼센트")))


def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, cb in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (ca != cb))
    return d[len(b)]


def runs(x, th=-33, gap=.10):
    """소리 나는 구간 [(시작, 끝)]. gap 보다 짧은 틈은 잇는다"""
    v = db(x) > th; r, a = [], None
    for k in range(len(v) + 1):
        on = k < len(v) and v[k]
        if on and a is None: a = k
        if not on and a is not None: r.append([a * .005, k * .005]); a = None
    m = r[:1]
    for q in r[1:]:
        if q[0] - m[-1][1] < gap: m[-1][1] = q[1]
        else: m.append(q)
    return [q for q in m if q[1] - q[0] > .08]


def phrase_ends(x, text):
    """문장부호마다 [부호, 구절 끝 시각]. 글자 비율로 예상한 자리와 가까운 쉼을 순서대로 고른다"""
    R = runs(x); T0, T1 = R[0][0], R[-1][1]; pun = [(c, len(norm(text[:j]))) for j, c in enumerate(text) if c in ",.?"]; N = len(norm(text)); gaps = [(R[i][1], R[i + 1][0]) for i in range(len(R) - 1)]; out, last = [], -1
    for c, n in pun[:-1]:
        e = T0 + (T1 - T0) * n / N; cand = [(abs(a - e) - 1.5 * min(b - a, .5), i) for i, (a, b) in enumerate(gaps) if i > last and abs(a - e) < .9]
        if cand: _, i = min(cand); last = i; out.append([c, gaps[i][0]])
    return out + [[pun[-1][0], T1]], (T0, T1)


def ends(x, text):
    """구절 끝마다: rise = 마지막 음절 안에서 바닥부터 끝까지 올라간 반음, low = 끝 높이(보통 높이 대비), syl = 마지막 음절 길이"""
    pe, span = phrase_ends(x, text); t, f = pitch(x); med = np.median(f[f > 0]); d = db(x); o = []
    for c, te in pe:
        w = (t > te - .34) & (t <= te + .02) & (f > 0); st = 12 * np.log2(f[w] / med); tt = t[w]
        if len(st) < 8: o.append(dict(c=c, t=te, rise=0, low=-8, syl=.25)); continue      # 잴 수 없으면 건드리지 않는다
        fin = np.median(st[-5:]); k = int(np.argmin(st[:-3])); i1 = int(te / .005); a0 = max(0, i1 - 60); i0 = a0 + int(np.argmax(d[a0:i1])); top = d[i0]   # 마지막 음절 시작 = 봉우리 앞 에너지 골
        while i0 > max(0, i1 - 130) and d[i0 - 1] > top - 13: i0 -= 1
        o.append(dict(c=c, t=round(te, 3), rise=round(float(max(0, fin - st[k])), 1), low=round(float(fin), 1), syl=round((i1 - i0) * .005, 2), tmin=round(float(tt[k]), 3)))
    return o, med, span


def score(x, text, hyp):
    o, med, span = ends(x, text); a, b = norm(text), norm(ko(hyp)); cer = lev(a, b) / len(a); rate = (span[1] - span[0]) / len(a); s = 2.5 * cer + 1.2 * max(0, abs(rate - .128) - .02) * 10 / 10; why = [f"오독 {cer:.2f}", f"속도 {rate:.3f}"]
    for q in o:
        if q["c"] == ".": s += .06 * max(0, q["rise"] - 1.5) + .04 * max(0, q["low"] + 4) + .5 * max(0, q["syl"] - .45)
        elif q["c"] == ",": s += .025 * max(0, q["rise"] - 3) + .4 * max(0, q["syl"] - .42)
        why.append(f"{q['c']}{q['rise']:+.0f}/{q['low']:+.0f}/{q['syl']:.2f}")
    return s, " ".join(why), o


def cut_tail(x, words, text):
    """뒤에 붙인 말을 떼어 낸다: 본문 글자 수를 다 채운 단어 뒤에서 가장 조용한 자리"""
    n, acc = len(norm(text)), 0; hyp = [(a, b, norm(ko(w))) for a, b, w in words]; best = None
    for i, (a, b, w) in enumerate(hyp[:-1]):
        acc += len(w)
        if any(k in hyp[i + 1][2] for k in ("그럼", "그러면", "그런")) and abs(acc - n) <= 6: best = i
    if best is None: return None, words
    a, b = hyp[best][1] - .12, hyp[best + 1][0] + .12; d = db(x); i0, i1 = int(a / .005), max(int(a / .005) + 2, int(b / .005)); k = (i0 + int(np.argmin(d[i0:i1]))) * .005
    if d[int(k / .005)] > -24: return None, words                       # 쉬지 않고 이어 읽은 것은 못 쓴다
    return x[:int(k * SR)], words[:best + 1]


def polish(x, text, log=None):
    """남은 말끝만 PSOLA 로 살짝: 평서문 끝올림은 내려가게, 쉼표 앞 큰 올림은 1/3 로, 늘어진 마지막 음절은 줄이고, 끝은 천천히 사라지게"""
    o, med, (T0, T1) = ends(x, text); s = pm.Sound(x, SR); man = call(s, "To Manipulation", .005, 65, 330); pt = call(man, "Extract pitch tier"); dt = call(man, "Extract duration tier"); n = call(pt, "Get number of points"); P = [[call(pt, "Get time from index", i + 1), call(pt, "Get value at index", i + 1)] for i in range(n)]; ch = False; st = lambda f: 12 * np.log2(f / med); hz = lambda q: med * 2 ** (q / 12)  # noqa: E731
    for q in o:
        te = q["t"]; idx = [i for i, (t, _) in enumerate(P) if te - .36 < t <= te + .03]
        if len(idx) >= 4:
            if q["c"] == "." and (q["rise"] > 1.5 or q["low"] > -4):
                tm = min(q.get("tmin", te - .2), te - .10); base = min(st(P[i][1]) for i in idx if P[i][0] <= tm + .02) if any(P[i][0] <= tm + .02 for i in idx) else -6; ta = max(tm - .05, te - .30); ya = np.interp(ta, [p[0] for p in P], [st(p[1]) for p in P]); goal = min(-7.5, base - 1)
                for i in idx:
                    if P[i][0] >= ta: k = min(1, (P[i][0] - ta) / max(.05, te - ta)); P[i][1] = hz(ya + (goal - ya) * (1 - (1 - k) ** 1.6))
                ch = True; log is not None and log.append(f"{te:.2f}s 끝올림 {q['rise']}→내림")
            elif q["c"] == "," and q["rise"] > 3:
                tm = q.get("tmin", te - .2); y0 = np.interp(tm, [p[0] for p in P], [st(p[1]) for p in P]); lim = .35
                for i in idx:
                    if P[i][0] >= tm: y = st(P[i][1]); P[i][1] = hz(y0 + (y - y0) * (lim if y > y0 else 1))
                ch = True; log is not None and log.append(f"{te:.2f}s 쉼표 올림 {q['rise']}→{q['rise'] * lim:.1f}")
        if q["c"] in ".," and q["syl"] > .5:
            r = max(.8, .45 / q["syl"]); a = te - q["syl"] * .85; [call(dt, "Add point", tt, v) for tt, v in ((a - .01, 1), (a, r), (te - .03, r), (te - .02, 1))]; ch = True; log is not None and log.append(f"{te:.2f}s 끝음절 {q['syl']}→{q['syl'] * r:.2f}초")
    if ch:
        call(pt, "Remove points between", 0, len(x) / SR + 1); [call(pt, "Add point", t, v) for t, v in P]; call([man, pt], "Replace pitch tier"); call([man, dt], "Replace duration tier") if call(dt, "Get number of points") else None; y = call(man, "Get resynthesis (overlap-add)").values[0]
    else: y = x.copy()
    R = runs(y); a, b = max(0, int((R[0][0] - .05) * SR)), min(len(y), int((R[-1][1] + .22) * SR)); y = y[a:b].copy(); m = int(.17 * SR); k = min(m, len(y)); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5; h = int(.012 * SR); y[:h] *= np.linspace(0, 1, h)
    return y


def best(post, lab):
    """줄마다 점수가 가장 낮은(잘 읽고 말끝이 자연스러운) 후보를 고른다"""
    L = json.loads((Path(post) / "narration.json").read_text(encoding="utf-8"))["lines"]; out = {}
    for i, ln in enumerate(L):
        c = []
        for j in sorted(Path(lab).glob(f"{i:02d}_*.json")):
            for r in json.loads(j.read_text(encoding="utf-8")):
                x, w = load(Path(lab) / r["file"]), r["words"]
                if r["tail"]: x, w = cut_tail(x, w, r["text"])
                if x is None or not runs(x): continue
                hyp = "".join(q[2] for q in w); s, why, _ = score(x, dot(ln["text"]), hyp); c.append((s, r["file"], why, hyp, r))
        if not c: raise SystemExit(f"{i}번 줄({ln['scene']}) 후보가 없어요")
        c.sort(key=lambda z: z[0]); out[i] = c[0][4]; print(f"{i:02d} {ln['scene']}: {c[0][1]} 점수 {c[0][0]:.2f} {c[0][2]} |{c[0][3]}", "" if c[0][0] < .4 else "  <- 들어 보고 확인 필요", flush=True)
    return out


def dot(t): return t if re.search(r"[,.?]\s*$", t) else t.rstrip("!~ ") + "."


def main(post, lab):
    """후보 폴더에서 줄마다 하나를 골라 자르고, 말끝을 다듬고, 크기를 맞춰 narration_clone/ 과 durations.json 을 만든다"""
    import soundfile as sf
    post, lab = Path(post), Path(lab); spec = json.loads((post / "narration.json").read_text(encoding="utf-8")); L = spec["lines"]; B = best(post, lab); out = post / "narration_clone"; out.mkdir(exist_ok=True); info, para = [], -1
    for i, ln in enumerate(L):
        para += 1 if i == 0 or ln.get("break_before") or ln["scene"] == "summary" else 0; r = B[i]; x = load(lab / r["file"])
        if r["tail"]: x, _ = cut_tail(x, r["words"], r["text"])
        lg = []; y = polish(x, dot(ln["text"]), lg); d = db(y); loud = y[(np.repeat(d > -25, 120))[:len(y)]] if len(d) * 120 >= len(y) else y; y = y * (10 ** (-19 / 20) / np.sqrt((loud ** 2).mean())); pk = np.abs(y).max(); y = y if pk < .93 else np.tanh(y / .93 * .9) / np.tanh(.9 * pk / .93) * .93
        f = f"{i:02d}_{ln['scene']}.wav"; sf.write(str(out / f), y, SR, subtype="PCM_16"); info.append({**ln, "file": f, "duration": round(len(y) / SR, 3), "para": para}); print(f, round(len(y) / SR, 2), *lg, flush=True)
    (out / "durations.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
