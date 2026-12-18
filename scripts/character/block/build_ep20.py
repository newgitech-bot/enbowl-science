"""EP.20 (브런스윅 정비표 읽기, 2026 PERFECT KOREA-2) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep20.py [NARRATION_DIR]
결과: posts/2026-12-21-EP20/timeline.json, content.json(overlay), audio.json
같은 문단(durations.json 의 para) 안의 다음 줄은 0.3초 뒤에 이어지고, 문단 사이는 0.65초 쉰다.
"""
import json
import sys
from pathlib import Path

POST = Path("posts/2026-12-21-EP20")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
# 장면별 최소 길이(초)
BASE = [("hook", 4.0), ("info", 4.2), ("volume", 2.6), ("zones", 5.0), ("length", 4.6), ("rule31", 4.2), ("table", 4.2),
        ("units", 3.8), ("stack", 3.4), ("ratio", 4.2), ("calc", 4.6), ("lr", 5.0), ("zvol", 5.2), ("summary", 7.5)]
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
        ln = max(base, dur[name] + LEAD + 1.95)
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

captions = [(S("hook"), E("hook"), "브런스윅 *정비표*\n읽는 순서 5단계")]
stage = [
    (S("info"), E("volume"), "1단계 · 패턴 정보"),
    (S("zones"), E("rule31"), "2단계 · 길이"),
    (S("table"), E("stack"), "3단계 · 보드별 표"),
    (S("ratio"), E("lr"), "4단계 · 비율"),
    (S("zvol"), E("zvol"), "5단계 · 구역별 오일량"),
]
CY = 1150
chips = [
    (at("hook", 0.6), E("hook"), "2026 PERFECT KOREA-2 · Brunswick", CY),
    (S("info"), E("info"), "Pattern Type · Difficulty · Volume", CY),
    (S("volume"), E("volume"), "Pattern Volume 24.17 mL", CY),
    (S("zones"), E("zones"), "Zone End Distance = 구역 끝 거리(피트)", CY),
    (S("length"), E("length"), "헤드핀 60피트 · 오일 43피트 · 마른 구간 17피트", CY),
    (S("rule31"), E("rule31"), "어림 계산 · 오른손은 오른쪽 끝부터 셈", CY),
    (S("table"), E("table"), "줄 = Zone · 칸 = 보드 39개", CY),
    (S("units"), E("units"), "Units of Oil 0~100", CY),
    (S("stack"), E("stack"), "Zone 1 → Zone 7 쌓은 그래프", CY),
    (S("ratio"), E("ratio"), "가운데 18L~18R ÷ 바깥 3~7번", CY),
    (S("calc"), E("calc"), "Zone Ratio · 1구역", CY),
    (S("lr"), E("lr"), "L · R 따로 적는 비율", CY),
    (S("zvol"), E("zvol"), "Zone Volume (mL) · 합계 24.17", CY),
]
summary = {
    "start": S("summary"),
    "result": "브런스윅 정비표 보는 순서",
    "tips_label": "정비표를 받으면 이 순서로",
    "tips": ["*종류·오일량* SPORT · 24.17mL", "*길이* 43피트 · 어림 12번 보드", "*보드별 분포* 가운데 100 · 바깥 15",
             "*비율* 1구역 L 5.2 · R 4.0"],
    "note": "비율 = 가운데(18L~18R) 평균 ÷ 바깥 3~7번 보드 평균 (USBC)",
    "source": "Brunswick 패턴표 2026 PERFECT KOREA-2 (퍼펙트코리아 투어)",
}
ov = {
    "frames": int(round(TOTAL * 24)),
    "captions": [{"start": a, "end": b, "text": x} for a, b, x in captions],
    "stage": [{"start": a, "end": b, "text": x, "size": 50} for a, b, x in stage],
    "stage_y": 250,
    "chips": [{"start": a, "end": b, "text": x, "y": y} for a, b, x, y in chips],
    "summary": summary,
    "caption_style": "stroke",
    "subtitles": "auto",
}

c = json.load(open(POST / "content.json", encoding="utf-8")) if (POST / "content.json").exists() else {}
c.update({
    "format": "reel", "style": "block-character", "ep": 20, "publish_date": "2026-12-21", "kind": "볼·레인·장비",
    "thumb_offset_ms": int(frac("zones", 0.9) * 1000), "overlay": ov,
    "source": {
        "short": "Brunswick 패턴표 2026 PERFECT KOREA-2",
        "citation": "Brunswick 패턴표 2026 PERFECT KOREA-2 (퍼펙트코리아 투어). / Brunswick MAX Lane Machine Operation & Service Manual "
                    "(14-900107-000, 2022). / USBC Sport Bowling Technical Manual.",
        "url": "https://brunswickbowling.com/uploads/document-library/Service-Manuals/Lane-Machines/MAX/14-900107-000-MAX-V7-7-28-22.pdf",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep20.py 컷 시점과 맞춤) ----------------
ev = []
for a, *_ in captions + stage + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.7])
CUTS = {"hook": [0.5], "info": [0.38], "table": [0.42], "length": [0.5], "lr": [0.35], "zvol": [0.6]}
for n in names[1:]:
    ev.append(["whoosh", S(n), 0.5])
for n, ks in CUTS.items():
    for k in ks:
        ev.append(["whoosh", frac(n, k), 0.45])
# 구역 띠가 하나씩 깔림
for i in range(7):
    ev.append(["tick", frac("zones", 0.06 + i * 0.105 + 0.09), 0.7])
ev.append(["rise", frac("zones", 0.05), 0.35])
# 볼 굴러감
a, b = shots["length"]
ev.append(["roll", at("length", 0.3), round((b - a) * 0.9, 2), 0.5])
a, b = shots["rule31"]
ev.append(["roll", at("rule31", 0.2), round((b - a) * 0.85, 2), 0.5])
ev.append(["sparkle", frac("rule31", 0.55), 0.5])
# 그래프가 쌓임
for k in range(7):
    ev.append(["tick", frac("stack", 0.05 + k * 0.62 / 7), 0.6])
ev += [["rise", at("ratio", 0.1), 0.4], ["pop", at("calc", 0.3), 0.8], ["pop", frac("calc", 0.45), 0.8]]
for i in range(7):
    ev.append(["thud", round(at("zvol", 0.1 + i * 0.18) + 0.3, 3), 0.35])
ev.append(["chime", S("summary"), 1.0])
for name in names:   # 대본 줄 순서대로 (subtitles.py 가 이 순서로 맞춘다)
    ev.append(["voice", round(S(name) + LEAD, 3), str(NDIR / info[name]["file"])])
json.dump({"duration": TOTAL, "bgm_style": "pizzicato", "bgm_seed": 20, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n in names:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s, 문단 {para[n]})")

sys.path.insert(0, "scripts/character")
import subtitles  # noqa: E402
c = json.load(open(POST / "content.json", encoding="utf-8"))
c["overlay"]["subtitles"] = subtitles.build(str(POST))
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("자막", len(c["overlay"]["subtitles"]), "개")
