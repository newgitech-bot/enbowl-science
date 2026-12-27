"""'볼링 인커전' 릴스: timeline.json · content.json · audio.json.
핀 목소리는 꼬마 말투(babble.py B안), 앤볼 대사만 준서님 복제 목소리. 음악은 sfx/bgm 의 'epic'(합성)."""
import json
import sys
from pathlib import Path

P = Path(sys.argv[1] if len(sys.argv) > 1 else "posts/2026-12-28-SP01"); CPS = 13.0
HIT = 10.0                                                   # 카운트다운이 0 이 되는 순간(까만 화면)
S = {"fall": 0, "look": 2.0, "panic": 4.9, "gap": 8.3, "tap": 10.75, "third": 15.45, "summary": 18.25}
TOTAL = 20.25; names = list(S); ends = [S[n] for n in names[1:]] + [TOTAL]
MK = {"look2": 2.75, "there": 6.05, "old": 7.15, "hit_in_gap": HIT - S["gap"], "eyes": 11.50, "enbowl": 12.55, "lift": 13.35, "leave": 14.55, "mini": 16.75}
# (시작, 끝, 글, x, y, 꼬리, 누구, 음성 번호)
talk = [(2.95, 4.75, "저거... *볼링공* 아니야?!", 540, 1235, "left", "nerv", 2),
        (4.98, 6.00, "*도망쳐어어!!*", 540, 620, "left", "crowd", 3),
        (6.12, 7.12, "*쟤네도* 도망가는데?!", 540, 1330, "left", "nerv", 4),
        (7.22, 8.27, "아까도 *왔어*ㅎㅎ", 540, 600, "left", "grandpa", 5),
        (8.55, 9.90, "*으아아아아악!!*", 540, 1500, "left", "crowd", 6),
        (12.72, 14.25, "어, *내 공* 나왔다!", 470, 330, "left", "enbowl", None),
        (16.85, 18.05, "*또* 온다", 380, 620, "left", "grandpa", 7),
        (18.62, 20.10, "*또오오오?!*", 540, 620, "left", "crowd", 8)]


def clean(s):
    return s.replace("*", "")


ev = []; D = P.as_posix()
for a, b, tx, x, y, tl, who, n in talk:
    ev.append(["voice", round(a + .06, 3), f"{D}/babble/{n:02d}.wav" if n is not None else f"{D}/narration_clone/00_mine.wav"])
ev += [["boom", 0.0, 1.0], ["voice", 0.02, f"{D}/babble/06.wav"], ["whoosh", S["look"], .5], ["boom", MK["look2"], .8], ["whoosh", S["panic"], .6], ["pyong", 5.35, .7], ["pyong", 5.95, .7], ["whoosh", MK["there"], .5], ["boing", 6.3, .4], ["whoosh", MK["old"], .4],
       ["cricket", 7.25, .35], ["riser", S["gap"], 1.7, 1.0], ["heartbeat", 8.45, .8], ["heartbeat", 9.05, .9], ["heartbeat", 9.55, 1.0],
       ["clack2", S["tap"], 1.25], ["drip", 11.72, .8], ["pop", 11.95, .4], ["pop", 12.1, .4], ["alleyroom", S["tap"] + .25, S["summary"] - S["tap"] - .25, .8], ["whoosh", 12.5, .35], ["thud", 12.62, .3], ["thud", 12.92, .3], ["pop", 13.45, .5], ["thud", 14.7, .3], ["thud", 15.0, .3],
       ["roll", S["third"] + .05, 1.9, .55], ["drip", 16.55, .7], ["whoosh", S["summary"] - .02, .4], ["boom", 18.75, .9], ["riser", 18.8, 1.42, .8]]
for i in range(10):
    ev.append(["tickdown", float(i), .5 + .04 * i])


def dump(n, x):
    (P / n).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


dump("timeline.json", {"shots": [dict(name=n, start=S[n], end=e) for n, e in zip(names, ends)], "total": TOTAL, "marks": MK,
                       "talk": [dict(start=a, end=round(a + .08 + len(clean(tx)) / CPS, 3), who=w) for a, b, tx, x, y, tl, w, n in talk]})
dump("audio.json", {"duration": TOTAL, "bgm_style": "epic", "bgm_seed": 0, "bgm_db": -5, "gain_db": 3.0, "limit": .85, "bgm_cuts": [[HIT, S["summary"] + .45]], "mutes": [[HIT, S["tap"]]], "events": [[e[0], round(e[1], 3)] + e[2:] for e in ev]})
dump("content.json", {
    "format": "reel", "style": "block-character", "publish_date": "2026-12-28", "kind": "볼링 인커전", "thumb_offset_ms": 900,
    "overlay": {"frames": round(TOTAL * 24), "caption_style": "stroke", "subtitles": [], "cover_t": .9,
                "captions": [{"start": S["tap"] + .02, "end": 11.5, "text": "*딱.*", "size": 210}],
                "title": {"start": 0, "end": 2.75, "kicker": "어벤져스 인커전, 볼링공 버전", "title": "볼링 인커전", "sub": "BOWLING INCURSION"},
                "countdown": {"start": 0, "hit": HIT, "label": "충돌까지", "label_en": "IMPACT IN", "y0": 575, "y1": 240, "move": 2.55},
                "black": [[HIT, S["tap"]]], "flash": [[S["tap"], .18]],
                "thoughts": [dict(start=a, end=b, text=tx, x=x, y=y, kind="say", tail=tl, type=CPS, px=6 if len(clean(tx)) < 13 else 5) for a, b, tx, x, y, tl, w, n in talk]}})
print(TOTAL, S)
