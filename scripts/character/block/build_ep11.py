"""EP.11 (엉덩관절 좌우 근력 차이와 다리 부상) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep11.py [NARRATION_DIR] [TIMING_DIR]
결과: posts/2026-12-04-EP11/timeline.json, content.json(overlay), audio.json
anim_ep11.py 의 컷 시점(샷 비율)·동작 주기와 효과음을 맞춘다.
"""
import json
import sys
from pathlib import Path

POST = Path("posts/2026-12-04-EP11")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
BASE = [("hook", 6.5), ("groups", 7), ("measure", 7), ("same", 6), ("hipext", 8), ("hiprot", 5.8), ("meaning", 7.5),
        ("summary", 8)]
LEAD, TAIL = 0.15, 0.3
TDIR = Path(sys.argv[2]) if len(sys.argv) > 2 else NDIR
nd = json.load(open(NDIR / "durations.json"))
dur = {d["scene"]: d["duration"] for d in json.load(open(TDIR / "durations.json"))}
files = {d["scene"]: d["file"] for d in nd}

shots, t = {}, 0.0
for name, base in BASE:
    ln = max(base, dur[name] + LEAD + (2.7 if name == "summary" else TAIL))
    shots[name] = (round(t, 3), round(t + ln, 3))
    t += ln
TOTAL = round(t, 2)


def at(name, x):
    a, b = shots[name]
    return round(a + x if x >= 0 else b + x, 3)


def frac(name, k):
    a, b = shots[name]
    return round(a + (b - a) * k, 3)


S = lambda n: shots[n][0]  # noqa: E731
E = lambda n: shots[n][1]  # noqa: E731

captions = [
    (S("hook"), E("hook"), "다리를 다친 선수,\n*좌우 차이*가 달랐어요"),
    (S("groups"), E("groups"), "국가대표 포함 선수\n*39명*을 세 집단으로"),
    (S("measure"), E("measure"), "관절마다\n*양쪽 힘*을 따로 측정"),
    (S("same"), E("same"), "힘의 크기는\n세 집단이 *비슷*"),
    (S("hipext"), E("hipext"), "다리를 *뒤로 미는* 힘\n좌우 차이"),
    (S("hiprot"), E("hiprot"), "다리를 바깥으로\n*돌리는 힘* 좌우 차이"),
    (S("meaning"), E("meaning"), "다친 뒤에 잰 결과라\n*순서*는 아직 몰라요"),
]
chips = [
    (at("hook", 2.8), E("hook"), "엉덩관절 좌우 근력 차이와 다리 부상", 1300),
    (at("groups", 1.2), E("groups"), "팔 부상 16명", 1160),
    (at("groups", 1.9), E("groups"), "다리 부상 8명", 1260),
    (at("groups", 2.6), E("groups"), "부상 없음 15명", 1360),
    (at("measure", 0.8), E("measure"), "부상 원인: 모두 무리한 훈련(과사용)", 1180),
    (at("measure", 3.6), E("measure"), "어깨·팔꿈치·손목·엉덩관절·무릎·발목", 1300),
    (at("same", 1.0), E("same"), "힘의 크기: 세 집단 비슷", 1200),
    (at("same", 3.0), E("same"), "팔의 좌우 차이: 세 집단 비슷", 1300),
    (at("meaning", 0.6), E("meaning"), "연구진: 좌우 균형과 다리 부상이 관련", 1180),
    (at("meaning", 3.4), E("meaning"), "다친 뒤에 측정, 원인인지는 몰라요", 1300),
]
RED, TEAL, CYAN = [255, 80, 70], [60, 190, 150], [0, 175, 200]
NOTE = "다리 부상과 부상 없음의 차이는 통계적으로 의미 있음"
gauges = [
    {"start": at("hipext", 1.0), "end": E("hipext"),
     "title": "다리를 뒤로 미는 힘의 좌우 차이",
     "rows": [
         {"label": "다리 부상", "from": 0, "to": 15.0 / 25, "tag": "15.0%", "color": RED},
         {"label": "팔 부상", "from": 0, "to": 11.2 / 25, "tag": "11.2%", "color": TEAL},
         {"label": "부상 없음", "from": 0, "to": 7.5 / 25, "tag": "7.5%", "color": CYAN},
     ], "note": NOTE},
    {"start": at("hiprot", 0.8), "end": E("hiprot"),
     "title": "다리를 바깥으로 돌리는 힘의 좌우 차이",
     "rows": [
         {"label": "다리 부상", "from": 0, "to": 19.1 / 25, "tag": "19.1%", "color": RED},
         {"label": "팔 부상", "from": 0, "to": 15.1 / 25, "tag": "15.1%", "color": TEAL},
         {"label": "부상 없음", "from": 0, "to": 6.0 / 25, "tag": "6.0%", "color": CYAN},
     ], "note": NOTE},
]
summary = {
    "start": S("summary"),
    "result": "다리를 다친 선수는\n엉덩관절 *좌우 힘 차이*가\n더 컸어요",
    "tips_label": "연구 시사점",
    "tips": ["다리 운동은 *한쪽씩 따로*", "양쪽 *횟수*가 같은지 확인", "약한 쪽부터 *채우기*"],
    "note": "국가대표 포함 볼링 선수 39명, 다친 뒤에 한 번 측정",
    "source": "변호진 (2018), 한국융합학회논문지 9(10)",
}
ov = {
    "frames": int(round(TOTAL * 24)),
    "captions": [{"start": a, "end": b, "text": x} for a, b, x in captions],
    "chips": [{"start": a, "end": b, "text": x, "y": y} for a, b, x, y in chips],
    "gauges": gauges, "summary": summary,
    "caption_style": "stroke",
}

