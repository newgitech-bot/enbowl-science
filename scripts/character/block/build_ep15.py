"""EP.15 'POV : 볼링 절망편' 타임라인·오버레이·오디오를 말풍선 목소리 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep15.py
결과: posts/2026-12-11-EP15/timeline.json(shots + marks), content.json(overlay), audio.json
목소리: 주인공 줄은 narration_clone/ 그대로, 옆 사람 줄(who=other)은 ffmpeg 로 음높이를 낮춘 voice_other/ 파일.
말풍선은 목소리 길이 + 0.6초 이상 띄운다. durations.json 이 없으면 어림 길이로 만든다(로컬 검수용).
"""
import json
import subprocess
from pathlib import Path

POST = Path("posts/2026-12-11-EP15")
NDIR = POST / "narration_clone"
ODIR = POST / "voice_other"
nar = json.load(open(POST / "narration.json", encoding="utf-8"))
lines = nar["lines"]
GUESS = {"dryer": 1.4, "deck": 1.1, "court1": 0.8, "court2": 1.3, "court3": 0.5, "court4": 0.5, "strike": 1.1,
         "split": 0.4, "ouch": 0.5, "spare": 1.3, "quit": 1.0}
info = {}
if (NDIR / "durations.json").exists():
    for d in json.load(open(NDIR / "durations.json", encoding="utf-8")):
        info[d["scene"]] = {"file": str(NDIR / d["file"]), "dur": d["duration"]}
    ODIR.mkdir(exist_ok=True)
    for ln in lines:
        if ln["who"] == "other":
            src = Path(info[ln["scene"]]["file"])
            dst = ODIR / src.name
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-af",
                            "asetrate=24000*0.84,aresample=24000,atempo=1.19", str(dst)], check=True)
            out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(dst)],
                                 capture_output=True, text=True).stdout
            info[ln["scene"]] = {"file": str(dst), "dur": float(out)}
else:
    print("durations.json 없음: 어림 길이로 만든다")
    for ln in lines:
        info[ln["scene"]] = {"file": None, "dur": GUESS[ln["scene"]]}
V = {k: v["dur"] for k, v in info.items()}
PAD = 0.6

# ---------------- 장면 길이와 장면 안 시각 ----------------
marks, bubbles, voices = {}, [], []   # bubbles: (절대 시작, 끝, 글, x, y, kind, tail)


def bub(scene_t0, a, b, text, x=540, y=1150, kind="think", tail="left"):
    bubbles.append((round(scene_t0 + a, 3), round(scene_t0 + b, 3), text, x, y, kind, tail))


def voice(scene_t0, a, key):
    voices.append((round(scene_t0 + a, 3), key))


shots, t = [], 0.0
# 1 dryer
v0 = 1.0
ln = max(5.6, v0 + V["dryer"] + 1.6)
bub(t, v0, max(v0 + V["dryer"] + PAD, ln - 0.5), "바람이 왜 이렇게 *약해*...")
voice(t, v0, "dryer")
shots.append(("dryer", t, t + ln)); t += ln
# 2 deck
v1 = 1.5
turn = max(3.4, v1 + V["deck"] + PAD + 0.2)
clunk = turn + 0.85
ln = clunk + 2.9
bub(t, v1, turn + 0.1, "아 왜 안 내려와")
voice(t, v1, "deck")
bub(t, clunk + 0.75, ln - 0.25, "......")
marks["deck"] = {"turn": round(turn, 3), "clunk": round(clunk, 3)}
shots.append(("deck", t, t + ln)); t += ln
# 3 court: 나 → 옆 사람 → 나 → 옆 사람, 점점 빨라짐
starts, ends = [], []
s = 1.0
gaps = [0.3, 0.2, 0.12]
for j, key in enumerate(("court1", "court2", "court3", "court4")):
    starts.append(round(s, 3)); ends.append(round(s + V[key], 3))
    if j < 3:
        s = s + V[key] + gaps[j]
