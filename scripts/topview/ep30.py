"""EP.30 오일 길이에서 왜 31을 뺄까 (2D 도면).
python scripts/topview/ep30.py sheet out.jpg 열수 t1 t2 ...   |   python scripts/topview/ep30.py render out.mp4
장면 시각은 posts/<폴더>/timeline.json(목소리 길이), 낱말 시각은 narration.json 글자 위치로 잡는다."""
import json, os, subprocess, sys
from pathlib import Path
ARG = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *  # noqa: F401,F403,E402
POST = Path(__file__).resolve().parents[2] / "posts/2027-01-04-EP30"
TL = json.load(open(POST / "timeline.json")); DUR = TL["total"]; A_ = {s["name"]: s for s in TL["shots"]}; SUBS = TL["subtitles"]
TXT = {x["scene"]: x["text"] for x in json.load(open(POST / "narration.json"))["lines"]}
S0 = {k: v["start"] for k, v in A_.items()}; E0 = {k: v["end"] for k, v in A_.items()}
PATH = {k: np.array(v) for k, v in json.load(open(Path(__file__).resolve().parent / "ep30_paths.json")).items()}
LEN = (35, 38, 42, 45)
# USBC 연구 표 (Stremmel, Entry Angle Part 3, 5도 · 18mph · 350rpm): 볼이 오일에서 빠져나와야 하는 보드
USBC = {35: 3.9, 36: 5.0, 37: 6.0, 38: 7.1, 39: 8.1, 40: 9.2, 41: 10.2, 42: 11.3, 43: 12.3, 44: 13.4, 45: 14.4}


def tw(n, word, end=False):
    """그 낱말을 말하기 시작하는(끝나는) 시각"""
    s = TXT[n]; i = s.index(word) + (len(word) if end else 0); v = A_[n]; m = np.array(v["map"]); return v["voice"] + float(np.interp(i, m[:, 0], m[:, 1]))


A0 = PATH["300"]; SL = (A0[-1, 1] - A0[-12, 1]) / (A0[-1, 0] - A0[-12, 0])
def b38(f): return float(np.interp(f, A0[:, 0], A0[:, 1])) if f <= 60 else float(A0[-1, 1] + SL * (f - 60))
def cb(L, E, f): return E + (b38(f * 38 / L) if f < L else b38(38 + f - L)) - 7      # 오일 L 피트, E 번 보드로 빠져나가는 같은 볼
def pts(v, i, L, E, f1, f0=0.0): return [(v.X(i, cb(L, E, f)), v.Y(f)) for f in [q for q in np.arange(f0, f1, .5)] + [f1]]


ONE = (P + 5.2, 30, 13.4, 15.6, 915); FOUR = (1.5 * P, 30, 4.0, 11.6, 762); RES = (1.5 * P, 30, 4.0, 10.9, 732)
M1, M2 = (P + 9.0, 38.6, 34.0, 118.0, 1010), (P + 7.0, 45.6, 34.0, 118.0, 1010)
TRI = (P + 19.5 - 14.6, 58.1, 46.2, 520.0, 1030); MID = (P + 3.0, 47, 24.0, 35.5, 985)
h2 = tw("hook", "사십오"); r1 = tw("room", "오일이 삼십오"); an1 = tw("angle", "포켓에"); tb = S0["usbc"]; sm = S0["summary"]
KK = [(0, M1), (h2 - .15, M1), (h2 + 1.1, M2), (E0["hook"] - .55, M2), (S0["skid"] + .55, ONE), (r1 - .5, ONE), (r1 + .6, FOUR), (S0["test"] - .1, FOUR), (S0["test"] + .6, RES), (S0["angle"] + .1, RES), (S0["angle"] + 1.35, TRI),
      (E0["angle"] - .25, TRI), (S0["shift"] + .85, MID), (S0["rev"] - .6, MID), (S0["rev"] - .59, ONE), (sm - .35, ONE), (sm + .6, FOUR), (999, FOUR)]


def cam(t):
    for (a, A), (b, B) in zip(KK, KK[1:]):
        if t <= b: k = io(sg(t, a, b)) if A is not B else 0; return Cam(mix(A[0], B[0], k), mix(A[1], B[1], k), lmix(A[2], B[2], k), lmix(A[3], B[3], k), mix(A[4], B[4], k))