c = json.load(open(POST / "content.json", encoding="utf-8")) if (POST / "content.json").exists() else {}
c.update({
    "format": "reel", "style": "block-character", "ep": 11, "publish_date": "2026-12-04", "kind": "논문 리뷰",
    "thumb_offset_ms": 1500, "overlay": ov,
    "source": {
        "short": "변호진 (2018)",
        "citation": "변호진 (2018). 볼링 선수 상해 경험과 유형에 따른 근력과 비대칭 비교 분석. 한국융합학회논문지, 9(10), 423-432.",
        "url": "https://doi.org/10.15207/JKCS.2018.9.10.423",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep11.py 컷 비율과 맞춤) ----------------
ev = []
for n, _ in BASE[1:]:
    ev.append(["whoosh", round(S(n) - 0.25, 3), 0.9])
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.8])
# hook: 긴장 심장 소리 → 2.6초 컷 → 기둥 두 개 솟음
ev += [["heartbeat", at("hook", 0.3), 0.6], ["heartbeat", at("hook", 1.3), 0.5], ["whoosh", at("hook", 2.5), 0.8],
       ["rise", at("hook", 2.7), 0.9], ["rise", at("hook", 3.0), 0.8]]
# groups: 컷(48%)
ev.append(["whoosh", round(frac("groups", 0.48) - 0.1, 3), 0.7])
# measure: 다리 밀기(주기 1.8초, 밀 때 정점 0.72초) 마다 thud + 화면 tick, 컷 2.2초·72%
md = E("measure") - S("measure")
k = 0
while 0.72 + 1.8 * k < md - 0.3:
    tt = at("measure", 0.72 + 1.8 * k)
    ev += [["thud", tt, 0.5], ["tick", round(tt + 0.05, 3), 0.9]]
    k += 1
ev += [["whoosh", at("measure", 2.1), 0.7], ["whoosh", round(frac("measure", 0.72) - 0.1, 3), 0.7]]
# same: 기둥 여섯 개 솟음 + 컷(55%)
for i in range(3):
    ev.append(["rise", at("same", 0.3 + 0.15 * i), 0.6])
ev.append(["whoosh", round(frac("same", 0.55) - 0.1, 3), 0.7])
# hipext: 기둥 상승 + 게이지 tick + 컷(42%)
ev += [["rise", at("hipext", 1.0), 0.9], ["rise", at("hipext", 1.3), 0.7], ["whoosh", round(frac("hipext", 0.42) - 0.1, 3), 0.7]]
for i in range(3):
    ev.append(["tick", round(at("hipext", 1.0 + 0.3 + i * 0.35 + 0.5), 3), 1.0])
# hiprot: 빛 호 + 기둥 + 게이지 tick + 컷(50%)
ev += [["rise", at("hiprot", 0.4), 0.8], ["rise", at("hiprot", 1.0), 0.9], ["whoosh", round(frac("hiprot", 0.5) - 0.1, 3), 0.7]]
for i in range(3):
    ev.append(["tick", round(at("hiprot", 0.8 + 0.3 + i * 0.35 + 0.5), 3), 1.0])
# meaning: 균형 판 흔들림 + 컷(50%)
ev += [["drip", at("meaning", 0.8), 0.5], ["whoosh", round(frac("meaning", 0.5) - 0.1, 3), 0.7]]
ev.append(["chime", S("summary"), 1.0])
for name, _ in BASE:
    ev.append(["voice", round(S(name) + LEAD, 3), str(NDIR / files[name])])
json.dump({"duration": TOTAL, "bgm_style": "bossa", "bgm_seed": 11, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n, _ in BASE], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n, _ in BASE:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s)")
