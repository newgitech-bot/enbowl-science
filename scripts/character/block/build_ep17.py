"""EP.17 (오일 패턴표 읽는 법) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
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
BASE = [("hook", 3.6), ("sheet", 2.6), ("length", 3.6), ("dry", 4.4), ("volume", 3.2), ("graph", 3.8), ("ratio", 4.6),
        ("sport", 3.2), ("passes", 6.0), ("rule", 6.0), ("apply", 5.6), ("summary", 7.5)]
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
    (S("hook"), E("hook"), "오일 패턴표,\n*어디부터* 볼까요?"),
    (S("sheet"), E("sheet"), "예시: 케겔\n*이지 스트리트 V2*"),
    (S("length"), S("dry"), "① *패턴 길이*\n39피트"),          # dry 앞 컷은 '21 ft' 표지가 위쪽에 있어 제목을 비운다
    (S("volume"), E("volume"), "② *총 오일량*\n22.4mL"),
    (S("graph"), E("graph"), "③ *보드별 그래프*\n가운데 높고 바깥 낮게"),
    (frac("ratio", 0.6), at("sport", 0.9), "④ *비율*\n하우스 12:1 · 스포츠 최대 3:1"),   # '12배'·'3:1' 표지와 겹치지 않게
    (S("passes"), E("passes"), "⑤ *앞으로 · 돌아오며*\n바르는 구간"),
    (S("rule"), E("apply"), "실전: *31 법칙*\n길이 − 31 = 보드"),
]
chips = [
    (at("sheet", 0.4), E("sheet"), "Kegel Pattern Library", 1150),
    (at("graph", 1.2), E("graph"), "패턴 시트의 로드 표로 계산해 다시 그림", 1150),
    (at("sport", 0.9), E("sport"), "3:1 막대는 모양 예시", 1150),
    (at("rule", 0.6), E("rule"), "USBC 'Reading the Lane' 의 경험칙", 1150),
]
summary = {
    "start": S("summary"),
    "result": "패턴표는 *길이*와 *비율*부터\n읽어요",
    "tips_label": "다음 패턴표에서",
    "tips": ["*길이*: 오일이 끝나는 곳", "*비율*: 높을수록 쉬운 패턴", "*길이 − 31*: 첫 투구 보드"],
    "note": "예시 Easy Street V2: 39 ft · 22.4 mL · 12.00:1 · 앞 12.8 mL · 뒤 9.6 mL",
    "source": "Kegel Pattern Library · Kegel 'KOSI Composite Graphs' · USBC 'Reading the Lane'",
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
    "thumb_offset_ms": 2500, "overlay": ov,
    "source": {
        "short": "Kegel Easy Street V2 패턴 시트",
        "citation": "Kegel. Easy Street V2 oil pattern sheet (Kegel Pattern Library). / Kegel. Oil Pattern Graphs: KOSI Composite Graphs. / USBC. Reading the Lane (bowl.com).",
        "url": "https://www.kegel.net/articles/oil-pattern-kosi-graphs",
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
# hook: 고개 갸웃 → 패턴표 푸시인
ev += [["drip", at("hook", 0.7), 0.6], ["whoosh", round(frac("hook", 0.5) - 0.1, 3), 0.7]]
ev += [["pop", at("sheet", 0.3), 0.7], ["whoosh", round(frac("sheet", 0.5) - 0.1, 3), 0.6]]
# length: 오일 번짐 → 39 ft 표지
ev += [["rise", at("length", 0.3), 0.6], ["whoosh", round(frac("length", 0.5) - 0.1, 3), 0.7],
       ["pop", round(frac("length", 0.5) + 0.1, 3), 0.9]]
# dry: 볼 굴러감, 마른 구간에서 휨
ev += [["roll", at("dry", 0.9), 0.7], ["whoosh", round(frac("dry", 0.6) - 0.1, 3), 0.7]]
# volume: 차오름
ev += [["rise", at("volume", 0.2), 0.7]]
for i in range(6):
    ev.append(["tick", at("volume", 0.3 + 0.32 * i), 0.6])
ev.append(["whoosh", round(frac("volume", 0.55) - 0.1, 3), 0.7])
# graph: 막대 솟음
for i in range(8):
    ev.append(["tick", at("graph", 0.2 + 0.06 * i), 0.6])
ev.append(["whoosh", round(frac("graph", 0.55) - 0.1, 3), 0.7])
# ratio: 12배 → 루키 반응
ev += [["pop", at("ratio", 0.45), 1.0], ["whoosh", round(frac("ratio", 0.6) - 0.1, 3), 0.7]]
# sport: 막대가 낮아짐
ev += [["drip", at("sport", 0.3), 0.7], ["pop", at("sport", 1.0), 0.9]]
# passes: 정비기 왕복
ev += [["roll", at("passes", 0.3), 0.5], ["pop", round(frac("passes", 0.3), 3), 0.8], ["thud", round(frac("passes", 0.45), 3), 0.6],
       ["roll", round(frac("passes", 0.5), 3), 0.5], ["whoosh", round(frac("passes", 0.5) - 0.1, 3), 0.7]]
# rule: 손 들기 → 루키 → 화면 접사(답)
ev += [["pop", at("rule", 0.35), 0.8], ["whoosh", round(frac("rule", 0.38) - 0.1, 3), 0.6],
       ["whoosh", round(frac("rule", 0.55) - 0.1, 3), 0.7], ["chime", round(frac("rule", 0.55) + 0.1, 3), 0.8]]
# apply: 8번 표시 → 투구 → 스트라이크
ev += [["pop", at("apply", 0.25), 0.9], ["roll", at("apply", 0.4 + TA * REL), 0.8],
       ["whoosh", round(frac("apply", 0.68) - 0.1, 3), 0.7]]
if 0.4 + TA * REL + TRAVEL < E("apply") - S("apply"):
    ev.append(["pin_crash", at("apply", 0.4 + TA * REL + TRAVEL), 1.0])
ev.append(["chime", S("summary"), 1.0])
for name in names:   # 대본 줄 순서대로 (subtitles.py 가 이 순서로 맞춘다)
    ev.append(["voice", round(S(name) + LEAD, 3), str(NDIR / info[name]["file"])])
json.dump({"duration": TOTAL, "bgm_style": "pizzicato", "bgm_seed": 17, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n in names:
    a, b = shots[n]
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s, 나레이션 {dur[n]:.2f}s, 문단 {para[n]})")
