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
# 2026-12-10 준서님: 장면이 볼러 시선으로 이어지게. 각 장면 앞에 'pre'(걸어가기·볼 집기) 구간을 두고,
# 앞 장면이 끝난 자리·시선에서 그대로 이어 간다. 장면 사이 '휙' 효과음 대신 발소리.
# 1 dryer
v0 = 0.8
ln = max(4.6, v0 + V["dryer"] + 1.4)
bub(t, v0, max(v0 + V["dryer"] + PAD, ln - 0.3), "바람이 왜 이렇게 *약해*...")
voice(t, v0, "dryer")
shots.append(("dryer", t, t + ln)); t += ln
# 2 deck: 볼 집고 출발 자리로(pre) → 데크 멈춤(핀 안 보임, 스위퍼만) → 리턴기로 돌아가 볼 내려놓는 순간 철컥 → 돌아봄
pre = 2.0
v1 = pre + 0.9
turn = max(pre + 2.4, v1 + V["deck"] + PAD + 0.2)
place = turn + 1.3
clunk = place + 0.1
ln = clunk + 2.9
bub(t, v1, turn + 0.1, "아 왜 안 내려와")
voice(t, v1, "deck")
bub(t, clunk + 1.0, ln - 0.1, "......")
marks["deck"] = {"pre": pre, "turn": round(turn, 3), "place": round(place, 3), "clunk": round(clunk, 3)}
shots.append(("deck", t, t + ln)); t += ln
# 3 court: 볼 집고 어프로치로(pre, 옆 사람도 동시에) → '먼저' 8번, 점점 빨라지고 표정이 굳음 → 정적 (목소리 없음)
pre = 1.7
COURT = [("me", "먼저 치세요", 1.0), ("nb", "아니에요 먼저 치세요", 1.15), ("me", "아 먼저 치세요", 0.9),
         ("nb", "아니 먼저...", 0.85), ("me", "먼저", 0.6), ("nb", "먼저", 0.55), ("me", "*먼저!*", 0.5), ("nb", "*먼저!*", 0.5)]
FACE_AT = [0, 0, 0, 1, 1, 2, 2, 2]   # 옆 사람 표정: 0 웃음, 1 당황, 2 짜증
NBX, NBY = 640, 520          # 옆 사람 머리 위 (제목·단계 표시 아래)
s_ = pre + 0.45
starts, ends = [], []
for j, (who, txt, d) in enumerate(COURT):
    starts.append(round(s_, 3)); ends.append(round(s_ + d, 3))
    s_ += d + (0.2 if j < 4 else 0.1)
standoff = round(ends[-1] + 0.35, 3)
ln = standoff + 1.3
mi = ni = 0
for j, (who, txt, d) in enumerate(COURT):
    end = (starts[j + 1] + 0.35) if j < len(COURT) - 1 else standoff
    if who == "me":
        bub(t, starts[j], end, txt, x=400, y=1180 - 30 * (mi % 2), kind="say", tail="left"); mi += 1
    else:
        bub(t, starts[j], end, txt, x=NBX - 30 * (ni % 2), y=NBY - 15 * (ni % 2), kind="say", tail="right"); ni += 1
