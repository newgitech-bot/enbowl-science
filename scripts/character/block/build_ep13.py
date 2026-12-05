"""EP.13 (원페어 레인커티시) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep13.py [NARRATION_DIR]
결과: posts/2026-12-08-EP13/timeline.json, content.json(overlay), audio.json
같은 문단(durations.json 의 para) 안의 다음 줄은 0.3초 뒤에 이어지고, 문단 사이는 0.65초 쉰다.
화면 때문에 길게 둘 장면(go, step)은 문단의 마지막 줄이라 그 뒤에 여유를 둔다.
"""
import json
import sys
from pathlib import Path

POST = Path("posts/2026-12-08-EP13")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
# 장면별 최소 길이(초). 문단 마지막 줄만 화면 때문에 늘어날 수 있다.
BASE = [("hook", 4.6), ("one", 6.0), ("two", 5.4), ("pair", 5.0), ("pair2", 6.5), ("consec", 5.6), ("card", 4.4),
        ("red", 3.2), ("go", 5.0), ("summary", 8)]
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
        ln = max(base, dur[name] + LEAD + 2.7)
    elif nxt and para[nxt] == para[name]:
        ln = dur[name] + LEAD + 0.18          # 같은 문단: 다음 줄이 0.3초 뒤에 시작
        if ln < base:
            ln = base
    else:
        ln = max(base, dur[name] + LEAD + 0.55)  # 문단 끝: 0.65초 쉼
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
    (S("hook"), E("hook"), "대회에선 왜\n*더 기다릴까요*?"),
    (S("one"), E("one"), "*1레인 커티시*\n일반적인 매너"),
    (S("two"), E("two"), "*2레인 커티시*\n경력 볼러 · 작은 대회"),
    (S("pair"), E("pair"), "*원페어 레인커티시*\n프로 · 협회 대회"),
    (S("pair2"), E("pair2"), "3번이면 *1·2·4·5·6번*이\n기다리고 7번은 같이"),
    (S("consec"), E("consec"), "같은 페어는\n*연달아 던지지 않기*"),
    (S("card"), E("card"), "어기면\n*지연투구*"),
    (S("red"), E("red"), "*레드카드*면\n그 프레임 0점"),
    (S("go"), E("go"), "양옆 페어가 비면\n*바로* 던지기"),
]
chips = [
    (at("pair", 0.5), E("pair"), "대한볼링협회 경기규정 제16조", 1150),
    (at("card", 0.6), E("card"), "화이트카드 · 옐로우카드는 벌칙 없음", 1150),
]
summary = {
    "start": S("summary"),
    "result": "대회에선 양옆 *페어*까지\n기다려요",
    "tips_label": "다음 대회에서",
    "tips": ["요강에서 *커티시 범위* 확인", "오르기 전 *양옆 페어* 보기", "양옆이 비었으면 *바로* 던지기"],
    "note": "원페어 레인커티시: 대한볼링협회 경기규정 제16조 · 월드볼링 규칙 4.23",
    "source": "대한볼링협회 경기규정 (2024), World Bowling Rules (2019)",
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
    "format": "reel", "style": "block-character", "ep": 13, "publish_date": "2026-12-08", "kind": "볼링 규정",
    "thumb_offset_ms": 1500, "overlay": ov,
    "source": {
        "short": "대한볼링협회 경기규정 제16조",
        "citation": "대한볼링협회 (2024). 경기규정 제16조 지연투구(원페어 레인커티시). / World Bowling (2019). Playing Rules 4.23 Slow bowling / Lane Courtesy.",
        "url": "https://bowling.or.kr/41",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep13.py 컷 시점과 맞춤) ----------------
TA, REL, TRAVEL = 1.9, 0.86, 1.7
ev = []
for n in names[1:]:
    ev.append(["whoosh", round(S(n) - 0.25, 3), 0.9])
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.8])


def tiles_tick(n, t0=0.0):
    for i in range(4):
        ev.append(["tick", at(n, t0 + 0.08 * i), 0.8])


def throw_sfx(n, t0, crash=True):
    ev.append(["roll", at(n, t0 + TA * REL), 0.5])
    if crash and S(n) + t0 + TA * REL + TRAVEL < E(n):
        ev.append(["pin_crash", at(n, t0 + TA * REL + TRAVEL), 0.5])


# hook: 눈치(heartbeat) → 2.7 부감, 번호 pop
ev += [["heartbeat", at("hook", 0.4), 0.6], ["heartbeat", at("hook", 1.4), 0.5], ["whoosh", at("hook", 2.6), 0.9]]
for i in range(7):
    ev.append(["tick", at("hook", 2.85 + 0.06 * i), 0.6])
tiles_tick("one"); throw_sfx("one", 0.5)
ev.append(["whoosh", round(frac("one", 0.55) - 0.1, 3), 0.7])
tiles_tick("two"); throw_sfx("two", 0.4)
ev.append(["whoosh", round(frac("two", 0.55) - 0.1, 3), 0.7])
for j in range(4):
    ev.append(["rise", at("pair", 0.3 + 0.35 * j), 0.6])
ev.append(["whoosh", round(frac("pair", 0.55) - 0.1, 3), 0.7])
tiles_tick("pair2"); throw_sfx("pair2", 0.3)
ev.append(["whoosh", round(frac("pair2", 0.5) - 0.1, 3), 0.7])
# consec: 아이 멈칫 → 2번·5번 투구 → 불 켜짐 chime 대신 tick → 아이 투구
ev += [["thud", at("consec", 0.3), 0.6], ["roll", at("consec", 0.7 + TA * REL), 0.5], ["tick", at("consec", 0.7 + TA * REL), 1.0],
       ["roll", at("consec", 1.5 + TA * REL), 0.5], ["tick", at("consec", 1.5 + TA * REL), 1.0],
       ["whoosh", round(frac("consec", 0.42) - 0.1, 3), 0.7]]
# card: 카드 들기 → 바꿈
ev += [["pop", at("card", 0.4), 0.9], ["whoosh", round(frac("card", 0.5) - 0.1, 3), 0.7], ["pop", round(frac("card", 0.5), 3), 0.9]]
# red: 레드카드 → 0
ev += [["heartbeat", at("red", 0.1), 0.7], ["whoosh", at("red", 1.4), 0.8], ["drip", at("red", 1.65), 0.8]]
# go: 양옆 초록 → 바로 투구 → 스트라이크
ev += [["rise", at("go", 0.1), 0.7], ["roll", at("go", 0.5 + TA * REL), 0.8],
       ["whoosh", round(frac("go", 0.62) - 0.1, 3), 0.7], ["pin_crash", at("go", 0.5 + TA * REL + TRAVEL), 1.0]]
ev.append(["chime", S("summary"), 1.0])
for name in names:   # 대본 줄 순서대로 (subtitles.py 가 이 순서로 맞춘다)
    ev.append(["voice", round(S(name) + LEAD, 3), str(NDIR / info[name]["file"])])
json.dump({"duration": TOTAL, "bgm_style": "chiptune", "bgm_seed": 13, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n in names:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s, 문단 {para[n]})")
