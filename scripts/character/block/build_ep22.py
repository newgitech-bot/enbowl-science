"""EP.22 (손가락이 공에서 안 빠질 때) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep22.py [NARRATION_DIR]
결과: posts/2026-12-23-EP22/timeline.json, content.json(overlay), audio.json
같은 문단(durations.json 의 para) 안의 다음 줄은 0.3초 뒤에 이어지고, 문단 사이는 0.65초 쉰다.
durations.json 이 아직 없으면 글자 수로 어림한 길이로 만든다(저해상도 검수용).
"""
import json
import sys
from pathlib import Path

POST = Path("posts/2026-12-23-EP22")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
BASE = [("hook", 4.6), ("case", 6.4), ("xray", 0), ("mech", 7.0), ("treat", 6.6), ("cause", 0), ("grip", 6.4),
        ("limit", 3.6), ("tip", 0), ("warn", 4.2), ("summary", 6.5)]
LEAD = 0.12
if (NDIR / "durations.json").exists():
    nd = json.load(open(NDIR / "durations.json"))
else:
    nar = json.load(open(POST / "narration.json"))
    nd, para = [], -1
    for i, ln in enumerate(nar["lines"]):
        if i == 0 or ln.get("break_before") or ln["scene"] == "summary":
            para += 1
        nd.append({"scene": ln["scene"], "file": f"{i:02d}_{ln['scene']}.wav", "duration": round(len(ln["text"]) / 9.6, 2),
                   "para": para})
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
    (S("hook"), E("hook"), "손가락이 공에서\n*안 빠질 때*"),
    (S("case"), E("case"), "*20살* 남성의\n사례 보고"),
    (S("xray"), E("xray"), "가운데 마디\n*골절 탈구*"),
    (S("mech"), E("mech"), "*구멍 가장자리*가\n마디를 쳤어요"),
    (S("treat"), frac("treat", 0.52), "나사 고정\n부목 *2주*"),
    (frac("treat", 0.52), E("treat"), "*1년 뒤*\n끝까지 움직여요"),
    (S("cause"), E("cause"), "주원인은\n*구멍과 손가락*"),
    (S("grip"), E("grip"), "*컨벤셔널 그립*은\n가운데 마디까지"),
    (S("limit"), E("limit"), "*1명*의\n사례 보고"),
    (S("tip"), E("tip"), "넣었다 빼 보고\n*쏙 빠지는 공*"),
    (S("warn"), E("warn"), "붓고 안 펴지면\n*병원*"),
]
chips = [
    (at("case", 0.5), E("case"), "Fukui et al. (2009), J Sports Sci Med", 1150),
    (at("xray", 0.6), frac("xray", 0.45), "PIP 관절 약 100도 굽은 채 굳음", 1150),
    (frac("xray", 0.45) + 0.1, E("xray"), "위: 정상 · 아래: 다친 손가락", 1150),
    (frac("mech", 0.42), E("mech"), "연구진의 해석", 1150),
    (at("treat", 0.5), frac("treat", 0.52), "1.5mm 나사 1개 · 부목 2주", 1150),
    (frac("grip", 0.5) + 0.3, E("grip"), "왼쪽: 컨벤셔널 · 오른쪽: 핑거팁(끝마디까지)", 1150),
]
summary = {
    "start": S("summary"),
    "result": "손가락이 안 빠지면\n*가운데 마디*를 다칠 수 있어요",
    "tips_label": "다음 게임에서",
    "tips": ["하우스볼은 *넣었다 빼 보기*", "*쏙 빠지는 공* 고르기", "붓고 안 펴지면 *병원*"],
    "note": "한 사람의 사례 보고 · 구멍 크기는 재지 않음",
    "source": "Fukui et al. (2009), J Sports Sci Med 8, 144-147",
}
ov = {
    "frames": int(round(TOTAL * 24)),
    "captions": [{"start": a, "end": b, "text": x} for a, b, x in captions],
    "chips": [{"start": round(a, 3), "end": b, "text": x, "y": y} for a, b, x, y in chips],
    "summary": summary,
    "caption_style": "stroke",
    "subtitles": "auto",
}

