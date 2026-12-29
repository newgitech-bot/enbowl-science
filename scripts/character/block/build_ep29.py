"""EP.29 (오일패턴 공략 1편, 2026 KBA 40) 타임라인·오버레이·오디오를 나레이션 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep29.py [NARRATION_DIR]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ep29_beats import BEATS  # noqa: E402

POST = Path("posts/2027-01-01-EP29")
NDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else POST / "narration_clone"
BASE = [("hook", 4.0), ("info", 5.0), ("ratio", 6.0), ("fresh", 6.4), ("rule", 4.6), ("right", 7.4), ("left", 9.6), ("rev", 5.0),
        ("burn", 6.2), ("burnR", 4.6), ("burnL", 5.0), ("carry", 6.2), ("fix", 4.0), ("tell", 5.0), ("summary", 8.0)]
LEAD = 0.12
if (NDIR / "durations.json").exists():
    nd = json.load(open(NDIR / "durations.json"))
else:
    para, nd = -1, []
    for i, ln in enumerate(json.load(open(POST / "narration.json"))["lines"]):
        para += 1 if i == 0 or ln.get("break_before") else 0
        nd.append({"scene": ln["scene"], "file": f"{i:02d}_{ln['scene']}.wav", "duration": round(len(ln["text"]) / 9.1, 2), "para": para})
info = {d["scene"]: d for d in nd}
dur = {k: v["duration"] for k, v in info.items()}
para = {k: v.get("para", i) for i, (k, v) in enumerate(info.items())}
names = [n for n, _ in BASE]
shots, t = {}, 0.0
for i, (name, base) in enumerate(BASE):
    nxt = names[i + 1] if i + 1 < len(names) else None
    gap = 3.0 if name == "summary" else 0.18 if para[nxt] == para[name] else 0.5
    # 같은 문단이 이어지면 최소 길이보다 말이 이어지는 게 먼저다
    ln = dur[name] + LEAD + gap if nxt and para[nxt] == para[name] else max(base, dur[name] + LEAD + gap)
    shots[name] = (round(t, 3), round(t + ln, 3))
    t += ln
TOTAL = round(t, 2)
S = lambda n: shots[n][0]  # noqa: E731
E = lambda n: shots[n][1]  # noqa: E731
at = lambda n, x: round(S(n) + x, 3)  # noqa: E731
frac = lambda n, k: round(S(n) + (E(n) - S(n)) * k, 3)  # noqa: E731

captions = [
    (S("hook"), E("hook"), "*40피트* 오일패턴\n첫 볼은 어디로?"),
    (S("fresh"), E("fresh"), "정비표대로 쌓은\n*오일*"),
    (S("rule"), E("rule"), "40 - 31 =\n*9번 보드*"),
    (S("right"), E("right"), "오른손\n*20 → 10 → 9*"),
    (S("left"), frac("left", 0.4), "왼손 쪽 오일이\n*더 적어요*"),
    (frac("left", 0.4), E("left"), "왼손\n*21 → 11 → 10*"),
    (S("rev"), E("rev"), "회전이 많으면\n*1~2보드* 안쪽"),
    (S("burn"), E("burn"), "오일이 *마르면*\n일찍 꺾여요"),
    (S("burnR"), E("burnR"), "오른손은 *왼쪽*으로\n발 2 · 보는 곳 1"),
    (S("burnL"), E("burnL"), "왼손은 *오른쪽*으로\n발 1보드부터"),
    (S("carry"), E("carry"), "*캐리다운*이면\n늦게 꺾여요"),
    (S("fix"), E("fix"), "더 *거친 표면*\n속도는 조금 천천히"),
    (S("tell"), E("tell"), "볼이 *꺾이는 때*로\n구분해요"),
]
CY = 1150
chips = [
    (at("hook", 0.5), E("hook"), "오일패턴 공략 · 2026 KBA 40", CY),
    (S("info"), frac("info", 0.5), "대한볼링협회 공식경기 레인패턴", CY), (frac("info", 0.5), E("info"), "패턴 길이 40피트 (약 12m)", CY),
    (S("ratio"), frac("ratio", 0.42), "총 오일량 28.1mL", CY), (frac("ratio", 0.42), E("ratio"), "가운데 ÷ 바깥 3~7번 · 왼쪽 4.8 / 오른쪽 4.29", CY),
    (at("fresh", 0.4), E("fresh"), "오일 높이는 보기 쉽게 과장했어요", CY),
    (at("rule", 0.4), E("rule"), "어림 계산 · 속도, 회전, 레인마다 달라요", CY),
    (at("left", 0.5), frac("left", 0.4), "8 · 9번 보드 총량: 왼쪽 500 · 오른쪽 650µL", CY),
    (frac("burn", 0.05), frac("burn", 0.52), "레인 중간부터 패턴 끝 쪽이 많이 줄어요", CY),
    (frac("burn", 0.52), E("burn"), "흰 선 = 처음 라인 · 노랑 = 마른 레인", CY),
    (frac("burnR", 0.45), E("burnR"), "흰 선 = 처음 라인", CY), (frac("burnL", 0.45), E("burnL"), "흰 선 = 처음 라인", CY),
    (frac("carry", 0.5), E("carry"), "요즘 볼은 짧은 띠로 조금 묻는 정도예요", CY),
]
summary = {
    "start": S("summary"),
    "result": "2026 KBA 40\n이렇게 *시작*해 보세요",
    "result_label": "공략 한눈에",
    "tips_label": "숫자는 레인 보드 번호 (발 → 화살표 → 꺾이는 곳)",
    "table": {"head": ["", "오른손", "왼손"], "colors": [[255, 114, 0], [40, 120, 255]],
              "rows": [["처음", "20 → 10 → 9", "21 → 11 → 10"],
                       ["마르면", "왼쪽으로\n발 2 · 보는 곳 1", "오른쪽으로\n발 1부터 작게"],
                       ["캐리다운", "더 거친 표면의 볼 · 속도 조금 줄이기"]]},
    "tips": [],
    "note": "라인은 정비표 숫자로 풀어 본 출발점이에요",
    "source": "대한볼링협회 2026 KBA 40 (Kegel) · Kegel, T. Thompson",
}
ov = {"frames": int(round(TOTAL * 24)), "captions": [{"start": a, "end": b, "text": x} for a, b, x in captions],
      "chips": [{"start": a, "end": b, "text": x, "y": y} for a, b, x, y in chips],
      "summary": summary, "caption_style": "stroke", "subtitles": "auto"}
p = POST / "content.json"
c = json.load(open(p, encoding="utf-8")) if p.exists() else {}
c.update({"format": "reel", "style": "block-character", "ep": 29, "publish_date": "2027-01-01", "kind": "오일패턴 공략",
          "thumb_offset_ms": int(frac("rule", 0.7) * 1000), "overlay": ov,
          "source": {"short": "대한볼링협회 2026 KBA 40",
                     "citation": "대한볼링협회 공식경기 레인패턴 2026 KBA 40 (Kegel). / Thompson, T. Breakdown and Carrydown: Then and Now. Kegel.",
                     "url": "https://www.bowling.or.kr/page/43"},
          "narration": {"voice": "clone", "dir": NDIR.name}})

# ---------------- 효과음 (anim_ep29.py 컷 시점과 맞춤) ----------------
ev = []
for n in names[3:]:
    ev.append(["whoosh", round(S(n) - 0.2, 3), 0.8])
for a, *_ in captions + chips:
    ev.append(["pop", round(a + 0.05, 3), 0.7])
for n, k, key, _ in BEATS[1:]:
    ev += [["whoosh", frac(n, k), 0.45], ["pop", round(frac(n, k) + 0.5, 3), 0.7]]
for n, ks in {"fresh": (0.36, 0.7), "burn": (0.52,), "burnR": (0.45,), "burnL": (0.45,), "carry": (0.5,), "fix": (0.55,)}.items():
    for k in ks:
        ev.append(["whoosh", round(frac(n, k) - 0.08, 3), 0.6])


def line_ev(a, d):       # 발 자리 → 라인 → 핀
    b1, b2 = a + d * 0.34, a + d * 0.78
    return [["pop", a + 0.4, 0.7], ["whoosh", b1 - 0.08, 0.6], ["roll", b1, 0.7], ["whoosh", b2 - 0.08, 0.5], ["pin_crash", b2 + 0.15, 0.95]]


sub = line_ev(S("right"), E("right") - S("right"))
b0 = (E("left") - S("left")) * 0.4
sub += [["rise", at("left", 0.1), 0.6], ["tick", at("left", 0.9), 0.7], ["whoosh", S("left") + b0 - 0.08, 0.6]]
sub += line_ev(S("left") + b0, E("left") - S("left") - b0)
d_ = E("burn") - S("burn")
sub += [["rise", at("fresh", 0.1), 0.7], ["roll", frac("fresh", 0.36), 0.6], ["chime", at("rule", 1.2), 0.5], ["tick", at("rev", 0.6), 0.6],
        ["tick", frac("rev", 0.55), 0.6]]
sub += [["roll", at("burn", 0.62 * i), 0.4] for i in range(int(d_ * 0.52 / 0.62))]
sub += [["roll", frac("burn", 0.52), 0.6], ["pin_crash", min(frac("burn", 0.52) + 1.5, E("burn") - 0.3), 0.7],
        ["tick", at("burnR", 0.5), 0.7], ["tick", at("burnR", 1.3), 0.7], ["roll", frac("burnR", 0.45), 0.5],
        ["tick", at("burnL", 0.5), 0.7], ["roll", frac("burnL", 0.45), 0.5],
        ["roll", at("carry", 0.0), 0.6], ["pin_crash", at("carry", 1.7), 0.5], ["drip", frac("carry", 0.62), 0.7], ["drip", frac("carry", 0.78), 0.6],
        ["tick", at("fix", 0.7), 0.6], ["pop", at("tell", 0.8), 0.6], ["pop", frac("tell", 0.6), 0.6], ["chime", S("summary"), 1.0]]
ev += [[a, round(b, 3), v] for a, b, v in sub]
for n in names:
    ev.append(["voice", round(S(n) + LEAD, 3), str(NDIR / info[n]["file"])])
json.dump({"duration": TOTAL, "bgm_style": "lofi", "bgm_seed": 29, "events": ev}, open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": shots[n][0], "end": shots[n][1]} for n in names], "total": TOTAL}, open(POST / "timeline.json", "w"), indent=1)
sys.path.insert(0, "scripts/character")
import subtitles  # noqa: E402
json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
c["overlay"]["subtitles"] = subtitles.build(str(POST))
json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("총 길이", TOTAL)
for n in names:
    print(f"{n:8s} {S(n):6.2f}~{E(n):6.2f} ({E(n) - S(n):.2f}, 목소리 {dur[n]:.2f}, 문단 {para[n]})")
