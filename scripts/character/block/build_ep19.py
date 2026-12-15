"""EP.19 'POV : 볼링 희망편' 타임라인·오버레이·오디오를 말풍선 목소리 길이에 맞춰 만든다.
사용법: python scripts/character/block/build_ep19.py
결과: posts/2026-12-18-EP19/timeline.json(shots + marks), content.json(overlay), audio.json
목소리: 주인공 줄은 narration_clone/, 지공사 줄(who=other)은 ffmpeg 로 음높이를 낮춘 voice_other/,
        여자 볼러 줄은 구글 여성 음성(Chirp3-HD-Callirrhoe)으로 만든 voice_f/00_girl.wav.
말풍선은 목소리 길이 + 0.6초 이상 띄운다. durations.json 이 없으면 어림 길이로 만든다(로컬 검수용).
"""
import json
import subprocess
from pathlib import Path

POST = Path("posts/2026-12-18-EP19")
NDIR = POST / "narration_clone"
ODIR = POST / "voice_other"
FDIR = POST / "voice_f"
nar = json.load(open(POST / "narration.json", encoding="utf-8"))
lines = nar["lines"]
GUESS = {"open": 1.1, "shop1": 1.2, "shop2": 1.9, "f8": 1.0, "f9": 1.0, "f10a": 1.5, "f10b": 1.1, "f10c": 1.0,
         "cap1": 1.0, "cap2": 1.9, "end": 1.1}
BUB = {x["scene"]: x["bubble"] for x in lines}
BUB["girl"] = "아까 퍼펙트... *멋있었어요*"


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout
    return float(out)


info = {}
if (NDIR / "durations.json").exists():
    for d in json.load(open(NDIR / "durations.json", encoding="utf-8")):
        info[d["scene"]] = {"file": str(NDIR / d["file"]), "dur": d["duration"]}
    ODIR.mkdir(exist_ok=True)
    for ln in lines:
        if ln["who"] == "other":
            src = Path(info[ln["scene"]]["file"])
            dst = ODIR / src.name
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-af",
                            "asetrate=24000*0.84,aresample=24000,atempo=1.19", str(dst)], check=True)
            info[ln["scene"]] = {"file": str(dst), "dur": probe(dst)}
else:
    print("durations.json 없음: 어림 길이로 만든다")
    for ln in lines:
        info[ln["scene"]] = {"file": None, "dur": GUESS[ln["scene"]]}
gf = FDIR / "00_girl.wav"
info["girl"] = {"file": str(gf) if gf.exists() else None, "dur": probe(gf) if gf.exists() else 1.8}
V = {k: v["dur"] for k, v in info.items()}
PAD = 0.6

marks, bubbles, voices, ev = {}, [], [], []
sparkles, hearts = [], []


def bub(t0, a, b, text, x=540, y=1150, kind="think", tail="left"):
    bubbles.append((round(t0 + a, 3), round(t0 + b, 3), text, x, y, kind, tail))


def voice(t0, a, key):
    voices.append((round(t0 + a, 3), key))


def E(kind, t, *rest):
    ev.append([kind, round(t, 3), *rest])


def steps(t0, n, gap=0.4, g=0.28):
    for j in range(n):
        E("thud", t0 + j * gap, g)


def inv_warp(m, slow):
    """동작 시간 → 실제 시간 (anim 의 warp 반대)"""
    if not slow:
        return m
    s0, dr, f = slow
    if m < s0:
        return m
    if m < s0 + dr * f:
        return s0 + (m - s0) / f
    return m + dr * (1 - f)


shots, t = [], 0.0
# 0 open: 점수 모니터 X 7개 → '오늘 폼미쳤다'
v0 = 0.45
ln = max(2.6, v0 + V["open"] + PAD + 0.3)
bub(t, v0, ln - 0.05, BUB["open"], y=1180)
voice(t, v0, "open")
E("chime", t + 0.15, 0.6)
shots.append(("open", t, t + ln)); t += ln
# 1 shop: 지공사가 새 볼을 내밂 '한번 넣어보세요' → 손가락 넣기 → '오 이번에 느낌 너무 좋은데요??'
s1 = 0.75
offer = 0.9
take = max(2.2, s1 + V["shop1"] + PAD)
insert = take + 0.9
s2 = insert + 0.15
ln = s2 + V["shop2"] + PAD + 0.45
bub(t, s1, take + 0.2, BUB["shop1"], x=430, y=640, kind="say", tail="right")
voice(t, s1, "shop1")
bub(t, s2, ln - 0.05, BUB["shop2"], x=540, y=1230, kind="say", tail="left")
voice(t, s2, "shop2")
marks["shop"] = {"offer": offer, "take": round(take, 3), "insert": round(insert, 3)}
E("whoosh", t - 0.05, 0.7); E("chime", t + 0.1, 0.35)
E("thud", t + take + 0.1, 0.35); E("slide", t + insert - 0.5, 0.5, 0.6); E("knock", t + insert - 0.02, 0.25)
shots.append(("shop", t, t + ln)); t += ln