c = json.load(open(POST / "content.json", encoding="utf-8")) if (POST / "content.json").exists() else {}
c.update({
    "format": "reel", "style": "block-character", "ep": 22, "publish_date": "2026-12-23", "kind": "논문 리뷰(사례 보고)",
    "thumb_offset_ms": 1500, "overlay": ov,
    "source": {
        "short": "Fukui et al. (2009), J Sports Sci Med",
        "citation": "Fukui, T., Ishida, K., Shoji, T., Ito, K., Matsushima, S., Kuroda, R., Fujioka, H., Kurosaka, M., & Yoshida, K. (2009). A palmar fracture-dislocation of the proximal interphalangeal joint of the middle finger caused by bowling: a case report. Journal of Sports Science and Medicine, 8(1), 144-147.",
        "url": "https://www.jssm.org/jssm-08-144.xml-Fulltext",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep22.py 컷 시점과 맞춤) ----------------
TA, REL, TRAVEL = 1.9, 0.86, 1.7
ev = []
for n in names[1:]:
    ev.append(["whoosh", round(S(n) - 0.25, 3), 0.9])
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.8])
# hook: 투구(0.15 시작) → 볼이 손에 걸림(0.15+1.9) → 0.35초 뒤 떨어짐
ev += [["roll", at("hook", 0.6), 0.3], ["whoosh", at("hook", 1.85), 0.9], ["heartbeat", at("hook", 2.2), 0.8],
       ["thud", at("hook", 2.6), 1.0], ["whoosh", at("hook", 3.05), 0.9], ["thud", at("hook", 3.25), 0.6], ["heartbeat", at("hook", 3.5), 0.6]]
# case: 웃음 장면 → 슬로모션
cs = frac("case", 0.42)
sd = E("case") - cs
ev += [["whoosh", round(cs - 0.1, 3), 0.7], ["heartbeat", round(cs + 0.3, 3), 0.7], ["heartbeat", round(cs + 1.2, 3), 0.7],
       ["thud", round(cs + 0.55 * sd, 3), 1.0], ["drip", round(cs + 0.75 * sd, 3), 0.6]]
ev += [["whoosh", round(frac("xray", 0.45) - 0.1, 3), 0.7], ["tick", at("xray", 0.4), 0.8], ["tick", at("xray", 0.5), 0.8]]
# mech: 0.48 충돌, 0.6 빠짐
ev += [["whoosh", round(frac("mech", 0.42) - 0.1, 3), 0.7], ["thud", frac("mech", 0.48), 1.0], ["pin_crash", frac("mech", 0.48), 0.25],
       ["drip", frac("mech", 0.62), 0.8]]
ev += [["tick", at("treat", 0.5), 0.8], ["whoosh", round(frac("treat", 0.52) - 0.1, 3), 0.8], ["rise", frac("treat", 0.52), 0.6]]
t0 = frac("treat", 0.52) + 0.05
ev += [["roll", round(t0 + TA * REL, 3), 0.7]]
if t0 + TA * REL + TRAVEL < E("treat"):
    ev.append(["pin_crash", round(t0 + TA * REL + TRAVEL, 3), 1.0])
ev += [["whoosh", round(frac("cause", 0.5) - 0.1, 3), 0.7]]
ev += [["whoosh", round(frac("grip", 0.5) - 0.1, 3), 0.7], ["rise", at("grip", 0.3), 0.5]]
ev += [["whoosh", round(frac("limit", 0.5) - 0.1, 3), 0.7]]
ev += [["thud", at("tip", 0.7), 0.5], ["whoosh", round(frac("tip", 0.3) - 0.1, 3), 0.7], ["pop", frac("tip", 0.3) + 0.1, 0.9],
       ["whoosh", round(frac("tip", 0.55) - 0.1, 3), 0.7], ["rise", frac("tip", 0.55) + 0.2, 0.6]]
ev += [["heartbeat", at("warn", 0.3), 0.6], ["whoosh", round(frac("warn", 0.5) - 0.1, 3), 0.7]]
ev.append(["chime", S("summary"), 1.0])
for name in names:
    ev.append(["voice", round(S(name) + LEAD, 3), str(NDIR / info[name]["file"])])
json.dump({"duration": TOTAL, "bgm_style": "bossa", "bgm_seed": 22, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n in names:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s, 문단 {para[n]})")
