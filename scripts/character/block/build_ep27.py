"""EP.27 새해 인사 '핀들의 세배': timeline.json · content.json · audio.json.
목소리 없음. 말풍선은 한 글자씩 나오고(compose 의 type), 꼬마 말투 옹알이(babble.py)가 같이 난다."""
import json
import sys
from pathlib import Path

P = Path(sys.argv[1] if len(sys.argv) > 1 else "posts/2026-12-30-EP27")
CPS = 13.0
shots = [("vow", 5.7), ("omen", 5.8), ("throw", 4.6), ("alone", 2.8), ("bow", 6.0), ("summary", 6.6)]
t = 0; TL = []
for n, d in shots:
    TL.append(dict(name=n, start=round(t, 3), end=round(t + d, 3))); t += d
TOTAL = round(t, 3); S = {s["name"]: s["start"] for s in TL}

# (시작, 끝, 글, x, y, 꼬리, 목소리, kind)
V = S["vow"]; O = S["omen"]; H = S["throw"]; A = S["alone"]; B = S["bow"]; E = S["summary"]
talk = [
    (V + .55, V + 2.45, "올해 우리의 *목표*는!", 540, 500, "left", "leader", "say"),
    (V + 2.70, V + 4.15, "올해는 *절대*...", 540, 560, "left", "leader", "say"),
    (V + 4.35, V + 5.65, "안 *넘어진다!!*", 540, 480, "left", "crowd", "say"),
    (O + .30, O + 1.95, "새해 *첫 볼링*이다~!", 560, 430, "left", "enbowl", "say"),
    (O + 2.10, O + 3.90, "어... 저분 *오늘* 쳐요?", 540, 520, "left", "nerv", "say"),
    (O + 4.05, O + 5.78, "난 원래 *잘* 안 넘어짐ㅎㅎ", 540, 520, "right", "smug", "say"),
    (H + 1.75, H + 3.00, "*잠깐만요오오!!*", 540, 470, "left", "crowd", "say"),
    (A + .70, A + 2.75, "봤지? 난 *안 넘어*...", 540, 500, "right", "smug", "say"),
    (B + 1.15, B + 3.05, "*새해 복 많이 받으세요~!*", 540, 480, "left", "crowd", "say"),
    (B + 3.15, B + 4.00, "...아!", 700, 560, "left", "smug", "say"),
]


def clean(s):
    return s.replace("*", "")


ev = []
for i, (a, b, tx, x, y, tail, vo, kd) in enumerate(talk):      # B안 꼬마 말투 (scripts/character/babble.py 로 만든 소리, 2026-12-28 준서님 선택)
    ev.append(["voice", round(a + .08, 3), f"{P.as_posix()}/babble/{i:02d}.wav"])
ev += [["gong", V + .02, .8], ["whoosh", V + 2.55, .5], ["whoosh", V + 4.2, .6], ["thud", V + 4.82, .5], ["thud", V + 5.32, .5],
       ["whoosh", O, .5], ["sparkle", O + 1.5, .6], ["whoosh", O + 2.0, .4], ["drip", O + 2.15, .9], ["drip", O + 3.2, .7], ["whoosh", O + 3.95, .5], ["chime", O + 5.4, .35],
       ["thud", H + .15, .35], ["thud", H + .48, .35], ["thud", H + .80, .4], ["whoosh", H + 1.0, .5], ["roll", H + 1.35, 1.75, 1.0], ["heartbeat", H + 1.65, .7], ["heartbeat", H + 2.35, .8],
       ["strike9", H + 3.10, 1.1], ["boing", H + 3.75, .7], ["boing", H + 4.15, .5],
       ["cricket", A + .05, .8], ["boing", A + .35, .35],
       ["shuffle", B + .05, .9], ["thud", B + .98, .7], ["gong", B + 1.0, .9], ["drip", B + 2.3, .9], ["pyong", B + 3.2, .6], ["slide", B + 4.18, .25, .8], ["topple", B + 4.42, 1.1],
       ["pop", B + 4.70, .5], ["cheer", B + 4.72, 2.4, .9], ["sparkle", B + 4.8, .8], ["whoosh", E, .5], ["gong", E + .95, .8], ["dawn", E + 1.0, 3.2, 1.0], ["pop", E + 1.1, .4], ["chime", E + 1.95, .5], ["gong", E + 4.2, .9], ["sparkle", E + 4.25, .9], ["cheer", E + 4.35, 2.2, .8], ["clap", E + 4.5, 2.0, .55]]
ev = [[e[0], round(e[1], 3)] + e[2:] for e in ev]


def dump(name, x):
    (P / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


dump("timeline.json", {"set": "yard", "shots": TL, "total": TOTAL,
                       "talk": [dict(start=a, end=round(a + .08 + len(clean(tx)) / CPS, 3), who=vo) for a, b, tx, x, y, tl, vo, kd in talk]})
dump("audio.json", {"duration": TOTAL, "bgm_style": "gugak", "bgm_seed": 27, "bgm_db": -9, "gain_db": 4.5, "limit": 0.8,
                    "bgm_cuts": [[round(H + 1.35, 3), round(H + 3.05, 3)], [round(H + 3.2, 3), round(B + .95, 3)], [round(B + 2.95, 3), round(B + 4.70, 3)]], "events": ev})
dump("content.json", {
    "format": "reel", "style": "block-character", "ep": 27, "publish_date": "2026-12-30", "kind": "새해 인사", "thumb_offset_ms": int((B + 2.4) * 1000),
    "overlay": {"frames": round(TOTAL * 24), "caption_style": "stroke", "subtitles": [], "cover_t": B + 2.4,
                "captions": [{"start": V + .1, "end": V + 2.5, "text": "새해 첫날, *핀들의 다짐*"}, {"start": B + 4.72, "end": E, "text": "*스트라이크!*"}],
                "thoughts": [dict(start=round(a, 3), end=round(b, 3), text=tx, x=x, y=y, kind=kd, tail=tl, type=CPS, px=6 if len(clean(tx)) < 13 else 5)
                             for a, b, tx, x, y, tl, vo, kd in talk],
                "sparkles": [{"start": round(B + 4.8, 3), "x": 540, "y": 700}, {"start": round(E + 4.3, 3), "x": 540, "y": 640}],
                "greet": [{"start": round(E + 1.1, 3), "text": "2026년도 수고 많으셨어요", "size": 58, "y": 245},
                          {"start": round(E + 1.95, 3), "text": "*2027*년 새해 복 많이 받으세요", "size": 80, "y": 332}]}})
print(TOTAL, S)
