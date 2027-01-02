"""EP.30 타임라인·자막·오디오·content.json 을 나레이션 길이에 맞춰 만든다. python scripts/topview/build_ep30.py"""
import json, sys
from pathlib import Path
POST = Path("posts/2027-01-04-EP30"); ND = POST / "narration_clone"; LEAD = .12
L = json.load(open(POST / "narration.json"))["lines"]; para, dur = -1, []
nd = {d["scene"]: d for d in json.load(open(ND / "durations.json"))} if (ND / "durations.json").exists() else {}
for i, x in enumerate(L):
    para += 1 if i == 0 or x.get("break_before") else 0; d = nd.get(x["scene"], {}); dur.append((x["scene"], d.get("file", f"{i:02d}_{x['scene']}.wav"), d.get("duration", round(len(x["text"]) / 7.6, 2)), d.get("para", para)))
EXTRA = {"test": .9, "sum31": .5, "summary": 3.0}        # 그림을 더 볼 시간
shots, t = [], 0.0
for i, (n, f, d, p) in enumerate(dur):
    gap = EXTRA.get(n, 0) + (0 if n == "summary" else .2 if i + 1 < len(dur) and dur[i + 1][3] == p else .5); e = t + LEAD + d + gap
    shots.append({"name": n, "start": round(t, 3), "end": round(e, 3), "voice": round(t + LEAD, 3), "dur": d, "file": f}); t = e
T = round(t, 2); S = {s["name"]: s for s in shots}
json.dump({"shots": shots, "total": T, "subtitles": []}, open(POST / "timeline.json", "w"), indent=1)
TXT = {x["scene"]: x["text"] for x in L}
def tw(n, w): s = TXT[n]; return S[n]["voice"] + S[n]["dur"] * s.index(w) / len(s)
st = lambda n: S[n]["start"]  # noqa: E731
ev = [["pop", .35, .5], ["slide", tw("hook", "사십오") - .1, 1.2, .4], ["pop", tw("hook", "사십오") + 1.1, .5], ["whoosh", tw("hook", "왜") - .05, .45], ["tick", tw("hook", "왜") + .3, .5], ["whoosh", st("skid") - .4, .5],
      ["roll", st("skid") + .5, 2.2, .45], ["whoosh", tw("skid", "마른"), .4], ["roll", tw("skid", "마른") + .2, 1.8, .6], ["strike10", tw("skid", "마른") + 2.0, .55], ["pop", tw("skid", "여기가"), .6],
      ["tick", st("fric") + .25, .6], ["slide", tw("fric", "다섯") - .3, .6, .5], ["pop", tw("fric", "다섯") + .1, .6], ["slide", st("room") + .2, 1.1, .4], ["whoosh", tw("room", "오일이 삼십오") - .4, .5], ["pop", tw("room", "이십오 피트"), .6], ["tick", tw("room", "이십오 피트") + .5, .5], ["tick", tw("room", "사십오") - .1, .5], ["pop", tw("room", "십오 피트만"), .6],
      ["whoosh", st("test"), .4], ["roll", st("test") + .7, 2.0, .6]] + [[("thud", "strike10", "tick", "tick")[i], st("test") + 3.45 + .38 * i, (.5, .6, .6, .6)[i]] for i in range(4)]
ev += [["whoosh", st("angle") + .2, .55], ["pop", tw("angle", "오 도"), .5], ["slide", tw("angle", "일 피트 갈") - .1, 1.1, .45], ["pop", tw("angle", "한 보드"), .6], ["whoosh", st("shift") - .1, .45], ["slide", tw("shift", "일 피트"), .9, .45], ["boing", tw("shift", "일 피트") + 1.0, .3], ["slide", tw("shift", "한 보드"), .9, .45], ["chime", tw("shift", "한 보드") + .9, .5],
       ["whoosh", st("usbc") - .2, .5], ["tick", tw("usbc", "삼십오"), .6], ["tick", tw("usbc", "삼십팔"), .6], ["tick", tw("usbc", "사십오"), .6]] + [["tick", tw("sum31", "길이에서") + .15 + .09 * i, .35] for i in range(11)]
ev += [["chime", tw("sum31", "전부") + .1, .6], ["whoosh", st("rev") - .4, .45], ["tick", tw("rev", "칠번"), .5], ["roll", tw("rev", "서는 자리") + .5, 1.8, .6], ["strike10", tw("rev", "서는 자리") + 2.3, .6], ["whoosh", st("summary") - .2, .45], ["roll", st("summary") + .7, 1.5, .4], ["chime", st("summary") + 1.6, .5]]
ev = [[e[0], round(e[1], 3)] + e[2:] for e in ev] + [["voice", s["voice"], str(ND / s["file"])] for s in shots]
json.dump({"duration": T, "bgm_style": "pizzicato", "bgm_seed": 30, "events": ev}, open(POST / "audio.json", "w"), ensure_ascii=False, indent=1)
sys.path.insert(0, "scripts/character")
import subtitles  # noqa: E402
if nd: subs = subtitles.build(str(POST))
else:
    subs = []
    for x, s in zip(L, shots):
        cs = subtitles.chunks(x["sub"]); n = sum(len(q.replace("*", "")) for q in cs); a = s["voice"]
        for q in cs: d = s["dur"] * len(q.replace("*", "")) / n; subs.append({"start": round(a, 2), "end": round(a + d, 2), "text": q}); a += d
json.dump({"shots": shots, "total": T, "subtitles": subs}, open(POST / "timeline.json", "w"), ensure_ascii=False, indent=1)
json.dump({"format": "reel", "style": "topview-2d", "ep": 30, "publish_date": "2027-01-04", "kind": "볼링 물리 기초", "thumb_offset_ms": int(tw("hook", "왜") * 1000) + 800,
           "source": {"short": "USBC Entry Angle · AIP Advances", "citation": "Stremmel, N. Entry Angle, Part 1~3. USBC. / Ji, S. S. M., Yang, S., Dominguez, W., Hooper, C. G., & Bester, C. (2025). Using physics simulations to find targeting strategies in competitive tenpin bowling. AIP Advances, 15(4), 045222.", "url": "https://doi.org/10.1063/5.0247761"},
           "narration": {"voice": "clone", "dir": ND.name}}, open(POST / "content.json", "w"), ensure_ascii=False, indent=1)
print("총", T); [print(f"{s['name']:8s}{s['start']:7.2f} {s['end']:7.2f} 목소리 {s['dur']}") for s in shots]
