"""EP.13 (레인 커티시: 옆 레인과 투구 순서) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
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
BASE = [("hook", 4.2), ("first", 5.2), ("right", 3.0), ("wait", 4.6), ("go", 4.0), ("chat", 4.6), ("step", 5.6),
        ("cheer", 3.6), ("summary", 8)]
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
    (S("hook"), E("hook"), "옆 레인과 *동시에*\n올라섰다면?"),
    (S("first"), E("first"), "*먼저 올라선 사람*이\n먼저 던져요"),
    (S("right"), E("right"), "애매하면\n*오른쪽 레인*이 먼저"),
    (S("wait"), E("wait"), "옆 사람 투구가 끝날 때까지\n*기다렸다가*"),
    (S("go"), E("go"), "내가 준비를 마쳤다면\n*바로* 던지기"),
    (S("chat"), E("chat"), "이야기는\n*뒤쪽 자리*에서"),
    (S("step"), E("step"), "던진 뒤엔\n*어프로치에서 내려오기*"),
    (S("cheer"), E("cheer"), "세리머니도\n*내 레인 안에서*"),
]
chips = [
    (at("first", 0.4), E("first"), "미국볼링협회(USBC) 에티켓 안내", 1150),
    (at("step", 0.6), frac("step", 0.45), "스페어를 남겼다면", 1150),
]
summary = {
    "start": S("summary"),
    "result": "먼저 올라선 사람이 먼저,\n애매하면 *오른쪽 레인*이\n먼저 던져요",
    "tips_label": "다음 게임에서",
    "tips": ["자세 잡기 전 *양옆 보기*", "준비를 마쳤다면 *바로* 던지기", "던진 뒤 *어프로치에서 내려오기*"],
    "note": "미국볼링협회(USBC) 볼링 에티켓 안내 기준",
    "source": "USBC, Bowling Etiquette, bowl.com",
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
    "format": "reel", "style": "block-character", "ep": 13, "publish_date": "2026-12-08", "kind": "볼링 에티켓",
    "thumb_offset_ms": 1500, "overlay": ov,
    "source": {
        "short": "USBC, Bowling Etiquette",
        "citation": "United States Bowling Congress (USBC). Bowling Etiquette. bowl.com.",
        "url": "https://bowl.com/bowling-etiquette",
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
# hook: 둘이 걸어 들어옴(발소리 tick) → 서로 쳐다봄 → 컷 2.5
for i in range(5):
    ev.append(["tick", at("hook", 0.3 + i * 0.33), 0.5])
ev += [["pop", at("hook", 2.15), 0.9], ["whoosh", at("hook", 2.5), 0.8]]
# first: 발광판 켜짐 → 컷 42% → 베테랑 투구(0.15 시작)
fc = frac("first", 0.42)
ev += [["rise", at("first", 1.1), 0.9], ["whoosh", round(fc - 0.1, 3), 0.7]]
ev.append(["roll", round(fc + 0.15 + TA * REL, 3), 0.8])
if fc + 0.15 + TA * REL + TRAVEL < E("first"):
    ev.append(["pin_crash", round(fc + 0.15 + TA * REL + TRAVEL, 3), 0.8])
# right: 화살표 4개 → 컷 50%
for i in range(4):
    ev.append(["tick", at("right", 0.6 + 0.18 * i), 0.9])
ev.append(["whoosh", round(frac("right", 0.5) - 0.1, 3), 0.7])
# wait: 베테랑 볼(1초 앞에서 시작한 투구) → 핀 → 앤볼 투구(3.0 + 0.1)
ev += [["roll", at("wait", 0.0), 0.7], ["whoosh", at("wait", 1.45), 0.7],
       ["pin_crash", at("wait", TA * REL + TRAVEL - 1.0), 0.9], ["whoosh", at("wait", 2.95), 0.7],
       ["roll", at("wait", 3.1 + TA * REL), 0.7]]
# go: 접사 → 1.3 휙 → 72% 핀 데크
ev += [["heartbeat", at("go", 0.2), 0.5], ["whoosh", at("go", 1.2), 0.9], ["roll", at("go", 1.3 + TA * REL), 0.8],
       ["whoosh", round(frac("go", 0.72) - 0.1, 3), 0.7], ["pin_crash", at("go", 1.3 + TA * REL + TRAVEL), 1.0]]
# chat: 말풍선 pop → 컷 50%
for i in range(4):
    ev.append(["pop", at("chat", 0.3 + 0.5 * i), 0.6])
ev.append(["whoosh", round(frac("chat", 0.5) - 0.1, 3), 0.7])
# step: 핀(0.5초) → 7·10 남음(drip) → 컷 45%
ev += [["pin_crash", at("step", 0.5), 0.8], ["drip", at("step", 1.6), 0.6], ["whoosh", round(frac("step", 0.45) - 0.1, 3), 0.7]]
# cheer: 스트라이크 → 1.25 컷 → 경계선
ev += [["pin_crash", at("cheer", 0.05), 1.0], ["whoosh", at("cheer", 1.15), 0.8], ["rise", at("cheer", 1.3), 0.8]]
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
