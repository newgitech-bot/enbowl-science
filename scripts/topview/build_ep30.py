"""EP.30 타임라인·자막·오디오·content.json 을 나레이션 길이에 맞춰 만든다. python scripts/topview/build_ep30.py"""
import json, re, sys, wave
from pathlib import Path
import numpy as np
POST = Path("posts/2027-01-04-EP30"); ND = POST / "narration_clone"; LEAD = .12
L = json.load(open(POST / "narration.json"))["lines"]; para, dur = -1, []
nd = {d["scene"]: d for d in json.load(open(ND / "durations.json"))} if (ND / "durations.json").exists() else {}
for i, x in enumerate(L):
    para += 1 if i == 0 or x.get("break_before") else 0; d = nd.get(x["scene"], {}); dur.append((x["scene"], d.get("file", f"{i:02d}_{x['scene']}.wav"), d.get("duration", round(len(x["text"]) / 7.6, 2)), d.get("para", para)))
EXTRA = {"test": .9, "rev": 1.0, "sum31": .5, "summary": 3.0}        # 그림을 더 볼 시간
shots, t = [], 0.0
for i, (n, f, d, p) in enumerate(dur):
    gap = EXTRA.get(n, 0) + (0 if n == "summary" else .2 if i + 1 < len(dur) and dur[i + 1][3] == p else .5); e = t + LEAD + d + gap
    shots.append({"name": n, "start": round(t, 3), "end": round(e, 3), "voice": round(t + LEAD, 3), "dur": d, "file": f}); t = e


