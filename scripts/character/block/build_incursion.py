"""'볼링 인커전' 릴스: timeline.json · content.json · audio.json.
핀 목소리는 꼬마 말투(babble.py B안), 앤볼 대사만 준서님 복제 목소리. 음악은 sfx/bgm 의 'epic'(합성)."""
import json
import sys
from pathlib import Path

P = Path(sys.argv[1] if len(sys.argv) > 1 else "posts/2026-12-28-SP01"); CPS = 13.0
HIT, DARK = 10.0, 10.38                                      # 카운트다운 0 = 두 도시가 닿는 순간, 까만 화면 시작
S = {"fall": 0, "look": 2.0, "panic": 4.7, "gap": 8.1, "tap": 11.05, "third": 14.55, "summary": 16.45}
TOTAL = 18.375; names = list(S); ends = [S[n] for n in names[1:]] + [TOTAL]
FL = [0.30, 1.35, 2.15, 3.35, 4.30, 6.30, 7.55, 8.50, 9.30]                          # 번개 치는 시각
BO, BB = [9.05, 1.05, 0.40, 9.45, 3.30, 1.55, 4.0, 7.35], [8.75, 9.60, 6.35, 9.20, 9.9]   # 빌딩이 무너지기 시작하는 시각 (우리 행성 / 떨어지는 볼)
MK = {"look2": 2.65, "there": 5.95, "old": 6.95, "hit_in_gap": HIT - S["gap"], "eyes": 11.65, "enbowl": 12.30, "lift": 13.05, "grab": 13.62, "leave": 14.2, "mini": 15.35, "flash": FL + [-.95, -.35], "break_o": BO, "break_b": BB}
# (시작, 끝, 글, x, y, 꼬리, 누구, 음성 번호)
talk = [(2.85, 4.60, "저거... *볼링공* 아니야?!", 540, 1235, "left", "nerv", 2),
        (4.78, 5.88, "*도망쳐어어!!*", 540, 560, "left", "crowd", 3),
        (6.02, 6.92, "*쟤네도* 도망가는데?!", 540, 1330, "left", "nerv", 4),
        (7.05, 8.06, "아까도 *왔어*ㅎㅎ", 540, 560, "left", "grandpa", 5),
        (8.55, 9.95, "*으아아아아악!!*", 540, 1500, "left", "crowd", 6),
        (12.42, 13.58, "어, *내 공* 나왔다!", 470, 330, "left", "enbowl", None),
        (13.66, 14.52, "*어어어어?! 뭐야?!*", 540, 1120, "left", "nerv", 11),
        (15.42, 16.40, "*또* 온다", 380, 560, "left", "grandpa", 7),
        (16.80, 18.25, "*또오오오?!*", 540, 480, "left", "crowd", 8)]


def clean(s):
    return s.replace("*", "")


ev = []; D = P.as_posix()
for a, b, tx, x, y, tl, who, n in talk:
    ev.append(["voice", round(a + .06, 3), f"{D}/babble/{n:02d}.wav" if n is not None else f"{D}/narration_clone/00_mine.wav"])
ev += [["rumble", 0.0, HIT, 1.0], ["boom", 0.0, 1.0], ["voice", 0.02, f"{D}/babble/06.wav"], ["whoosh", S["look"], .5], ["boom", MK["look2"], .9], ["whoosh", S["panic"], .6]] + [["pyong", 4.95 + .17 * i, .35] for i in range(6)]
ev += [["whoosh", MK["there"], .5], ["boing", 6.2, .35], ["whoosh", MK["old"], .4], ["riser", S["gap"], HIT - S["gap"], 1.0], ["heartbeat", 8.25, .8], ["heartbeat", 8.95, .9], ["heartbeat", 9.5, 1.0], ["crash", HIT, 1.25],
       ["clack2", S["tap"], 1.4], ["drip", 11.85, .8], ["pop", 12.0, .4], ["pop", 12.12, .4], ["alleyroom", S["tap"] + .25, S["summary"] - S["tap"] - .25, .9], ["whoosh", 12.27, .35], ["thud", 12.40, .3], ["thud", 12.68, .3], ["pop", 13.15, .5], ["whoosh", MK["grab"], .5],
       ["roll", S["third"] + .02, 1.35, .7], ["drip", 15.35, .7], ["whoosh", S["summary"] - .02, .4], ["boom", 17.2, 1.0], ["riser", 17.0, 1.34, .8], ["rumble", 16.9, 1.47, .9]]
ev += [["thunder", a, .8 if i else .5, i] for i, a in enumerate(FL)] + [["thunder", TOTAL + a, .7, 20 + i] for i, a in enumerate((-.95, -.35))] + [["crumble", a + .05, .7, i] for i, a in enumerate(sorted(BO + BB)) if a < 9.8]
for i in range(10):
    ev.append(["tickdown", float(i), .5 + .04 * i])


def dump(n, x):
    (P / n).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


dump("timeline.json", {"shots": [dict(name=n, start=S[n], end=e) for n, e in zip(names, ends)], "total": TOTAL, "marks": MK,
                       "talk": [dict(start=a, end=round(a + .08 + len(clean(tx)) / CPS, 3), who=w) for a, b, tx, x, y, tl, w, n in talk]})
dump("audio.json", {"duration": TOTAL, "bgm_style": "epic", "bgm_seed": 0, "bgm_db": -5, "gain_db": 3.0, "limit": .85, "bgm_cuts": [[HIT, S["summary"] + .5]], "mutes": [[DARK, S["tap"]]], "events": [[e[0], round(e[1], 3)] + e[2:] for e in ev]})
dump("content.json", {
    "format": "reel", "style": "block-character", "publish_date": "2026-12-28", "kind": "볼링 인커전", "thumb_offset_ms": 900,
    "overlay": {"frames": round(TOTAL * 24), "caption_style": "stroke", "subtitles": [], "cover_t": .9,
                "captions": [{"start": S["tap"] + .02, "end": MK["eyes"], "text": "*딱.*", "size": 210}],
                "title": {"start": 0, "end": MK["look2"], "kicker": "어벤져스 인커전, 볼링공 버전", "title": "볼링 인커전", "sub": "BOWLING INCURSION"},
                "countdown": {"start": 0, "hit": HIT, "label": "충돌까지", "label_en": "IMPACT IN", "y0": 560, "y1": 190, "move": MK["look2"] - .15},
                "black": [[DARK, S["tap"]]], "flash": [[S["tap"], .18]], "flash_in": [[10.17, DARK]],
                "thoughts": [dict(start=a, end=b, text=tx, x=x, y=y, kind="say", tail=tl, type=CPS, px=6 if len(clean(tx)) < 13 else 5) for a, b, tx, x, y, tl, w, n in talk]}})
print(TOTAL, S)
