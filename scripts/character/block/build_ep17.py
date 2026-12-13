"""EP.17 (케겔 정비표 읽기, 2026 JINSEUNG A TYPE) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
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
BASE = [("hook", 4.0), ("distance", 3.0), ("dry", 3.5), ("machine", 5.0), ("volume", 4.5), ("board", 4.5), ("brush", 3.0),
        ("tables", 4.0), ("row1", 3.5), ("calc", 3.0), ("narrow", 5.5), ("reverse", 3.6), ("map", 5.0), ("ratio", 4.0),
        ("hard", 3.0), ("bars", 5.0), ("summary", 7.0)]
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

# 장면 제목: 정비표 맨 위 칸이 화면 위쪽에 오므로, 첫 장면 말고는 위 상자 대신
# 자막 바로 위(y 1150) 한 줄 칩으로 'Oil Pattern Distance = 오일 길이' 처럼 영어 칸 이름과 뜻을 붙인다.
captions = [
    (S("hook"), E("hook"), "앤볼과 같이\n*정비표* 분석하기"),
]
CY = 1150
chips = [
    (at("hook", 0.5), E("hook"), "2026 JINSEUNG A TYPE · 케겔 정비표", CY),
    (S("distance"), E("dry"), "① Oil Pattern Distance = 오일 길이", CY),
    (S("machine"), E("machine"), "정비기는 갈 때 한 번 · 올 때 한 번", CY),
    (S("volume"), E("volume"), "② Forward + Reverse = Volume(총량)", CY),
    (S("board"), E("board"), "③ Oil Per Board = 보드 하나에 50µL", CY),
    (S("brush"), E("brush"), "④ Reverse Brush Drop = 브러시 켜는 곳", CY),
    (S("tables"), E("tables"), "⑤ 순서표: 위는 갈 때 · 아래는 올 때", CY),
    (S("row1"), E("row1"), "START~STOP = 바르는 범위 · LOADS = 횟수", CY),
    (S("calc"), E("calc"), "CROSSED · T.OIL = 지나간 보드 · 오일량", CY),
    (S("narrow"), E("narrow"), "LOADS 0 = 오일 없이 지나가요", CY),
    (S("reverse"), E("reverse"), "올 때: 38 → 5피트", CY),
    (S("map"), E("map"), "⑥ 레인 그림: 세로 거리 · 가로 보드", CY),
    (S("ratio"), E("hard"), "⑦ Track Zone Ratio = 바깥과 가운데 비율", CY),
    (S("bars"), E("bars"), "⑧ 보드별 오일 총량 = 쓸어 모은 모양", CY),
]
summary = {
    "start": S("summary"),
    "result": "2026 JINSEUNG A TYPE\n케겔 정비표 한눈에",
    "tips_label": "정비표에서 먼저 볼 세 칸",
    "tips": ["*길이* 45피트 · 뒤 15피트는 마른 구간", "*총량* 29.5mL · 갈 때 19.05 + 올 때 10.45", "*바깥과 가운데 비율* 7.5 · 왼손 9"],
    "note": "비율: 가운데 18L~18R 대 바깥 3R~7R (왼손은 3L~7L)",
    "source": "2026 JINSEUNG A TYPE 정비표 (Kegel FLEX)",
}
ov = {
    "frames": int(round(TOTAL * 24)),
    "captions": [{"start": a, "end": b, "text": x} for a, b, x in captions],
    "chips": [{"start": a, "end": b, "text": x, "y": y} for a, b, x, y in chips],
    "summary": summary,
    "caption_style": "box",
    "subtitles": "auto",
}

c = json.load(open(POST / "content.json", encoding="utf-8")) if (POST / "content.json").exists() else {}
c.update({
    "format": "reel", "style": "block-character", "ep": 17, "publish_date": "2026-12-15", "kind": "볼·레인·장비",
    "thumb_offset_ms": 6000, "overlay": ov,
    "source": {
        "short": "2026 JINSEUNG A TYPE 정비표 (Kegel FLEX)",
        "citation": "2026 JINSEUNG A TYPE 오일 정비표 (Kegel FLEX). / Kegel. FLEX 17-5801 Operator's Manual.",
        "url": "https://www.kegel.net/articles/oil-pattern-kosi-graphs",
    },
    "narration": {"voice": "clone", "dir": NDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- 효과음 (anim_ep17.py 컷 시점과 맞춤) ----------------
TA, REL, TRAVEL = 1.9, 0.86, 2.2
ev = []
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.8])
# 앤볼이 날아갈 때 '슝'(whoosh), 도착해 짚을 때 '톡'(pop): anim_ep17.py 의 BEATS 와 같은 목록
BEATS = [("hook", 0.0), ("hook", 0.55), ("distance", 0.0), ("dry", 0.0), ("machine", 0.0), ("volume", 0.0), ("volume", 0.36),
         ("volume", 0.66), ("board", 0.0), ("board", 0.45), ("brush", 0.0), ("tables", 0.0), ("tables", 0.55), ("row1", 0.0),
         ("row1", 0.55), ("calc", 0.0), ("calc", 0.5), ("narrow", 0.0), ("narrow", 0.3), ("narrow", 0.55), ("reverse", 0.0),
         ("map", 0.0), ("map", 0.62), ("ratio", 0.0), ("ratio", 0.55), ("hard", 0.0), ("bars", 0.0), ("bars", 0.45),
         ("bars", 0.75), ("summary", 0.0)]
for n, k in BEATS[1:]:
    t0 = frac(n, k)
    ev.append(["whoosh", round(t0, 3), 0.45])
    if n not in ("summary", "machine", "reverse"):
        ev.append(["pop", round(t0 + 0.6, 3), 0.7])
# 정비기 오르내림
ev += [["roll", at("machine", 0.6), 0.45], ["rise", at("machine", 0.6), 0.4], ["thud", round(frac("machine", 0.5), 3), 0.5],
       ["roll", round(frac("machine", 0.55), 3), 0.45]]
ev += [["roll", round(frac("narrow", 0.6), 3), 0.45], ["tick", round(frac("narrow", 0.9), 3), 0.8]]
ev += [["roll", at("reverse", 0.2), 0.45]]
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

# 나레이션 자막을 content.json 에 미리 넣는다 (합성만 다시 하는 compose-block.yml 에는 자막 만들기 단계가 없어서)
sys.path.insert(0, "scripts/character")
import subtitles  # noqa: E402
c = json.load(open(POST / "content.json", encoding="utf-8"))
c["overlay"]["subtitles"] = subtitles.build(str(POST))
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("자막", len(c["overlay"]["subtitles"]), "개")