# 2~6 투구
TRAVEL = {"f8": 2.0, "f9": 1.8, "f10a": 1.8, "f10b": 1.8, "f10c": 1.8}
MSG_HIT = 1.35


def throw(name, frm="mon", slow=None, think_after=0.35, extra_mon=0.0, voice_key=None, by=1150):
    global t
    D_, A_ = (0.4 if frm == "cut" else 0.45), 0.9
    rel = D_ + A_
    T = TRAVEL[name]
    hit = rel + T                                   # 동작 시간
    m = {"down": D_, "app": A_, "from": frm, "T": T}
    if slow == "release":                           # 슬로: 릴리스 앞뒤 (타이밍이 딱 맞는 느낌)
        sl = [round(rel - 0.45, 3), 1.5, 0.45]
    elif slow == "crash":                           # 슬로: 핀 맞기 직전부터
        sl = [round(hit - 0.45, 3), 2.2, 0.5]
    else:
        sl = None
    if sl:
        m["slow"] = sl
    key = voice_key or name
    th_m = hit + think_after
    th = inv_warp(th_m, sl)
    mon_m = max(hit + 0.9, th_m + 0.1) + extra_mon
    mon = inv_warp(mon_m, sl)
    pop = mon + 0.25
    m["mon_m"] = round(mon_m, 3)
    m["pop"] = round(pop, 3)
    if name == "f10c":
        arms = pop + 0.5
        turn = arms + max(1.5, V[key] + PAD + 0.2)
        m["arms_m"] = round(arms - sl[1] * (1 - sl[2]), 3)
        m["turn_m"] = round(turn - sl[1] * (1 - sl[2]), 3)
        ln = turn + 1.45
        bub(t, arms + 0.05, turn + 0.4, BUB[key], x=540, y=1380, kind="say", tail="left")
        voice(t, arms + 0.05, key)
    else:
        ln = max(pop + 0.6, th + V[key] + PAD + 0.1)
        bub(t, th, max(th + V[key] + PAD, pop - 0.1), BUB[key], y=by)
        voice(t, th, key)
    marks[name] = m
    # 효과음
    if frm == "cut":
        E("whoosh", t - 0.05, 0.8)
    steps(t + D_ + 0.05, 3, 0.33, 0.3)
    r0 = inv_warp(rel, sl)
    E("whoosh", t + r0 - 0.1, 0.35)
    E("roll", t + r0, inv_warp(hit, sl) - r0, 0.9)
    hr = inv_warp(hit, sl)
    E("pin_crash", t + hr, 1.0)
    if name == "f10b":
        E("clack", t + inv_warp(hit + MSG_HIT, sl), 1.0)
        E("pin_crash", t + inv_warp(hit + MSG_HIT + 0.02, sl), 0.35)
    if name == "f10a":
        for j, dl in enumerate((0.32, 0.5, 0.62, 0.78, 0.92, 1.12)):
            E("clack", t + hr + dl + 0.15, 0.35)
    E("whoosh", t + mon - 0.05, 0.45)
    E("chime", t + pop, 0.7)
    if name == "f10c":
        E("heartbeat", t + inv_warp(hit - 0.55, sl) - 0.3, 0.7)
        E("rise", t + hr - 0.8, 0.8)
        E("cheer", t + pop + 0.1, 3.5, 1.0)
        E("clap", t + arms + 0.4, ln - arms - 0.4, 1.0)
        E("sparkle", t + pop, 0.8)
    shots.append((name, t, t + ln)); t += ln


throw("f8", frm="cut", slow="release")
throw("f9")
throw("f10a", think_after=0.3, extra_mon=0.35, by=1180)
throw("f10b", think_after=MSG_HIT + 0.12)
throw("f10c", slow="crash")

# 7 capsule
s_say = 0.3
c0 = max(1.2, s_say + V["cap1"] + 0.25)
durs = [1.2, 1.2, 1.85]
caps = [round(c0, 3), round(c0 + durs[0], 3), round(c0 + durs[0] + durs[1], 3)]
fan = caps[2] + durs[2]
th = fan + 0.3
ln = th + V["cap2"] + PAD + 0.35
bub(t, s_say, c0 + 0.3, BUB["cap1"], x=540, y=1240, kind="say", tail="left")
voice(t, s_say, "cap1")
bub(t, th, ln - 0.05, BUB["cap2"], x=540, y=1430)
voice(t, th, "cap2")
marks["capsule"] = {"caps": caps, "cdur": durs, "fan": round(fan, 3)}
E("whoosh", t - 0.05, 0.6)
steps(t + 0.1, 3, 0.35, 0.25)
for i, (c, dd) in enumerate(zip(caps, durs)):
    E("rattle", t + c + dd * 0.12, 0.8)
    E("rattle", t + c + dd * 0.28, 0.5)
    E("capopen", t + c + dd * 0.6, 0.9)
    E("paper", t + c + dd * 0.7, 1.0)
    E("sparkle", t + c + dd * 0.8, 0.9)
    sparkles.append({"start": round(t + c + dd * 0.8, 3), "x": 540, "y": 1080})