bub(t, standoff + 0.05, ln - 0.1, "......", x=NBX + 60, y=NBY, kind="say", tail="right")
marks["court"] = {"pre": pre, "starts": starts, "ends": ends, "faces": FACE_AT, "standoff": standoff}
shots.append(("court", t, t + ln)); t += ln
# 4 strike: 대치 끝나자 내가 먼저 걸어 나가(pre, 어프로치) 투구 → 시선 그대로 핀으로 당겨 보기 → 뒷걸음으로 모니터
pre = 1.6
hit = pre + 2.5
v2 = pre + 0.75
close = hit + 1.2
mon = close + 1.3
sv = 0.75
ln = mon + max(2.2, 0.9 + sv + V["split"] + PAD + 0.3)
bub(t, v2, max(v2 + V["strike"] + PAD, hit + 0.2), "오 이거 *들어갔다*", y=1340)   # 볼 경로를 가리지 않게 아래로
voice(t, v2, "strike")
bub(t, mon + 0.9, ln - 0.1, "......하")
voice(t, mon + 0.9 + sv, "split")
marks["strike"] = {"pre": pre, "hit": round(hit - pre, 3), "close": round(close - pre, 3), "monitor": round(mon - pre, 3)}
shots.append(("strike", t, t + ln)); t += ln
# 5 ouch: 뒤돌아 리턴기 옆으로(pre, 내 볼이 돌아옴) → 닦는데 굴러온 볼에 '딱'
pre = 2.3
ohit = pre + 2.6
ln = ohit + max(2.0, V["ouch"] + 1.4)
bub(t, ohit + 0.05, max(ohit + 0.05 + V["ouch"] + PAD, ohit + 1.6), "*악!!*", x=540, y=1080, kind="say", tail="left")
voice(t, ohit + 0.05, "ouch")
marks["ouch"] = {"pre": pre, "hit": round(ohit - pre, 3)}
shots.append(("ouch", t, t + ln)); t += ln
# 6 spare: 손 털고 볼 집어 출발 자리로(pre) → 스페어 → 발목(클로즈업 그대로) → 넘어짐 → 가터 → 천장
pre = 1.8
v3 = pre + 0.3
go = max(pre + 2.0, v3 + V["spare"] + PAD + 0.1)
s_rel = go + 1.6
s_hit = s_rel + 0.9
s_fall = s_hit + 0.55
s_floor = s_fall + 0.9
ceil = s_floor + 1.7
qv = 0.8
ln = ceil + 0.35 + qv + V["quit"] + 1.6
bub(t, v3, go - 0.05, "그래 *스페어*라도 하자")
voice(t, v3, "spare")
bub(t, ceil + 0.35, ln, "......볼링 그만둘까", y=1120)
voice(t, ceil + 0.35 + qv, "quit")
marks["spare"] = {"pre": pre, "go": round(go - pre, 3), "ceil": round(ceil - pre, 3)}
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
    "thumb_offset_ms": int(round((SH["strike"][0] + marks["strike"]["pre"] + marks["strike"]["close"] + 0.6) * 1000)), "overlay": ov,
    "source": {"short": "자체 기획 (POV 절망편)", "citation": "자체 기획 (POV 절망편, 준서님 제공 상황)", "url": ""},
    "narration": {"voice": "clone", "dir": NDIR.name, "other": ODIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 ----------------
S = lambda n: SH[n][0]  # noqa: E731
ev = [["crowd", 0.0, TOTAL, 1.0]]
for a, b, *_ in bubbles:
    ev.append(["pop", round(a, 3), 0.45])


def steps(t0, n, gap=0.42, g=0.28):
    for j in range(n):
        ev.append(["thud", round(t0 + j * gap, 3), g])


ev.append(["dryer", 0.2, round(SH["dryer"][1] - SH["dryer"][0] - 0.1, 3), 1.0])
d0, M_ = S("deck"), marks["deck"]
ev += [["thud", round(d0 + 0.75, 3), 0.25]]                       # 볼 집기
steps(d0 + 1.0, 3)
steps(d0 + M_["turn"] + 0.1, 2)
ev += [["thud", round(d0 + M_["place"], 3), 0.45], ["clunk", round(d0 + M_["clunk"], 3), 1.0],
       ["thud", round(d0 + M_["clunk"] + 1.2, 3), 0.5], ["clunk", round(d0 + M_["clunk"] + 1.45, 3), 0.45]]
c0 = S("court")
ev += [["thud", round(c0 + 0.45, 3), 0.25]]
steps(c0 + 0.8, 2)
for j, a in enumerate(marks["court"]["starts"]):
    if j >= 4:
        ev.append(["tick", round(c0 + a, 3), 0.6])
ev.append(["heartbeat", round(c0 + marks["court"]["standoff"] + 0.2, 3), 0.7])
s0, M_ = S("strike"), marks["strike"]
steps(s0 + 0.15, 4, 0.36, 0.3)
ev += [["roll", round(s0 + M_["pre"], 3), M_["hit"], 0.9], ["pin_crash", round(s0 + M_["pre"] + M_["hit"], 3), 1.0],
       ["drip", round(s0 + M_["pre"] + M_["monitor"] + 0.9, 3), 0.9]]
steps(s0 + M_["pre"] + M_["monitor"] + 0.05, 3, 0.3, 0.2)
o0, M_ = S("ouch"), marks["ouch"]
steps(o0 + 0.5, 4)
ev += [["roll", round(o0 + 0.7, 3), 1.2, 0.5], ["thud", round(o0 + 1.9, 3), 0.35],
       ["slide", round(o0 + M_["pre"] + 0.2, 3), 1.2, 0.8], ["slide", round(o0 + M_["pre"] + 1.4, 3), 1.1, 0.6],
       ["roll", round(o0 + M_["pre"] + M_["hit"] - 1.25, 3), 1.25, 0.6], ["knock", round(o0 + M_["pre"] + M_["hit"], 3), 1.0],
       ["thud", round(o0 + M_["pre"] + M_["hit"] + 0.02, 3), 0.5]]
p0 = S("spare")
pp = marks["spare"]["pre"]
ev += [["thud", round(p0 + 0.75, 3), 0.25]]
steps(p0 + 1.0, 2)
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