def pauses(f):
    """wav 안의 쉼 [(시작, 끝)]"""
    w = wave.open(str(f)); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; n = int(sr * .02); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same")); q = e < e.max() * .06; out, a = [], None
    for k in range(0, len(q), n // 4):
        if q[k] and a is None: a = k
        if not q[k] and a is not None: out += [(a / sr, k / sr)] if a > 0 and (k - a) / sr > .12 else []; a = None
    return out


def charmap(text, sh):
    """글자 위치 → 줄 안의 시각. 문장부호를 가장 그럴듯한 쉼에 맞춘다 (긴 쉼 우선, 순서 유지)"""
    f = ND / sh["file"]; d = sh["dur"]; pun = [j for j, c in enumerate(text) if c in ",.?" and j < len(text) - 1]; ps = pauses(f) if f.exists() else []
    if not pun or not ps: return [[0, 0], [len(text), d]]
    best = {(-1, -1): (0, [])}
    for i, j in enumerate(pun):
        e = d * (j + 1) / len(text); nb = {}
        for (_, k0), (c0, path) in best.items():
            for k in range(k0 + 1, len(ps)):
                a, b = ps[k]; c = c0 + abs((a + b) / 2 - e) - 1.6 * min(b - a, .5)
                if (i, k) not in nb or c < nb[(i, k)][0]: nb[(i, k)] = (c, path + [k])
            c = c0 + .8; nb[(i, k0)] = min(nb.get((i, k0), (9e9, 0)), (c, path + [None]), key=lambda z: z[0])
        best = nb
    path = min(best.values(), key=lambda z: z[0])[1]; m = [[0, 0]]
    for j, k in zip(pun, path):
        if k is not None: m += [[j, ps[k][0]], [j + 2, ps[k][1]]]
    return m + [[len(text), d]]


for x, sh in zip(L, shots): sh["map"] = charmap(x["text"], sh)
T = round(t, 2); S = {s["name"]: s for s in shots}
json.dump({"shots": shots, "total": T, "subtitles": []}, open(POST / "timeline.json", "w"), indent=1)
TXT = {x["scene"]: x["text"] for x in L}
def tw(n, w): s = TXT[n]; m = np.array(S[n]["map"]); return S[n]["voice"] + float(np.interp(s.index(w), m[:, 0], m[:, 1]))
st = lambda n: S[n]["start"]  # noqa: E731
ev = [["pop", .35, .5], ["slide", tw("hook", "사십오") - .1, 1.2, .4], ["pop", tw("hook", "사십오") + 1.1, .5], ["whoosh", tw("hook", "왜") - .05, .45], ["tick", tw("hook", "왜") + .3, .5], ["whoosh", st("skid") - .4, .5],
      ["roll", st("skid") + .5, 2.2, .45], ["whoosh", tw("skid", "마른"), .4], ["roll", tw("skid", "마른") + .2, 1.8, .6], ["strike10", tw("skid", "마른") + 2.0, .55], ["pop", tw("skid", "여기가"), .6],
      ["tick", st("fric") + .25, .6], ["slide", tw("fric", "다섯") - .3, .6, .5], ["pop", tw("fric", "다섯") + .1, .6], ["slide", st("room") + .2, 1.1, .4], ["whoosh", tw("room", "오일이 삼십오") - .4, .5], ["pop", tw("room", "이십오 피트"), .6], ["tick", tw("room", "이십오 피트") + .5, .5], ["tick", tw("room", "사십오") - .1, .5], ["pop", tw("room", "십오 피트만"), .6],
      ["whoosh", st("test"), .4], ["roll", st("test") + .7, 2.0, .6]] + [[("thud", "strike10", "tick", "tick")[i], st("test") + 3.45 + .38 * i, (.5, .6, .6, .6)[i]] for i in range(4)]
ev += [["whoosh", st("angle") + .2, .55], ["pop", tw("angle", "오 도"), .5], ["slide", tw("angle", "일 피트 갈") - .1, 1.1, .45], ["pop", tw("angle", "한 보드"), .6], ["whoosh", st("shift") - .1, .45], ["slide", tw("shift", "일 피트"), .9, .45], ["boing", tw("shift", "일 피트") + 1.0, .3], ["slide", tw("shift", "한 보드"), .9, .45], ["chime", tw("shift", "한 보드") + .9, .5],
       ["whoosh", st("usbc") - .2, .5], ["tick", tw("usbc", "삼십오"), .6], ["tick", tw("usbc", "삼십팔"), .6], ["tick", tw("usbc", "사십오"), .6]] + [["tick", tw("sum31", "길이에서") + .15 + .09 * i, .35] for i in range(11)]
ev += [["chime", tw("sum31", "전부") + .1, .6], ["whoosh", st("rev") - .4, .45], ["tick", tw("rev", "칠번"), .5], ["roll", tw("rev", "서는 자리") + .3, 1.7, .6], ["strike10", tw("rev", "서는 자리") + 2.0, .6], ["whoosh", st("summary") - .2, .45], ["roll", st("summary") + .7, 1.5, .4], ["chime", st("summary") + 1.6, .5]]
ev = [[e[0], round(e[1], 3)] + e[2:] for e in ev] + [["voice", s["voice"], str(ND / s["file"])] for s in shots]
json.dump({"duration": T, "bgm_style": "pizzicato", "bgm_seed": 30, "events": ev}, open(POST / "audio.json", "w"), ensure_ascii=False, indent=1)


def submap(text, sub, sh):
    """소리의 쉼 시각(대본 기준)을 자막 문장의 같은 문장부호 자리로 옮긴다"""
    pj = lambda q: [j for j, c in enumerate(q) if c in ",.?" and j < len(q) - 1]  # noqa: E731
    a, b = pj(text), pj(sub); assert len(a) == len(b), (text, sub); m = np.array(sh["map"]); g = lambda j: float(np.interp(j, m[:, 0], m[:, 1])); o = [[0, 0]]  # noqa: E731
    for i, j in zip(a, b): o += [[j, g(i)], [j + 2, g(i + 2)]]
    return np.array(o + [[len(sub), sh["dur"]]])


def chunks(text, mx=19):
    """쉼표·마침표에서 먼저 끊고, 긴 구절만 강조 표시(*) 밖의 가운데 띄어쓰기에서 나눈다"""
    out = []
    for ph in re.split(r"(?<=[,.?])\s+", text.strip()):
        todo = [ph]
        while todo:
            q = todo.pop(0); w = q.replace("*", "")
            sp = [i for i, c in enumerate(q) if c == " " and q[:i].count("*") % 2 == 0]
            if len(w) <= mx or not sp: out.append(q.rstrip(",.")); continue
            i = min(sp, key=lambda i: abs(len(q[:i].replace("*", "")) - len(w) / 2)); todo = [q[:i], q[i + 1:]] + todo
    return out


subs = []
for x, sh in zip(L, shots):
    cl = x["sub"].replace("*", ""); m = submap(x["text"], cl, sh); i = 0
    for q in chunks(x["sub"]):
        w = q.replace("*", ""); j = cl.index(w, i); i = j + len(w); subs.append({"start": round(sh["voice"] + float(np.interp(j, m[:, 0], m[:, 1])), 2), "end": round(sh["voice"] + float(np.interp(i, m[:, 0], m[:, 1])), 2), "text": q})
for p, n in zip(subs, subs[1:]):          # 짧은 쉼에서는 자막을 끊지 않는다
    if 0 < n["start"] - p["end"] < .7: p["end"] = n["start"]
json.dump({"shots": shots, "total": T, "subtitles": subs}, open(POST / "timeline.json", "w"), ensure_ascii=False, indent=1)
json.dump({"format": "reel", "style": "topview-2d", "ep": 30, "publish_date": "2027-01-04", "kind": "볼링 물리 기초", "thumb_offset_ms": int(tw("hook", "왜") * 1000) + 800,
           "source": {"short": "USBC Entry Angle · AIP Advances", "citation": "Stremmel, N. Entry Angle, Part 1~3. USBC. / Ji, S. S. M., Yang, S., Dominguez, W., Hooper, C. G., & Bester, C. (2025). Using physics simulations to find targeting strategies in competitive tenpin bowling. AIP Advances, 15(4), 045222.", "url": "https://doi.org/10.1063/5.0247761"},
           "narration": {"voice": "clone", "dir": ND.name}}, open(POST / "content.json", "w"), ensure_ascii=False, indent=1)
print("총", T); [print(f"{s['name']:8s}{s['start']:7.2f} {s['end']:7.2f} 목소리 {s['dur']}") for s in shots]