E("sparkle", t + fan + 0.2, 0.7)
sparkles.append({"start": round(t + fan + 0.25, 3), "x": 540, "y": 1050})
shots.append(("capsule", t, t + ln)); t += ln

# 8 girl: 여자 볼러 '아까 퍼펙트... 멋있었어요' → '......!' → 나란히 투구 + 하트 → '볼링이 최고야ㅎㅎ'
g_say = 0.95
dots = g_say + V["girl"] + 0.35
final = dots + 1.15
heart = final + 1.3 + 0.95
th = heart + 0.3
ln = th + V["end"] + PAD + 0.9
bub(t, g_say, dots + 0.1, BUB["girl"], x=600, y=640, kind="say", tail="right")
voice(t, g_say, "girl")
bub(t, dots, final - 0.05, "......!", x=520, y=1250, kind="think", tail="left")
bub(t, th, ln, BUB["end"], x=470, y=1200, kind="think", tail="left")
voice(t, th, "end")
hearts.append({"start": round(t + heart, 3), "end": round(t + ln, 3), "x": 560, "y": 760, "px": 13})
marks["girl"] = {"say": round(g_say, 3), "dots": round(dots, 3), "final": round(final, 3)}
E("whoosh", t + 0.1, 0.5)
steps(t + 0.2, 3, 0.36, 0.2)
E("drip", t + dots + 0.05, 0.9)
E("whoosh", t + final - 0.05, 0.7)
steps(t + final + 0.1, 3, 0.36, 0.3)
E("roll", t + final + 1.35, 2.6, 0.7)
E("pin_crash", t + final + 1.35 + 2.65, 0.6)
E("pyong", t + heart, 1.0)
E("giggle", t + th + V["end"] + 0.05, 1.0)
shots.append(("girl", t, t + ln)); t += ln

TOTAL = round(t, 2)
SH = {n: (a, b) for n, a, b in shots}
STAGES = {"open": "7프레임까지 올 스트라이크", "shop": "잠깐 프로샵", "f8": "8프레임 · 라인 미스", "f9": "9프레임 · 브루클린",
          "f10a": "10프레임 · 1구", "f10b": "10프레임 · 2구", "f10c": "10프레임 · 마지막", "capsule": "카운터 · 캡슐 이벤트",
          "girl": "그리고..."}
ov = {
    "frames": int(round(TOTAL * 24)),
    "captions": [{"start": 0.0, "end": TOTAL + 1, "text": "POV : 볼링 *희망편*"}],
    "stage": [{"start": round(a + 0.12, 3), "end": round(b - 0.05, 3), "text": STAGES[n]} for n, a, b in shots],
    "thoughts": [{"start": a, "end": b, "text": x_, "x": x, "y": y, "kind": k, "tail": tl_}
                 for a, b, x_, x, y, k, tl_ in bubbles],
    "sparkles": sparkles,
    "hearts": hearts,
    "caption_style": "stroke",
    "subtitles": [],
}
c = json.load(open(POST / "content.json", encoding="utf-8")) if (POST / "content.json").exists() else {}
c.update({
    "format": "reel", "style": "block-character-pov", "ep": 19, "publish_date": "2026-12-18", "kind": "POV",
    "thumb_offset_ms": int(round((SH["f10c"][0] + marks["f10c"]["pop"] + 0.4) * 1000)), "overlay": ov,
    "source": {"short": "자체 기획 (POV 희망편)", "citation": "자체 기획 (POV 희망편, 준서님 제공 상황)", "url": ""},
    "narration": {"voice": "clone", "dir": NDIR.name, "other": ODIR.name, "female": FDIR.name},
})
json.dump(c, open(POST / "content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ev.insert(0, ["crowd", 0.0, TOTAL, 1.0])
for a, b, *_ in bubbles:
    E("pop", a, 0.45)
for a, key in voices:
    if info[key]["file"]:
        ev.append(["voice", a, info[key]["file"]])
json.dump({"duration": TOTAL, "bgm_style": "chiptune", "bgm_seed": 19, "bgm_db": -14, "events": ev},
          open(POST / "audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"shots": [{"name": n, "start": round(a, 3), "end": round(b, 3)} for n, a, b in shots]
           + [{"name": "summary", "start": TOTAL, "end": TOTAL}], "total": TOTAL, "marks": marks},
          open(POST / "timeline.json", "w"), indent=1)
print("총 길이", TOTAL, "초 /", ov["frames"], "프레임")
for n, a, b in shots:
    print(f"{n:8s} {a:6.2f} ~ {b:6.2f}  ({b - a:.2f}s)")
for a, b, x_, *_ in bubbles:
    print(f"  말풍선 {a:6.2f}~{b:6.2f} {x_}")
for a, key in voices:
    print(f"  목소리 {a:6.2f} {key} {V[key]:.2f}s")
