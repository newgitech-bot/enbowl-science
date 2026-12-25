"""EP.25 (스트라이크 핀 연쇄와 들어가는 각도) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep25.py [NARRATION_DIR]
결과: posts/2026-12-28-EP25/timeline.json, content.json(overlay), audio.json
같은 문단(durations.json 의 para) 안의 다음 줄은 0.3초 뒤에 이어지고, 문단 사이는 0.65초 쉰다.
durations.json 이 아직 없으면 글자 수로 어림한 길이로 만든다(저해상도 검수용).
"""
import json
import sys
from pathlib import Path

POST = Path("posts/2026-12-28-EP25")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
BASE = [("hook", 5.6), ("four", 3.6), ("path", 3.6), ("chain", 4.2), ("chain2", 4.2), ("spot", 4.4), ("wide", 4.4),
        ("narrow", 3.4), ("ten", 4.6), ("spin", 4.8), ("lefty", 3.8), ("tip", 5.4), ("limit", 4.0), ("summary", 5.6)]
LEAD = 0.12
if (NDIR / "durations.json").exists():
    nd = json.load(open(NDIR / "durations.json"))
else:
    nar = json.load(open(POST / "narration.json"))
    nd, para = [], -1
    for i, ln in enumerate(nar["lines"]):
        if i == 0 or ln.get("break_before") or ln["scene"] == "summary":
            para += 1
        nd.append({"scene": ln["scene"], "file": f"{i:02d}_{ln['scene']}.wav", "duration": round(len(ln["text"]) / 10.0, 2),
                   "para": para})
info = {d["scene"]: d for d in nd}
dur = {k: v["duration"] for k, v in info.items()}
para = {k: v.get("para", i) for i, (k, v) in enumerate(info.items())}
names = [n for n, _ in BASE]

import os
FIX = os.environ.get("FIX_TIMELINE") and (POST / "timeline.json").exists()   # 이미 렌더한 화면에 목소리만 다시 입힐 때
shots, t = {}, 0.0
if FIX:
    for sh in json.load(open(POST / "timeline.json"))["shots"]:
        shots[sh["name"]] = (sh["start"], sh["end"])
    t = max(b for _, b in shots.values())
for i, (name, base) in enumerate(BASE if not FIX else []):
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
    (S("hook"), E("hook"), "포켓인데\n*10번 핀*만 남는다면"),
    (S("four"), E("four"), "볼이 직접 맞히는 핀\n*4개*뿐"),
    (S("path"), E("path"), "*1 · 3 · 5 · 9*"),
    (S("chain"), E("chain"), "*1 → 2 → 4 → 7*"),
    (S("chain2"), E("chain2"), "*3 → 6 → 10*\n*5 → 8* · 볼 → *9*"),
    (S("spot"), E("spot"), "가운데에서 *6.5cm* 옆\n*4~6도*로"),
    (S("wide"), E("wide"), "*6도*: 95% 넘는 폭\n*2.6cm*"),
    (S("narrow"), E("narrow"), "*2도*: *1.3cm*\n절반"),
    (S("ten"), E("ten"), "*6번*이 *10번* 앞으로\n지나가요"),
    (S("spin"), E("spin"), "큰 각도는\n*회전*으로"),
    (S("lefty"), E("lefty"), "왼손은 거울처럼\n*1 · 2 · 5 · 8*"),
    (S("tip"), E("tip"), "*10번*이 자주 남으면\n*각도*부터"),
    (S("limit"), E("limit"), "새 실험이 아닌\n*해설*"),
]
chips = [
    (at("four", 0.5), E("four"), "Hooper (2025), Physics Today", 1150),
    (at("path", 0.4), E("path"), "오른손 볼러 기준", 1150),
    (at("spot", 1.0), E("spot"), "모형은 실제의 4배 크기", 1150),
    (at("wide", 0.8), E("wide"), "USBC (2018) · 1번 핀 가운데에서 5.0~7.6cm", 1150),
    (at("narrow", 0.6), E("narrow"), "2도: 1번 핀 가운데에서 5.7~7.0cm", 1150),
    (frac("spin", 0.2), E("spin"), "회색 = 회전 없이 곧게 · 주황 = 꺾여 들어감", 1150),
    (frac("limit", 0.1), frac("limit", 0.5), "핀세터가 세우는 자리도 조금씩 달라요", 1150),
]
summary = {
    "start": S("summary"),
    "result": "깔끔한 스트라이크는\n볼이 *4개*, 핀이 *6개*를 쓰러뜨려요",
    "tips_label": "10번 핀이 남으면",
    "tips": ["볼이 *충분히 꺾여* 들어가는지 보기", "*4~6도*로 들어가면 맞힐 폭이 넓어요", "왼손은 *1 · 2 · 5 · 8*"],
    "note": "물리학 잡지 해설 · 각도별 폭은 USBC 2018 자료",
    "source": "Hooper (2025), Physics Today 78(10), 54-55",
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
    "format": "reel", "style": "block-character", "ep": 25, "publish_date": "2026-12-28", "kind": "연구 리뷰",
    "thumb_offset_ms": 1500, "overlay": ov,
    "source": {
        "short": "Hooper (2025), Physics Today",
        "citation": "Hooper, C. (2025). The perfect strike in tenpin bowling. Physics Today, 78(10), 54-55.",
        "url": "https://doi.org/10.1063/pt.bvxu.amgq",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep25.py 컷 시점과 맞춤) ----------------
TA, REL, TRAVEL = 1.9, 0.86, 1.75
ev = []
for n in names[1:]:
    ev.append(["whoosh", round(S(n) - 0.25, 3), 0.9])
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.8])
# hook: 베테랑 투구 (t+0.2 으로 시작)
th0 = S("hook") - 0.2
ev += [["roll", round(th0 + TA * REL, 3), 0.7], ["pin_crash", round(th0 + TA * REL + TRAVEL, 3), 0.8],
       ["whoosh", round(frac("hook", 0.5) - 0.1, 3), 0.7], ["whoosh", round(frac("hook", 0.78) - 0.1, 3), 0.7],
       ["drip", frac("hook", 0.8), 0.7]]