O_, N_, M_, B_, G_, R_ = (lambda s: (s, ORG)), (lambda s: (s, INK)), (lambda s: (s, MAG)), (lambda s: (s, BLUE)), (lambda s: (s, GRN)), (lambda s: (s, RED))
IX = {0: 0, 1: 1, 2: 2, 3: 3}


def frame(t, sub=True):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); SH.clear(); v = cam(t)
    tab = on(t, tb - .25, S0["rev"] - .6, .5); g1 = on(t, r1 - .1, S0["angle"] + .35, .7); g2 = io(sg(t, sm - .2, sm + .5)); four = min(1, g1 + g2)
    a38 = tw("shift", "일 피트"); hh = E0["hook"] - .55
    o1 = mix(38, 45, io(sg(t, h2 - .05, h2 + 1.05))) if t < hh else mix(45, 38, io(sg(t, hh, S0["skid"] + .5))) if t < S0["room"] else mix(38, 39, io(sg(t, a38, a38 + .9))) if t < S0["usbc"] + 1 else 38
    for i, L in enumerate(LEN):
        a = (1.0 if i == 1 else four) * (1 - tab); gr = r1 + .15 + .16 * i; o = o1 if i == 1 else L * (io(sg(t, gr, gr + .9)) if t < S0["angle"] else 1)
        sh = sg(t, .4, 2.0) if i == 1 and t < hh else sg(t, S0["skid"], S0["skid"] + 1.8) if i == 1 and t < S0["room"] else sg(t, gr + .3, gr + 2.2) if t < S0["angle"] else sg(t, sm + .4 + .2 * i, sm + 2.4 + .2 * i) if t > sm else 0
        lane(c, v, i, o, a, 0, sh); pins(c, v, i, a)
    # ---------- hook ----------
    m = 1 - io(sg(t, hh, hh + .45))
    if m > 0:
        E = mix(7, 14, io(sg(t, h2 + .1, h2 + 1.15))); ye, xE, bw = v.Y(o1), v.X(1, E), v.zx; k = io(sg(t, .3, .8)) * m; x7 = v.X(1, 7)
        c.rectangle(xE - bw / 2, 0, bw, ye); c.set_source(lin(0, ye - 560, 0, ye, [(0, ORG, 0), (1, ORG, .55 * k)])); c.fill()
        for b in range(1, 24):
            xx_ = v.X(1, b); big = b % 5 == 0; a = m; c.rectangle(xx_ - 1.5, ye - (30 if big else 16) - 14, 3, 30 if big else 16); fill(c, INK, a * .7)
            if big and abs(b - E) > 1.6 and not (t > h2 + .6 and abs(b - 7) < 1.6): T(c, str(b), xx_, ye - 74, 34, INK, "SemiBold", a * .8)
        q = out(sg(t, tw("hook", "왜"), tw("hook", "왜") + .6)) * m                     # 내린다 = 7 → 14
        if q > 0: chip(c, "7번", x7, ye - 142, 34, "#8B8F9C", q); arrow(c, x7 - 52, ye - 142, mix(x7 - 52, xE + 62, q), ye - 142, ORG, 9, q, 30); chip(c, "보드를 내려요", (x7 + xE) / 2, ye - 222, 36, INK, q)
        d0 = out(sg(t, -.5, .7)); ball(c, xE, mix(v.Y(34.5), ye + 124, d0), 116, roll=1.8 * (1 - d0) + 1e-4, look=(-4 * bump(t, h2, 1.2), -5 * sg(t, tw("hook", "왜"), tw("hook", "왜") + .2)), blink=bump(t, tw("hook", "왜") + .9, .16)); chip(c, f"{round(E)}번", xE, ye - 142, 38, ORG, k)
        mask_top(c, 640, m)
    for a, b, s0, s1 in ((-1.2, h2 - .15, "38피트", "7번"), (h2 + .1, hh - .1, "45피트", "14번")): rise(c, s0, 300, 232, 112, t, a, INK, "Black", b); rise(c, s1, 800, 232, 124, t, a + .35, ORG, "Black", b)
    k = on(t, -.6, hh - .1); arrow(c, 500, 234, 640, 234, GRAY, 7, k, 26); rich(c, [N_("왜 "), O_("보드를 내려야"), N_(" 할까요?")], 400, 56, t, tw("hook", "오일이"), hh - .1)
    # ---------- skid · fric ----------
    w1, w2, w3 = tw("skid", "마른"), tw("skid", "여기가"), S0["fric"]; rr = S0["room"] - .35
    head(c, t, S0["skid"] + .1, w1 - .1, [B_("오일 위"), N_("에서는")], [N_("미끄러져요")]); head(c, t, w1 + .15, w2 - .1, [O_("마른 바닥"), N_("을 만나면")], [N_("꺾이기 시작해요")]); head(c, t, w2 + .1, w3 - .1, [N_("꺾이는 지점이")], [O_("브레이크포인트")]); head(c, t, w3 + .1, rr, [N_("마른 바닥의 마찰은")], [N_("오일 위의 "), O_("5배")])
    s = on(t, S0["skid"] + .35, rr)
    if s > 0:
        f = 38 * sg(t, S0["skid"] + .45, w1 + .15) + 22 * sg(t, w1 + .2, w1 + 2.0); E = 7; xb, yb = v.X(1, cb(38, E, f)), v.Y(f); poly(c, pts(v, 1, 38, E, max(.1, f)), ORG, 9, s); dry = sg(f, 38, 39.5)
        T(c, "38피트", v.X(1, 39) - 72, v.Y(38), 32, BLUE, "Bold", s, "r")
        if s > .5: ball(c, xb, yb, 46, roll=.1 + f * .04 + 6 * sg(f, 38, 60), rot=-.2 * sg(f, 38, 48), rd=-.3 * dry)
        if 2 < f < 58: arrow(c, xb - 50, yb, xb - 50 - mix(26, 140, dry), yb, MAG, mix(7, 13, dry), s * (1 - sg(t, w3, w3 + .3)))
        kk = out(sg(t, w2, w2 + .5)) * s; dot(c, v.X(1, 7), v.Y(38), 16, out(sg(t, w1 + .2, w1 + .6)) * s, MAG, sg(t, w2, w2 + 1.0)); chip(c, "브레이크포인트", 882, v.Y(38), 29, MAG, kk)
        x0 = v.X(1, 38)                                                       # 마찰 크기를 화살 길이로
        for yy_, n_, col, lb, t0, ln in ((v.Y(18), "1", BLUE, "오일 위 마찰", w3 + .2, 42), (v.Y(51), "5배", ORG, "마른 바닥 마찰", tw("fric", "다섯") - .3, 210)):
            kk = out(sg(t, t0, t0 + .6)) * s; c.rectangle(x0 + 24, yy_ - 24, ln * kk, 48); fill(c, col, .92 * kk); T(c, n_, *((x0 + 24 + ln / 2, yy_, 42, "#FFFFFF", "Black", kk) if ln > 100 else (x0 + 24 + ln + 16, yy_, 56, col, "Black", kk, "l"))); T(c, lb, x0 + 24, yy_ - 54, 32, INK, "Bold", kk, "l")
    # ---------- room ----------
    q = on(t, S0["room"] + .1, r1 - .5, .5); head(c, t, S0["room"] + .1, r1 - .25, [N_("파울라인에서 핀까지")], [O_("60피트")])
    if q > 0:
        xa = v.X(1, 0) + 86; kk = io(sg(t, S0["room"] + .2, S0["room"] + 1.3)); arrow(c, xa, v.Y(0), xa, mix(v.Y(0), v.Y(60), kk), INK, 8, q, 28); chip(c, "60피트", xa + 104, v.Y(30), 36, INK, q * kk)
    head(c, t, r1 + .1, S0["test"] - .25, [N_("오일이 길어지면")], [O_("꺾일 거리"), N_("가 줄어요")])
    if g1 > 0:
        e5 = (tw("room", "이십오 피트"), tw("room", "이십오 피트") + .5, tw("room", "사십오") - .1, tw("room", "십오 피트만"))
        for i, L in enumerate(LEN):
            T(c, f"{L}피트", v.X(i, 19.5), v.Y(0) + 46, 34, BLUE, "Bold", g1); k = out(sg(t, e5[i], e5[i] + .5)) * (1 - io(sg(t, S0["test"] - .1, S0["test"] + .4))) * g1
            if k > 0:
                x0, x1, y0, y1 = v.X(i, 39), v.X(i, 0), v.Y(L), v.Y(60); yk = mix(y0, y1, k); big = i in (0, 3); c.rectangle(x0, yk, x1 - x0, y0 - yk); fill(c, ORG, (.42 if big else .22) * k); T(c, str(60 - L), (x0 + x1) / 2, (y0 + y1) / 2 - 8, 74 if big else 52, INK, "Black", k); T(c, "피트", (x0 + x1) / 2, (y0 + y1) / 2 + 46, 26, INK, "SemiBold", k)
        k = on(t, e5[0], S0["test"] - .1); T(c, "꺾일 거리 = 60피트 − 오일 길이", 540, v.Y(0) + 128, 36, INK, "SemiBold", k)
    # ---------- test ----------
    wl = tw("test", "오일이"); head(c, t, S0["test"] + .1, wl - .1, [N_("같은 볼을 전부")], [O_("7번"), N_("으로 보내면")]); head(c, t, wl + .1, S0["angle"] - .3, [N_("오일이 길수록")], [N_("포켓에 "), R_("못 미쳐요")])
    e = on(t, S0["test"] + .15, S0["angle"] + .1)
    if e > 0:
        t1 = S0["test"] + .7; f = 60 * sg(t, t1, t1 + 2.0)
        for i, L in enumerate(LEN):
            q = (RED, GRN, RED, RED)[i]; t0 = t1 + 2.05 + .38 * i; kk = out(sg(t, t0, t0 + .4)) * e; dot(c, v.X(i, 7), v.Y(L), 9, out(sg(t, t1 - .5, t1 - .1)) * e, MAG)
            if f > 0: poly(c, pts(v, i, L, 7, f), ORG, 6, e)
            if e > .6: ball(c, v.X(i, cb(L, 7, f)), v.Y(f), 19, roll=.1 + f * .1)
            inset(c, v.X(i, 19.5), v.Y(0) + 184, 100, cb(L, 7, 60), q, kk, io(sg(t, t0 + .1, t0 + .75))); T(c, ("1번 핀 정면", "포켓", "겨우 스침", "1번 핀 놓침")[i], v.X(i, 19.5), v.Y(0) + 318, 36, q, "Bold", kk)
        T(c, "회전 300 · 시속 29km 볼을 단순하게 계산한 값이에요", 540, v.Y(0) + 366, 27, GRAY, "SemiBold", e * sg(t, t1 + 2, t1 + 2.5))
    # ---------- angle: 5도 = 1피트에 1보드 ----------
    z = on(t, S0["angle"] + .85, E0["angle"] - .25, .4); mask_top(c, 560, on(t, S0["angle"] + .3, E0["angle"] - .1, .4))
    if z > 0:
        f0, tx = 57.58, math.tan(math.radians(5)) * 12 / 1.0641; wa, wb = tw("angle", "일 피트 갈"), tw("angle", "한 보드")
        def pt(f): return v.X(1, 14.1 + tx * (f - f0)), v.Y(f)
        x0, y0 = pt(f0); x1, y1 = pt(f0 + 1); go = io(sg(t, wa - .1, wb + .25)); fb = f0 - .9 + .9 * io(sg(t, an1 - .2, an1 + .9)) + go; far = pt(f0 + 2.2); near = pt(f0 - 1.6)
        poly(c, [near, pt(fb)], ORG, 13, z); k = out(sg(t, wa - .2, wa + .3)) * z; k2 = out(sg(t, wb, wb + .5)) * z; k3 = out(sg(t, tw("angle", "오 도"), tw("angle", "오 도") + .5)) * z
        c.set_dash([4, 11]); c.set_line_width(3.5); c.set_source_rgba(*rgb(INK), .75 * max(k, k3)); c.move_to(x0, y0); c.line_to(x0, y1 - 40); c.stroke(); c.set_source_rgba(*rgb(INK), .75 * k); xl = x0 + 210; c.move_to(x0, y0); c.line_to(xl + 16, y0); c.move_to(x0, y1); c.line_to(xl + 16, y1); c.stroke(); c.set_dash([])
        arrow(c, xl, y0, xl, mix(y0, y1, go), BLUE, 11, k, 32); chip(c, "1피트", xl + 104, (y0 + y1) / 2, 46, BLUE, k)
        c.new_sub_path(); c.arc_negative(x0, y0, 300, -math.pi / 2, -math.pi / 2 - math.radians(5)); c.set_line_width(7); c.set_source_rgba(*rgb(INK), k3); c.stroke(); T(c, "5도", x0 - 120, y0 - 205, 78, INK, "Black", k3)
        ball(c, *pt(fb), 62, roll=.1 + (fb - f0) * 1.6, look=(-2, -4), blink=bump(t, an1 + 1.2, .16)) if t < wb + .12 else None
        if k2 > 0: c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_BUTT); c.move_to(x0, y1); c.line_to(mix(x0, x1, k2), y1); c.set_source_rgba(*rgb(MAG), k2); c.stroke(); [(c.rectangle(q_ - 3, y1 - 24, 6, 48), fill(c, MAG, k2)) for q_ in (x0, x1)]; chip(c, "1보드", x1 - 112, y1, 46, MAG, k2)
    head(c, t, S0["angle"] + .15, an1 - .1, [N_("그럼 얼마나")], [O_("내려야"), N_(" 할까요?")]); head(c, t, an1 + .1, E0["angle"] - .25, [N_("포켓에 "), O_("5도"), N_("로 들어가면")], [B_("1피트"), N_("에 "), M_("1보드"), N_("씩 옆으로 가요")])
    # ---------- shift ----------
    s = on(t, S0["shift"] + .35, tb - .3); mask_top(c, 430, on(t, S0["shift"] + .2, tb - .3, .4))
    if s > 0:
        wd = tw("shift", "한 보드"); E = mix(7, 8, io(sg(t, wd, wd + .9))); mv = sg(t, a38, a38 + .2); poly(c, pts(v, 1, 38, 7, 60, 20), ORG, 9, s, [4, 18] if mv else None); L2 = o1
        if mv: poly(c, pts(v, 1, L2, E, 60, 20), MAG, 10, s * mv)
        dot(c, v.X(1, E), v.Y(o1), 17, s, MAG if mv else ORG); xl, xr = 124, 956; n39 = o1 > 38.5; chip(c, "39피트" if n39 else "38피트", xl, v.Y(o1), 38, BLUE, s); chip(c, "8번" if E > 7.5 else "7번", xr, v.Y(o1), 42, MAG if mv else ORG, s)
        k = out(sg(t, a38 + .9, a38 + 1.3)) * (1 - sg(t, wd, wd + .3)) * s; xa, xe = v.X(1, cb(38, 7, 60)), v.X(1, cb(39, 7, 60)); chip(c, "1보드 모자라요", xe + 168, v.Y(60) + 52, 34, RED, k); arrow(c, xe + 52, v.Y(60) + 20, xa + 8, v.Y(60) + 20, RED, 7, k, 20)
        k = out(sg(t, wd + .8, wd + 1.2)) * s; chip(c, "포켓", xa + 96, v.Y(60) + 52, 38, GRN, k); k = out(sg(t, wd + .1, wd + .5)) * s; chip(c, "1보드 내려요", v.X(1, 8) - 190, v.Y(39) + 74, 38, MAG, k); arrow(c, v.X(1, 7) + 30, v.Y(39) + 74, v.X(1, 8) - 42, v.Y(39) + 74, MAG, 9, k, 26)
    wd = tw("shift", "한 보드"); head(c, t, S0["shift"] + .45, wd - .35, [N_("오일이 "), B_("1피트"), N_(" 길어지면")], [N_("브레이크포인트도 "), B_("1피트"), N_(" 늦어져요")], px=54); head(c, t, wd - .1, tb - .3, [N_("그래서")], [O_("1보드를 내려야"), N_(" 해요")])
    # ---------- usbc 표 · sum31 ----------
    if tab > 0:
        s31 = tw("sum31", "길이에서") + .1; head(c, t, tb + .05, S0["sum31"] - .1, [N_("미국볼링협회(USBC)")], [O_("연구 표"), N_("도 같아요")]); rich(c, [N_("길이에서 보드를 빼면")], 176, 58, t, S0["sum31"] + .1, S0["rev"] - .5); rich(c, [N_("전부 "), O_("31")], 262, 72, t, tw("sum31", "전부") - .1, S0["rev"] - .5)
        x0, y0, rh, wt = 100, 352, 72, 880; c.push_group()
        for e, a in ((26, .035), (14, .05), (5, .06)): rrect(c, x0 - e / 2, y0 + 8 - e / 2, wt + e, 76 + rh * 11 + e, 34); fill(c, INK, a)
        rrect(c, x0, y0, wt, 76 + rh * 11, 30); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.save(); c.clip(); c.rectangle(x0, y0, wt, 76); fill(c, INK)
        cx = (x0 + 170, x0 + 440, x0 + 710); [T(c, h_, xx_, y0 + 38, 34, "#FFFFFF", "Bold") for h_, xx_ in zip(("오일 길이", "보드 (5도)", "길이 − 보드"), cx)]
        say = {35: tw("usbc", "삼십오"), 38: tw("usbc", "삼십팔"), 45: tw("usbc", "사십오")}
        for j, (L, bd) in enumerate(USBC.items()):
            y = y0 + 76 + rh * j; yc = y + rh / 2; hi = io(sg(t, say[L], say[L] + .3)) if L in say else 0; a = out(sg(t, tb + .25 + j * .05, tb + .7 + j * .05))
            if j % 2: c.rectangle(x0, y, wt, rh); fill(c, "#F3F2EE")
            if hi > 0: c.rectangle(x0, y, wt, rh); fill(c, ORG, .17 * hi)
            T(c, f"{L}피트", cx[0], yc, 42, BLUE, "Bold", a); T(c, f"{bd:.1f}번", cx[1], yc, 46 if hi > .5 else 42, ORG if hi > .5 else INK, "Black" if hi > .5 else "SemiBold", a); k = out(sg(t, s31 + j * .09, s31 + .4 + j * .09)); T(c, f"{L - bd:.1f}", cx[2], yc, 44, INK, "Bold", k, dy=14 * (1 - k))
        k = out(sg(t, tw("sum31", "전부"), tw("sum31", "전부") + .5))
        if k > 0: c.rectangle(x0 + 575, y0 + 76, 270, rh * 11); fill(c, BG, .0); rrect(c, x0 + 590, y0 + 82, 240, rh * 11 - 12, 22); c.set_line_width(7); c.set_source_rgba(*rgb(ORG), k); c.stroke()
        c.restore(); c.new_path(); c.pop_group_to_source(); c.paint_with_alpha(tab); T(c, "반올림하면 전부 31", x0 + 710, y0 + 76 + rh * 11 + 42, 38, ORG, "Bold", k * tab); T(c, "닐 스트레멜, USBC 'Entry Angle'", x0 + 16, y0 + 76 + rh * 11 + 42, 27, GRAY, "SemiBold", tab * sg(t, tb + .5, tb + 1), "l")
    # ---------- rev ----------
    sr = S0["rev"]; wf = tw("rev", "서는 자리"); head(c, t, sr + .05, wf - .1, [N_("회전이 많아도")], [N_("브레이크포인트는 "), O_("7번")]); head(c, t, wf + .1, sm - .25, [M_("서는 자리를 내려서")], [N_("벌려 던져요")])
    s = on(t, sr - .1, sm - .3)
    if s > 0:
        ye, x7 = v.Y(38), v.X(1, 7); B = PATH["400"]; f = 60 * sg(t, wf + .5, wf + 2.3); poly(c, pts(v, 1, 38, 7, 60), ORG, 9, s, [4, 18] if t > wf else None); T(c, "38피트", v.X(1, 39) - 72, ye, 32, BLUE, "Bold", s, "r"); chip(c, "7번", v.X(1, 0) + 92, ye, 38, ORG, s)
        fs = [q_ for q_ in np.arange(0, f, .5)] + [f]; pb = [(v.X(1, float(np.interp(q_, B[:, 0], B[:, 1]))), v.Y(q_)) for q_ in fs]; poly(c, pb, MAG, 10, s) if f > 0 else None
        k = s * out(sg(t, wf + .1, wf + .5)); xs, xn = v.X(1, cb(38, 7, 0)), pb[0][0]; yb = v.Y(0) + 33; T(c, "회전 300", xs + 36, yb, 31, ORG, "Bold", s); T(c, "회전 400", xn - 36, yb, 31, MAG, "Bold", k); dot(c, x7, ye, 16, s, ORG, sg(t, tw("rev", "칠번"), tw("rev", "칠번") + 1))
        if s > .6: kk = io(sg(t, wf, wf + .5)); ball(c, mix(xs, pb[-1][0], kk) if f == 0 else pb[-1][0], pb[-1][1] - 50 * (1 - sg(f, 0, 6)), 46, roll=.1 + f * .05 + 6 * sg(f, 38, 60), rd=-.3 * sg(f, 38, 40))
    # ---------- summary ----------
    s = io(sg(t, sm + .2, sm + .8))
    if s > 0:
        head(c, t, sm + .1, tw("summary", "연습") - .1, [O_("31"), N_("은")], [N_("출발점이에요")]); head(c, t, tw("summary", "연습") + .1, 999, [N_("연습 투구로 확인하고")], [O_("1~2보드"), N_("씩 옮겨 보세요")]); f = 60 * io(sg(t, sm + .7, sm + 2.2))
        for i, L in enumerate(LEN):
            T(c, f"{L}피트", v.X(i, 19.5), v.Y(0) + 46, 34, BLUE, "Bold", s); k = out(sg(t, sm + .7 + .15 * i, sm + 1.1 + .15 * i)) * s
            if f > 0: poly(c, pts(v, i, L, L - 31, f), ORG, 6, s)
            dot(c, v.X(i, L - 31), v.Y(L), 11, k, MAG); chip(c, f"{L - 31}번", v.X(i, 19.5), v.Y(0) + 114, 42, MAG, k)
        k = out(sg(t, sm + 1.5, sm + 2.0)); T(c, "오일 길이 − 31 = 브레이크포인트", 540, v.Y(0) + 214, 54, INK, "Black", k); T(c, "출처: Stremmel (USBC) · Ji 외 (2025) AIP Advances", 540, v.Y(0) + 280, 27, GRAY, "SemiBold", k)
    if sub:
        for x in SUBS:
            if x["start"] - .05 <= t < x["end"]: subtitle(c, x["text"], min(1, out(sg(t, x["start"] - .05, x["start"] + .08)))); break
    return compose(sf, v.zx)


if __name__ == "__main__":
    print([round(cb(L, 7, 60), 1) for L in LEN], [round(cb(L, L - 31, 60), 1) for L in LEN], {k: round(k - b, 1) for k, b in USBC.items()})
    if ARG[0] == "sheet":
        n = int(ARG[2]); th = [cv2.resize(frame(float(x)), (432, 768), interpolation=cv2.INTER_AREA) for x in ARG[3:]]
        while len(th) % n: th.append(np.zeros_like(th[0]))
        cv2.imwrite(ARG[1], np.vstack([np.hstack(th[i:i + n]) for i in range(0, len(th), n)]))
    elif ARG[0] == "still": cv2.imwrite(ARG[1], frame(float(ARG[2]), False))
    else:
        out_ = ARG[1]; tmp = out_[:-4] + ".tmp.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmp], stdin=subprocess.PIPE)
        for i in range(int(round(DUR * 30))): ff.stdin.write(cv2.cvtColor(frame(i / 30), cv2.COLOR_BGR2RGB).tobytes())
        ff.stdin.close(); assert ff.wait() == 0; os.replace(tmp, out_); print("ok", DUR)
