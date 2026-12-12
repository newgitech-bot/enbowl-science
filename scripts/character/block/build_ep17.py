"""EP.17 (케겔 정비표 읽기, 대한볼링협회 2026 KBA 40) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep17.py [NARRATION_DIR]
결과: posts/2026-12-15-EP17/timeline.json, content.json(overlay), audio.json
같은 문단(durations.json 의 para) 안의 다음 줄은 0.3초 뒤에 이어지고, 문단 사이는 0.65초 쉰다.
"""
import json
import sys
from pathlib import Path

POST = Path("posts/2026-12-15-EP17")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
# 장면별 최소 길이(초)
BASE = [("hook", 4.0), ("distance", 3.0), ("dry", 4.0), ("volume", 5.0), ("brush", 5.0), ("row1", 6.0), ("stop", 5.6),
        ("reverse", 4.6), ("map", 5.0), ("ratio", 5.6), ("bars", 5.0), ("summary", 7.0)]
LEAD = 0.12
nd = json.load(open(NDIR / "durations.json"))
info = {d["scene"]: d for d in nd}
dur = {k: v["duration"] for k, v in info.items()}
para = {k: v.get("para", i) for i, (k, v) in enumerate(info.items())}
names = [n for n, _ in BASE]

shots, t = {}, 0.0
for i, (name, base) in enumerate(BASE):
    nxt = names[i + 1] if i + 1 < len(names) else None
    if name == "summary":
        ln = max(base, dur[name] + LEAD + 2.3)
    elif nxt and para[nxt] == para[name]:
        ln = max(base, dur[name] + LEAD + 0.18)
    else:
        ln = max(base, dur[name] + LEAD + 0.55)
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
    (S("hook"), E("hook"), "앤볼과 같이\n*정비표* 분석하기"),
    (S("distance"), E("dry"), "Oil Pattern Distance\n*40피트*까지 오일"),
    (S("volume"), E("volume"), "앞 *18.3* + 뒤 *9.8*\n= 총량 *28.1mL*"),
    (S("brush"), E("brush"), "보드당 *50µL*\n브러시는 *36피트*부터"),
    (S("row1"), E("row1"), "*2L → 2R* 두 번\n74보드 × 50 = *3,700µL*"),
    (S("stop"), E("stop"), "앞으로: *33.5피트*에서\n오일 멈춤"),
    (S("reverse"), E("reverse"), "돌아오며:\n*28 → 3.3피트*"),
    (S("map"), E("map"), "레인을 위에서 본 그림\n*남색* = 앞뒤 모두"),
    (S("ratio"), E("ratio"), "바깥과 가운데 비율\n오른쪽 *4.29* · 왼쪽 *4.8*"),
    (S("bars"), E("bars"), "보드별 오일 총량\n가운데 *1,200* · 바깥 *100*"),
]
chips = [
    (at("hook", 0.5), E("hook"), "대한볼링협회 2026 KBA 40 · 케겔 정비표", 1150),
    (at("brush", 0.4), E("brush"), "Reverse Brush Drop: 돌아올 때 브러시가 켜지는 거리", 1150),
    (at("ratio", 0.4), E("ratio"), "오른쪽: 가운데 18L~18R 대 바깥 3R~7R", 1150),
]
summary = {
    "start": S("summary"),
    "result": "2026 KBA 40\n케겔 정비표 한눈에",
    "tips_label": "정비표에서 먼저 볼 세 칸",
    "tips": ["*길이* 40피트 · 뒤 20피트는 마른 구간", "*총량* 28.1mL · 앞 18.3 + 뒤 9.8", "*바깥과 가운데 비율* 4.29:1 · 왼손 4.8:1"],
    "note": "비율은 오른손 기준 오른쪽(18L~18R : 3R~7R), 왼손은 왼쪽 숫자",
    "source": "대한볼링협회 2026 KBA 40 정비표 (Kegel FLEX) · Kegel FLEX 매뉴얼",
}
ov = {
    "frames": int(round(TOTAL * 24)),
    "captions": [{"start": a, "end": b, "text": x} for a, b, x in captions],
    "chips": [{"start": a, "end": b, "text": x, "y": y} for a, b, x, y in chips],
    "summary": summary,
    "caption_style": "stroke",
    "subtitles": "auto",
}

c = json.load(open(POST / "content.json", encoding="utf-8")) if (POST / "content.json").exists() else {}
c.update({
    "format": "reel", "style": "block-character", "ep": 17, "publish_date": "2026-12-15", "kind": "볼·레인·장비",
    "thumb_offset_ms": 3000, "overlay": ov,
    "source": {
        "short": "대한볼링협회 2026 KBA 40 정비표 (Kegel FLEX)",
        "citation": "대한볼링협회. 2026 KBA 40 오일 정비표 (Kegel FLEX). / Kegel. FLEX 17-5801 Operator's Manual.",
        "url": "https://bowling.or.kr",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep17.py 컷 시점과 맞춤) ----------------
TA, REL, TRAVEL = 1.9, 0.86, 2.2
ev = []
for n in names[1:]:
    ev.append(["whoosh", round(S(n) - 0.25, 3), 0.9])
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.8])
# hook: 앤볼 착지
ev += [["whoosh", at("hook", 1.1), 0.8], ["thud", at("hook", 1.3), 0.7], ["pop", at("hook", 1.5), 0.6]]
# 지시봉으로 짚을 때마다 톡(pop) + 걸음 tick
taps = {"distance": [0.7], "volume": [0.4, 0.33, 0.62], "brush": [0.4, 0.45], "row1": [0.3, 0.6],
        "ratio": [0.55, 0.55], "bars": [0.45, 0.7]}
for n, ts in taps.items():
    a0, b0 = shots[n]
    d0 = b0 - a0
    for i, x in enumerate(ts):
        tt = x if i == 0 else d0 * x + (0.55 if n in ("volume", "brush", "ratio") else 0)
        ev.append(["pop", round(a0 + tt, 3), 0.9])
for n in ("distance", "volume", "brush", "row1", "map", "ratio", "bars"):
    for i in range(4):
        ev.append(["tick", at(n, 0.05 + 0.12 * i), 0.35])
# dry: 볼 굴러감 → 핀
ev += [["roll", at("dry", 0.4), 0.7], ["whoosh", round(frac("dry", 0.5) - 0.1, 3), 0.7]]
dd = E("dry") - S("dry")
ev.append(["pin_crash", round(S("dry") + 0.4 + max(1.0, dd - 1.0), 3), 0.8])
# stop: 표 → 레인 정비기
ev += [["pop", at("stop", 0.6), 0.9], ["whoosh", round(frac("stop", 0.5) - 0.1, 3), 0.8], ["roll", round(frac("stop", 0.5), 3), 0.5]]
# reverse: 정비기 돌아옴 → 표
ev += [["roll", at("reverse", 0.1), 0.5], ["rise", round(frac("reverse", 0.25), 3), 0.5],
       ["whoosh", round(frac("reverse", 0.55) - 0.1, 3), 0.8], ["pop", round(frac("reverse", 0.55) + 0.5, 3), 0.9]]
ev += [["pop", round(frac("map", 0.5), 3), 0.8], ["whoosh", at("map", 0.0), 0.5]]
ev.append(["chime", S("summary"), 1.0])
for name in names:   # 대본 줄 순서대로 (subtitles.py 가 이 순서로 맞춘다)
    ev.append(["voice", round(S(name) + LEAD, 3), str(NDIR / info[name]["file"])])
json.dump({"duration": TOTAL, "bgm_style": "lofi", "bgm_seed": 17, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n in names:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s, 문단 {para[n]})")