for j in range(4):
    ev.append(["tick", round(S("four") + 0.3 + 0.35 * j, 3), 0.6])
ev += [["whoosh", round(frac("four", 0.55) - 0.1, 3), 0.6]]
# path: 슬로모션 접촉 (ts = -1 + t*0.55 → 접촉 t=1.82)
for th in (0.0, 0.08, 0.6, 0.88):
    ev.append(["tick", round(S("path") + (1.0 + th) / 0.55, 3), 0.7])
ev += [["whoosh", round(frac("path", 0.55) - 0.1, 3), 0.6], ["roll", S("path") + 0.1, 0.4]]
for th in (0.0, 0.38, 0.76, 1.14):
    ev.append(["tick", round(S("chain") + (0.4 + th) / 0.45, 3), 0.6])
ev += [["whoosh", round(frac("chain", 0.5) - 0.1, 3), 0.6]]
for th in (0.08, 0.46, 0.6, 0.84, 0.88, 0.98):
    ev.append(["tick", round(S("chain2") + (0.3 + th) / 0.42, 3), 0.5])
ev += [["whoosh", round(frac("chain2", 0.5) - 0.1, 3), 0.6]]
ev += [["roll", S("spot") + 0.1, 0.6], ["chime", frac("spot", 0.5), 0.5], ["whoosh", round(frac("spot", 0.45) - 0.1, 3), 0.6],
       ["rise", at("wide", 0.2), 0.6], ["whoosh", round(frac("wide", 0.55) - 0.1, 3), 0.6],
       ["heartbeat", at("narrow", 0.3), 0.6], ["drip", frac("narrow", 0.7), 0.5]]
ev += [["roll", S("ten") + 0.1, 0.4], ["pin_crash", round(S("ten") + 0.9 / 0.5, 3), 0.5],
       ["whoosh", round(frac("ten", 0.55) - 0.1, 3), 0.6], ["drip", round(S("ten") + 2.0 / 0.5 * 0.55 + 0.3, 3), 0.5]]
ev += [["rise", at("spin", 0.2), 0.6], ["whoosh", round(frac("spin", 0.55) - 0.1, 3), 0.6]]
ev += [["roll", S("lefty") + 0.1, 0.4], ["pin_crash", round(S("lefty") + 1.0 / 0.55, 3), 0.5], ["whoosh", round(frac("lefty", 0.5) - 0.1, 3), 0.6]]
tt0 = S("tip") - 0.4
ev += [["roll", round(tt0 + TA * REL, 3), 0.7], ["pin_crash", round(tt0 + TA * REL + TRAVEL, 3), 1.0],
       ["whoosh", round(frac("tip", 0.5) - 0.1, 3), 0.7], ["whoosh", round(frac("tip", 0.78) - 0.1, 3), 0.7], ["chime", frac("tip", 0.8), 0.6]]
ev += [["whoosh", round(frac("limit", 0.5) - 0.1, 3), 0.6]]
ev.append(["chime", S("summary"), 1.0])
prev_end, prev_para = -9.0, None
for name in names:
    st = S(name) + LEAD
    if FIX:   # 화면 길이는 그대로라서, 앞 줄이 넘치면 다음 줄을 조금 늦춘다
        st = max(st, prev_end + (0.25 if para[name] == prev_para else 0.5))
        if st + dur[name] > E(name) + 0.05 and name != names[-1]:
            print("경고: 다음 장면으로 넘침", name, round(st + dur[name] - E(name), 2))
    prev_end, prev_para = st + dur[name], para[name]
    ev.append(["voice", round(st, 3), str(NDIR / info[name]["file"])])
json.dump({"duration": TOTAL, "bgm_style": "funk", "bgm_seed": 25, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n in names:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s, 문단 {para[n]})")
