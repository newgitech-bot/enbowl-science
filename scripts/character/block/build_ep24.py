"""EP.24 (스페어 직전 마지막 시선) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep24.py [NARRATION_DIR]
결과: posts/2026-12-25-EP24/timeline.json, content.json(overlay), audio.json
같은 문단(durations.json 의 para) 안의 다음 줄은 0.3초 뒤에 이어지고, 문단 사이는 0.65초 쉰다.
durations.json 이 아직 없으면 글자 수로 어림한 길이로 만든다(저해상도 검수용).
"""
import json
import sys
from pathlib import Path

POST = Path("posts/2026-12-25-EP24")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
BASE = [("hook", 5.0), ("study", 4.4), ("task", 4.6), ("define", 6.0), ("result", 3.6), ("none", 4.8), ("caveat", 3.6),
        ("indiv", 4.8), ("interp", 4.8), ("limit", 4.2), ("tip", 5.4), ("summary", 6.5)]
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
    (S("hook"), E("hook"), "스페어 직전\n*어디를* 볼까"),
    (S("study"), E("study"), "국가대표 *6명*\n초보 *6명*"),
    (S("task"), E("task"), "*1번 핀* · *10번 핀*\n10번씩"),
    (S("define"), E("define"), "한 곳에 *0.1초* 넘게\n눈을 고정한 시간"),
    (S("result"), E("result"), "국가대표는 한 곳을\n*약 0.2초*"),
    (S("none"), E("none"), "*120구* 중 *11구*는\n한 곳을 안 봤어요"),
    (S("caveat"), E("caveat"), "*11구*를 빼면\n차이가 *흐려져요*"),
    (S("indiv"), E("indiv"), "본 시간은 비슷한데\n*60%* vs *100%*"),
    (S("interp"), E("interp"), "사람마다\n*차이가 커요*"),
    (S("limit"), E("limit"), "그룹마다\n*6명*"),
    (S("tip"), E("tip"), "*스팟*을 정하고\n팔이 나갈 때까지"),
]
chips = [
    (at("study", 0.5), E("study"), "Chia et al. (2017), IJSEP", 1150),
    (frac("task", 0.45) + 0.1, E("task"), "핀 하나를 노리는 스페어 · 1인당 20구", 1150),
    (frac("define", 0.3), E("define"), "콰이어트 아이 = 팔이 나가기 전 한 곳을 본 시간", 1150),
    (at("result", 0.6), E("result"), "1번 핀: 국가대표 196 ms · 초보 165 ms", 1150),
    (frac("none", 0.45) + 0.1, E("none"), "빨강 = 한 곳을 0.1초도 안 보고 던진 공", 1150),
    (frac("caveat", 0.3), E("caveat"), "빼지 않으면 p = .047 · 빼면 p = .140", 1150),
    (frac("indiv", 0.45) + 0.1, E("indiv"), "국가대표 2명: 약 190 · 195 ms", 1150),
    (frac("limit", 0.5) + 0.1, E("limit"), "어디를 봤는지는 분석하지 않음", 1150),
]
summary = {
    "start": S("summary"),
    "result": "국가대표는 팔이 나갈 때까지\n*한 곳*을 조금 더 오래 봤어요",
    "tips_label": "다음 스페어에서",
    "tips": ["*스팟*을 한 군데 정하기", "*팔이 나갈 때까지* 눈 떼지 않기", "본 시간은 *사람마다 달라요*"],
    "note": "그룹마다 6명 · 시선이 없던 공을 빼면 차이는 의미 없음",
    "source": "Chia et al. (2017), Int J Sport Exerc Psychol 15(3), 221-235",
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
    "format": "reel", "style": "block-character", "ep": 24, "publish_date": "2026-12-25", "kind": "논문 리뷰",
    "thumb_offset_ms": 1500, "overlay": ov,
    "source": {
        "short": "Chia et al. (2017), Int J Sport Exerc Psychol",
        "citation": "Chia, S. J., Chow, J. Y., Kawabata, M., Dicks, M., & Lee, M. (2017). An exploratory analysis of variations in quiet eye duration within and between levels of expertise. International Journal of Sport and Exercise Psychology, 15(3), 221-235.",
        "url": "https://doi.org/10.1080/1612197X.2015.1114503",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep24.py 컷 시점과 맞춤) ----------------
TA, REL, TRAVEL = 1.9, 0.86, 1.7
ev = []
for n in names[1:]:
    ev.append(["whoosh", round(S(n) - 0.25, 3), 0.9])
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.8])
d = E("hook") - S("hook")
for k in range(int(d * 0.62 / 0.3)):                      # 흩어지는 시선: 짧은 tick
    ev.append(["tick", round(S("hook") + 0.3 * k, 3), 0.35])
ev += [["whoosh", round(frac("hook", 0.36) - 0.1, 3), 0.7], ["heartbeat", frac("hook", 0.4), 0.6],
       ["whoosh", round(frac("hook", 0.62) - 0.1, 3), 0.8], ["rise", frac("hook", 0.64), 0.7], ["chime", frac("hook", 0.92), 0.5]]
ev += [["whoosh", round(frac("study", 0.5) - 0.1, 3), 0.7], ["tick", frac("study", 0.55), 0.8]]
# task: 2번째 컷에서 10번 핀 투구 (컷 시작 = frac 0.45)
t0 = frac("task", 0.45)
ev += [["whoosh", round(t0 - 0.1, 3), 0.7], ["roll", round(t0 + TA * REL, 3), 0.7]]
if t0 + TA * REL + TRAVEL < E("task"):
    ev.append(["pin_crash", round(t0 + TA * REL + TRAVEL, 3), 0.6])
ev += [["rise", at("define", 0.4), 0.6], ["heartbeat", frac("define", 0.35), 0.6], ["whoosh", round(frac("define", 0.5) - 0.1, 3), 0.7],
       ["whoosh", frac("define", 0.68), 0.9]]
ev += [["rise", at("result", 0.3), 0.8], ["whoosh", round(frac("result", 0.55) - 0.1, 3), 0.7]]
for k in range(10):
    ev.append(["tick", round(S("none") + 0.22 * k, 3), 0.3])
ev += [["whoosh", round(frac("none", 0.45) - 0.1, 3), 0.7], ["drip", frac("none", 0.45) + 1.0, 0.7]]
ev += [["rise", frac("caveat", 0.28), 0.6], ["whoosh", round(frac("caveat", 0.5) - 0.1, 3), 0.8]]
for k in range(10):
    ev.append(["tick", round(S("indiv") + 0.4 + 0.12 * k, 3), 0.5])
ev += [["whoosh", round(frac("indiv", 0.45) - 0.1, 3), 0.7]]
ev += [["whoosh", round(frac("interp", 0.5) - 0.1, 3), 0.7]]
ev += [["whoosh", round(frac("limit", 0.5) - 0.1, 3), 0.7]]
tg = frac("tip", 0.42)
ev += [["heartbeat", at("tip", 0.3), 0.5], ["rise", at("tip", 0.4), 0.5], ["whoosh", round(frac("tip", 0.32) - 0.1, 3), 0.7],
       ["whoosh", round(frac("tip", 0.6) - 0.1, 3), 0.7], ["roll", round(tg + TA * REL, 3), 0.7]]
if tg + TA * REL + TRAVEL < E("tip"):
    ev.append(["pin_crash", round(tg + TA * REL + TRAVEL, 3), 0.8])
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
json.dump({"duration": TOTAL, "bgm_style": "synthwave", "bgm_seed": 24, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n in names:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s, 문단 {para[n]})")