ln = ends[-1] + 1.3
NBX, NBY = 640, 520          # 옆 사람 머리 위 (제목·단계 표시 아래)
for j, key in enumerate(("court1", "court2", "court3", "court4")):
    me = j % 2 == 0
    txt = next(x["bubble"] for x in lines if x["scene"] == key)
    end = min(ln - 0.1, max(starts[j] + V[key] + PAD, starts[j + 1] + 0.5 if j < 3 else ln - 0.1))
    if me:
        bub(t, starts[j], end, txt, x=400, y=1180 - 40 * (j // 2), kind="say", tail="left")
    else:
        bub(t, starts[j], end, txt, x=NBX - 40 * (j // 2), y=NBY - 20 * (j // 2), kind="say", tail="right")
    voice(t, starts[j], key)
marks["court"] = {"starts": starts, "ends": [round(e + 0.15, 3) for e in ends]}
shots.append(("court", t, t + ln)); t += ln
# 4 strike
hit = 2.5
v2 = 0.75
close = hit + 1.35
mon = close + 1.5
sv = 0.75                       # '......하' 말풍선 뒤 '하' 까지
ln = mon + max(2.4, 0.25 + sv + V["split"] + PAD + 0.4)
bub(t, v2, max(v2 + V["strike"] + PAD, hit + 0.2), "오 이거 *들어갔다*", y=1340)   # 망원 컷에서 볼 경로를 가리지 않게 아래로
voice(t, v2, "strike")
bub(t, mon + 0.25, ln - 0.15, "......하")
voice(t, mon + 0.25 + sv, "split")
marks["strike"] = {"hit": hit, "close": round(close, 3), "monitor": round(mon, 3)}
shots.append(("strike", t, t + ln)); t += ln
# 5 ouch
ohit = 3.0
ln = ohit + max(2.4, V["ouch"] + 1.6)
bub(t, ohit + 0.05, max(ohit + 0.05 + V["ouch"] + PAD, ohit + 1.7), "*악!!*", x=540, y=1080, kind="say", tail="left")
voice(t, ohit + 0.05, "ouch")
marks["ouch"] = {"hit": ohit}
shots.append(("ouch", t, t + ln)); t += ln
# 6 spare
v3 = 0.5
go = max(2.4, v3 + V["spare"] + PAD + 0.2)
s_rel = go + 1.6
s_hit = s_rel + 0.9
s_fall = s_hit + 0.55
s_floor = s_fall + 0.9
ceil = s_floor + 1.9
qv = 0.8
ln = ceil + 0.35 + qv + V["quit"] + 2.0
bub(t, v3, go - 0.05, "그래 *스페어*라도 하자")
voice(t, v3, "spare")
bub(t, ceil + 0.35, ln, "......볼링 그만둘까", y=1120)
voice(t, ceil + 0.35 + qv, "quit")
marks["spare"] = {"go": round(go, 3), "ceil": round(ceil, 3)}
shots.append(("spare", t, t + ln)); t += ln
TOTAL = round(t, 2)
SH = {n: (a, b) for n, a, b in shots}

STAGES = {"dryer": "1프레임 · 투구 준비", "deck": "핀 세팅 대기", "court": "레인 커티시", "strike": "첫 투구",
          "ouch": "볼 리턴", "spare": "스페어 도전"}
ov = {
    "frames": int(round(TOTAL * 24)),
    "captions": [{"start": 0.0, "end": TOTAL + 1, "text": "POV : 볼링 *절망편*"}],
    "stage": [{"start": round(a + 0.15, 3), "end": round(b - 0.05, 3), "text": STAGES[n]} for n, a, b in shots],
    "thoughts": [{"start": a, "end": b, "text": x_, "x": x, "y": y, "kind": k, "tail": tl_}
                 for a, b, x_, x, y, k, tl_ in bubbles],
    "caption_style": "stroke",
    "subtitles": [],
}
c = json.load(open(POST / "content.json", encoding="utf-8")) if (POST / "content.json").exists() else {}
c.update({
    "format": "reel", "style": "block-character-pov", "ep": 15, "publish_date": "2026-12-11", "kind": "POV",
    "thumb_offset_ms": int(round((SH["strike"][0] + marks["strike"]["close"] + 0.6) * 1000)), "overlay": ov,
    "source": {"short": "자체 기획 (POV 절망편)", "citation": "자체 기획 (POV 절망편, 준서님 제공 상황)", "url": ""},
    "narration": {"voice": "clone", "dir": NDIR.name, "other": ODIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 ----------------
S = lambda n: SH[n][0]  # noqa: E731
ev = [["crowd", 0.0, TOTAL, 1.0]]
for n, a, b in shots[1:]:
    ev.append(["whoosh", round(a - 0.2, 3), 0.7])
for a, b, *_ in bubbles:
    ev.append(["pop", round(a, 3), 0.45])
ev.append(["dryer", 0.2, round(SH["dryer"][1] - SH["dryer"][0] - 0.2, 3), 1.0])
d0 = S("deck")
ev += [["whoosh", round(d0 + marks["deck"]["turn"], 3), 0.5], ["clunk", round(d0 + marks["deck"]["clunk"], 3), 1.0],
       ["whoosh", round(d0 + marks["deck"]["clunk"] + 0.2, 3), 0.9], ["thud", round(d0 + marks["deck"]["clunk"] + 0.9, 3), 0.5],
       ["clunk", round(d0 + marks["deck"]["clunk"] + 1.35, 3), 0.45]]
c0 = S("court")
ev += [["thud", round(c0 + 0.25, 3), 0.35], ["thud", round(c0 + 0.65, 3), 0.35]]
s0 = S("strike")
ev += [["roll", round(s0, 3), marks["strike"]["hit"], 0.9], ["pin_crash", round(s0 + marks["strike"]["hit"], 3), 1.0],
       ["whoosh", round(s0 + marks["strike"]["close"] - 0.15, 3), 0.6], ["whoosh", round(s0 + marks["strike"]["monitor"] - 0.15, 3), 0.6],
       ["drip", round(s0 + marks["strike"]["monitor"] + 0.1, 3), 0.9]]
o0 = S("ouch")
ev += [["slide", round(o0 + 0.2, 3), 1.2, 0.8], ["slide", round(o0 + 1.5, 3), 1.2, 0.6],
       ["roll", round(o0 + ohit - 1.25, 3), 1.25, 0.6], ["knock", round(o0 + ohit, 3), 1.0], ["thud", round(o0 + ohit + 0.02, 3), 0.5]]
p0 = S("spare")
for j in range(4):
    ev.append(["thud", round(p0 + go + 0.15 + j * 0.38, 3), 0.3])
ev += [["whoosh", round(p0 + s_rel - 0.1, 3), 0.8], ["heartbeat", round(p0 + s_rel + 0.1, 3), 0.8],
       ["knock", round(p0 + s_hit, 3), 0.55], ["thud", round(p0 + s_hit, 3), 0.9],
       ["whoosh", round(p0 + s_fall, 3), 0.9], ["fall", round(p0 + s_floor - 0.2, 3), 1.0],
       ["roll", round(p0 + s_hit + 0.2, 3), 2.0, 0.35],
       ["gutter", round(p0 + s_hit + 2.3, 3), 3.2, 1.0],
       ["gutter", round(TOTAL - 2.6, 3), 2.5, 0.8]]
for a, key in voices:
    if info[key]["file"]:
        ev.append(["voice", a, info[key]["file"]])
json.dump({"duration": TOTAL, "bgm_style": "funk", "bgm_seed": 15, "bgm_db": -14, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": round(a, 3), "end": round(b, 3)} for n, a, b in shots]
           + [{"name": "summary", "start": TOTAL, "end": TOTAL}], "total": TOTAL, "marks": marks},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n, a, b in shots:
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s)")
for a, b, x_, *_ in bubbles:
    print(f"  말풍선 {a:6.2f}~{b:6.2f} {x_}")
for a, key in voices:
    print(f"  목소리 {a:6.2f} {key} {V[key]:.2f}s")
