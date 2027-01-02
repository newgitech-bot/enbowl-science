"""위에서 본 레인 도면 모션그래픽 공통 도구 (2D). 좌표: 가로 = 보드(오른쪽 거터 = 0), 세로 = 피트.
2027-01-02 준서님 선택 'B 평면 도면을 더 고급스럽게'. Blender 없이 cairo 로 그려 몇 분이면 렌더된다."""
import math, random, sys
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anbori2d import anbori, rgb, ell, fill  # noqa: E402
from brand import font  # noqa: E402
W, H, FPS = 1080, 1920, 30
INK, GRAY, ORG, BLUE, MAG, BG = "#1D2030", "#7C808E", "#FF7200", "#2E7DBE", "#C22D63", "#F5F3EE"
RED, GRN = "#D0362B", "#1F8A5B"
P = 63.0     # 레인 사이 간격(보드)
RACK = [(0, 0)] + [(-.5, 1), (.5, 1)] + [(-1, 2), (0, 2), (1, 2)] + [(-1.5, 3), (-.5, 3), (.5, 3), (1.5, 3)]


def bump(t, a, d): x = (t - a) / d; return math.sin(math.pi * x) if 0 < x < 1 else 0.0


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()



def surf(im):
    a = np.array(im.convert("RGBA")).astype(np.uint16); al = a[..., 3:4]
    a[..., :3] = a[..., :3] * al // 255
    b = np.ascontiguousarray(a[..., [2, 1, 0, 3]].astype(np.uint8))
    return cairo.ImageSurface(cairo.FORMAT_ARGB32, im.width, im.height, bytearray(b.tobytes()), im.width * 4)


def cl(x): return max(0.0, min(1.0, x))
def sg(t, a, b): return cl((t - a) / (b - a))
def io(x): return 16 * x ** 5 if x < .5 else 1 - (-2 * x + 2) ** 5 / 2          # 느리게 시작해서 느리게 멈춤
def out(x): return 1 - (1 - x) ** 4
def mix(a, b, k): return a + (b - a) * k
def lmix(a, b, k): return math.exp(mix(math.log(a), math.log(b), k))


# ---------- 질감 ----------
def wood():
    r = np.random.RandomState(4); h, w = 1800, 39 * 24; im = np.zeros((h, w, 3), np.float32); base = np.array([238, 214, 176], np.float32)
    for i in range(39):
        tone = r.uniform(-9, 9); n = r.randn(h // 30, 24).astype(np.float32); g = cv2.resize(n, (24, h), interpolation=cv2.INTER_CUBIC) * 3.2; f = cv2.GaussianBlur(r.randn(h, 24).astype(np.float32), (0, 0), sigmaX=.7, sigmaY=26); f = f / f.std() * 3.0
        b = base + tone * np.array([1, .9, .7]) + (g + f)[..., None] * np.array([1, .95, .85]); b[:, :1] -= 20; b[:, 1:2] -= 8; im[:, i * 24:(i + 1) * 24] = b
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))


WOOD = surf(wood()); WW, WH = 39 * 24, 1800


@lru_cache(None)
def txt(s, col, weight="Bold", size=170):
    f = font(weight, size); d = ImageDraw.Draw(Image.new("L", (1, 1))); b = d.textbbox((0, 0), s, font=f); a = d.textbbox((0, 0), "31", font=f)
    im = Image.new("RGBA", (b[2] - b[0] + 20, int(size * 1.4)), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10 - b[0], size * .7 - (a[1] + a[3]) / 2), s, font=f, fill=tuple(int(v * 255) for v in rgb(col)) + (255,)); return surf(im), im.width, im.height


def T(c, s, x, y, px, col=INK, weight="Bold", a=1.0, anchor="m", dy=0.0):
    """px = 글자 크기. 숫자 가운데 높이를 y 에 맞춘다"""
    if a <= 0: return 0
    t, w, h = txt(s, col, weight); k = px / 170; x0 = x - {"m": w * k / 2, "l": 10 * k, "r": w * k - 10 * k}[anchor]; c.save(); c.translate(x0, y + dy - h * k / 2); c.scale(k, k); c.set_source_surface(t, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore(); return (w - 20) * k


def rise(c, s, x, y, px, t, t0, col=INK, weight="Bold", t1=99, anchor="m", d=.55):
    """아래에서 조용히 올라오는 글자 (가려진 틈에서 나옴)"""
    k = out(sg(t, t0, t0 + d)); q = io(sg(t, t1, t1 + .35)); c.save(); c.rectangle(0, y - px * .66, W, px * 1.34); c.clip(); w = T(c, s, x, y, px, col, weight, min(1, k * 1.5) * (1 - q), anchor, dy=px * 1.1 * (1 - k) - px * .5 * q); c.restore(); return w


def rich(c, parts, y, px, t, t0, t1=99, weight="Bold"):
    ws = [(txt(s, col, weight)[1] - 20) * px / 170 for s, col in parts]; x = 540 - sum(ws) / 2
    for i, ((s, col), w) in enumerate(zip(parts, ws)): rise(c, s, x, y, px, t, t0 + i * .07, col, weight, t1, "l"); x += w


class Cam:
    def __init__(s, x, f, zx, zy, ay): s.x, s.f, s.zx, s.zy, s.ay = x, f, zx, zy, ay
    def X(s, lane, b): return 540 + (lane * P + 19.5 - b - s.x) * s.zx
    def Y(s, f): return s.ay - (f - s.f) * s.zy



SH = []
def shadow_rect(x, y, w, h, a): SH.append((x, y, w, h, a))


def lin(x0, y0, x1, y1, st):
    g = cairo.LinearGradient(x0, y0, x1, y1); [g.add_color_stop_rgba(o, *rgb(col), a) for o, col, a in st]; return g


def lane(c, v, i, oil, a=1.0, dim=0.0, sheen=0.0):
    x0, x1, y0, y1 = v.X(i, 39), v.X(i, 0), v.Y(0), v.Y(60); w = x1 - x0; g = w * .105; top = v.Y(66.2)
    if x1 + g < -40 or x0 - g > W + 40 or a <= 0: return
    c.push_group(); r = min(18, w * .06)
    c.save(); rrect(c, x0 - g, top, w + 2 * g, y0 - top, r); c.clip()
    c.set_source(lin(0, top, 0, y0, [(0, "#2A2D3A", 1), (.12, "#31343F", 1), (1, "#3A3E4B", 1)])); c.paint()
    for a0, a1 in ((x0 - g, x0), (x1, x1 + g)): c.rectangle(a0, top, a1 - a0, y0 - top); c.set_source(lin(a0, 0, a1, 0, [(0, "#14161F", .75), (.35, "#5B6070", .75), (.6, "#6C7284", .8), (1, "#1A1C26", .8)])); c.fill()
    c.save(); c.translate(x0, y1); c.scale(w / WW, (y0 - y1) / WH); c.set_source_surface(WOOD, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.rectangle(0, 0, WW, WH); c.fill(); c.restore()
    c.rectangle(x0, top, w, y1 - top); c.set_source(lin(0, top, 0, y1, [(0, "#1E2029", 1), (1, "#3C3F4A", 1)])); c.fill()      # 핀 자리
    for n in range(7):                                                     # 화살표
        b = 5 * (n + 1); f = 12.6 + (3 - abs(n - 3)) * 1.05; X, Y = v.X(i, b), v.Y(f); s = max(2.2, min(v.zx * .55, 16)); c.move_to(X - s, Y + s * 1.5); c.line_to(X, Y - s * 1.9); c.line_to(X + s, Y + s * 1.5); c.line_to(X, Y + s * .7); c.close_path(); fill(c, "#8A5A2C", .85)
    if oil > 0:                                                            # 오일: 나무결이 비치는 막
        ye = v.Y(oil); m = w / 39 * 1.0; c.save(); c.rectangle(x0 + m, ye, w - 2 * m, y0 - ye); c.clip(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(*rgb("#B9DDF5"), 1); c.paint(); c.set_operator(cairo.OPERATOR_OVER); c.set_source(lin(0, y0, 0, ye, [(0, "#2F8FDB", .74), (.5, "#3E9BE2", .66), (.9, "#62B2EC", .54), (1, "#7CC0F0", .50)])); c.paint()
        c.set_source(lin(x0, 0, x1, 0, [(0, "#FFFFFF", .20), (.14, "#FFFFFF", .02), (.5, "#FFFFFF", .10), (.86, "#FFFFFF", .02), (1, "#FFFFFF", .16)])); c.paint()
        if sheen > 0:
            q = mix(y0 + 500, ye - 700, sheen); gr = cairo.LinearGradient(x0, q, x0 + w * .5, q + 420); [gr.add_color_stop_rgba(o, 1, 1, 1, al) for o, al in ((0, 0), (.45, .0), (.5, .34), (.56, .10), (.7, 0), (1, 0))]; c.set_source(gr); c.paint()
        c.restore(); e = max(1.5, min(5, v.zy * .05)); c.rectangle(x0 + m, ye - e / 2, w - 2 * m, e); fill(c, "#FFFFFF", .85); c.rectangle(x0 + m, ye + e / 2, w - 2 * m, e * 1.6); fill(c, "#3F8FC9", .35)
    c.set_source(lin(x0, 0, x0 + w * .05, 0, [(0, "#1A0F00", .30), (1, "#1A0F00", 0)])); c.rectangle(x0, y1, w * .05, y0 - y1); c.fill(); c.set_source(lin(x1, 0, x1 - w * .05, 0, [(0, "#1A0F00", .22), (1, "#1A0F00", 0)])); c.rectangle(x1 - w * .05, y1, w * .05, y0 - y1); c.fill()
    if dim: c.set_source_rgba(*rgb(BG), dim); c.paint()
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a); shadow_rect(x0 - g, top, w + 2 * g, y0 - top, a * (1 - dim))


def pins(c, v, i, a=1.0, t=99, t0=99):
    w = v.X(i, 0) - v.X(i, 39); r = max(4.0, w * .030)
    for n, (q, row) in enumerate(RACK):
        x, y = v.X(i, 19.5) + q * w * .272, v.Y(61.2) - row * (v.Y(61.2) - v.Y(65.2)) / 3; k = out(sg(t, t0 + row * .05, t0 + row * .05 + .9)); rn = random.Random(n + 3)
        x += k * (q * 26 + rn.uniform(-34, 34)) * w / 560; y -= k * rn.uniform(8, 46) * w / 560; al = a * (1 - sg(t, t0 + .45, t0 + 1.0))
        if al <= 0: continue
        g = cairo.RadialGradient(x - r * .3, y - r * .35, r * .1, x, y, r); g.add_color_stop_rgba(0, 1, 1, 1, al); g.add_color_stop_rgba(.75, .95, .95, .96, al); g.add_color_stop_rgba(1, .78, .79, .83, al); ell(c, x, y, r, r); c.set_source(g); c.fill(); ell(c, x, y, r * .52, r * .52); c.set_line_width(r * .13); c.set_source_rgba(*rgb("#D8432F"), al); c.stroke()


def dot(c, x, y, r, k, col=ORG, pulse=0.0):
    if k <= 0: return
    if pulse > 0: ell(c, x, y, r * (1 + 2.6 * out(pulse)), r * (1 + 2.6 * out(pulse))); c.set_line_width(2.5); c.set_source_rgba(*rgb(col), (1 - pulse) * .7); c.stroke()
    g = cairo.RadialGradient(x, y + r * .4, r * .3, x, y + r * .4, r * 2.1); g.add_color_stop_rgba(0, 0, 0, 0, .35 * k); g.add_color_stop_rgba(1, 0, 0, 0, 0); ell(c, x, y + r * .4, r * 2.1, r * 2.1); c.set_source(g); c.fill(); ell(c, x, y, r * k, r * k); fill(c, "#FFFFFF"); ell(c, x, y, r * .6 * k, r * .6 * k); fill(c, col)


def chip(c, s, x, y, px, col, k=1.0, fg="#FFFFFF", anchor="m"):
    if k <= 0: return
    w = (txt(s, fg, "Bold")[1] - 20) * px / 170 + px * 1.1; h = px * 1.75; x0 = x - {"m": w / 2, "l": 0, "r": w}[anchor]; c.push_group(); rrect(c, x0, y - h / 2, w, h, h / 2); fill(c, col); T(c, s, x0 + w / 2, y, px, fg, "Bold"); c.pop_group_to_source(); c.paint_with_alpha(k)


def ball(c, x, y, R, rot=0, roll=0.0, look=(0, 0), wide=.15, blink=0.0, rd=0.0):
    g = cairo.RadialGradient(x + R * .12, y + R * .30, R * .5, x + R * .12, y + R * .30, R * 1.42); g.add_color_stop_rgba(0, .1, .05, 0, .50); g.add_color_stop_rgba(1, .1, .05, 0, 0); ell(c, x + R * .12, y + R * .3, R * 1.42, R * 1.42); c.set_source(g); c.fill(); anbori(c, x, y, R, rot=rot, look=look, wide=wide, blink=blink, roll=roll, roll_dir=rd)
    g = cairo.RadialGradient(x - R * .35, y - R * .45, R * .1, x, y, R); g.add_color_stop_rgba(0, 1, 1, 1, .20); g.add_color_stop_rgba(.55, 1, 1, 1, 0); g.add_color_stop_rgba(.8, .5, .15, 0, 0); g.add_color_stop_rgba(1, .5, .15, 0, .26); ell(c, x, y, R, R); c.set_source(g); c.fill()




yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d_ = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 760) / 1350) ** 2); _b = np.array([v * 255 for v in rgb(BG)][::-1], np.float32)
BGIM = np.clip(_b * (1.018 - .075 * np.clip(d_, 0, 1.3)[..., None] ** 2) + np.random.RandomState(1).normal(0, .9, (H, W, 1)), 0, 255).astype(np.uint8)


# ---------- 이 스타일 공통 부품 ----------
def on(t, a, b, d=.45): return io(sg(t, a, a + d)) * (1 - io(sg(t, b, b + d)))


def head(c, t, a, b, *rows, px=58, y=176):
    """위쪽 제목 1~2줄. 줄마다 [(글자, 색), ...]"""
    for i, r in enumerate(rows): rich(c, r, (y if len(rows) > 1 else y + 30) + 82 * i, px, t, a + .22 * i, b)


def arrow(c, x0, y0, x1, y1, col, w, a=1.0, h=None):
    d = math.hypot(x1 - x0, y1 - y0)
    if d < 2 or a <= 0: return
    ux, uy = (x1 - x0) / d, (y1 - y0) / d; h = min(h or w * 2.6, d * .8)
    c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_line_width(w); c.move_to(x0, y0); c.line_to(x1 - ux * h * .9, y1 - uy * h * .9); c.set_source_rgba(*rgb(col), a); c.stroke()
    c.move_to(x1, y1); c.line_to(x1 - ux * h - uy * h * .62, y1 - uy * h + ux * h * .62); c.line_to(x1 - ux * h + uy * h * .62, y1 - uy * h - ux * h * .62); c.close_path(); fill(c, col, a)


def poly(c, pts, col, w, a=1.0, dash=None):
    """흰 테두리를 두른 선"""
    if len(pts) < 2 or a <= 0: return
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, cc, aa in ((w + 4.5, "#FFFFFF", .85), (w, col, 1.0)):
        c.set_dash(dash or []); c.set_line_width(ww); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*rgb(cc), aa * a); c.stroke()
    c.set_dash([])


def mask_top(c, h, k):
    """확대 장면에서 제목 자리를 바탕색으로 비운다"""
    if k > 0: c.rectangle(0, 0, W, h); c.set_source(lin(0, 0, 0, h, [(0, BG, k), (.72, BG, k), (1, BG, 0)])); c.fill()


def inset(c, x, y, R, b60, col, k, go):
    """핀 앞 확대(실제 비율): b60 = 핀 앞에서 볼이 있는 보드. 1번 핀 가운데 = 20번 보드"""
    if k <= 0: return
    c.push_group(); ell(c, x, y, R, R); c.set_source_rgb(*rgb("#2C2F3B")); c.fill_preserve(); c.clip(); q = R / 15.5; cy = y + R * .10
    c.rectangle(x - R, cy + 2.0 * q, 2 * R, R * 2); fill(c, "#E7D3AE"); th = math.radians(4.6); dx = (20 - b60) * 1.0641; px = py = None
    for s in np.arange(16, -14, -.1):
        bx, by = dx + math.tan(th) * s, s
        if min(math.hypot(bx - u, by - w) for u, w in ((0, 0), (-6, -10.4), (6, -10.4))) <= 6.6: break
        px, py = bx, by
    bx, by = px + math.tan(th) * 16 * (1 - go), py + 16 * (1 - go)
    for u, w in ((0, 0), (-6, -10.4), (6, -10.4), (12, -20.8), (0, -20.8), (-12, -20.8)):
        X0, Y0, r = x + u * q, cy + w * q, 2.38 * q; g = cairo.RadialGradient(X0 - r * .3, Y0 - r * .3, r * .1, X0, Y0, r); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, .80, .81, .85); ell(c, X0, Y0, r, r); c.set_source(g); c.fill(); ell(c, X0, Y0, r * .5, r * .5); c.set_line_width(2.2); c.set_source_rgb(*rgb("#D8432F")); c.stroke()
    anbori(c, x + bx * q, cy + by * q, 4.25 * q, wide=.3); ell(c, x, y, R - 3, R - 3); c.set_line_width(7); c.set_source_rgb(*rgb(col)); c.stroke(); c.pop_group_to_source(); c.paint_with_alpha(k)


def subtitle(c, text, k=1.0, y=1484, px=46):
    """나레이션 자막: 흰 알약 + 남색 글자, *강조* 는 주황. 인스타 아래쪽 문구(y 1550~) 위"""
    if k <= 0: return
    segs = [(s, ORG if i % 2 else INK) for i, s in enumerate(text.split("*")) if s]
    sp = [(txt(s.replace(" ", "\u00a0"), col, "Bold")[1] - 20) for s, col in segs]; w = sum(sp) * px / 170
    if w > 860: px = px * 860 / w; w = 860
    x0 = 540 - w / 2; c.push_group(); g = 34; hh = 82
    for e, a in ((14, .05), (8, .07), (3, .08)): rrect(c, x0 - g - e / 2, y - hh / 2 + 5 - e / 2, w + 2 * g + e, hh + e, (hh + e) / 2); fill(c, "#1D2030", a)
    rrect(c, x0 - g, y - hh / 2, w + 2 * g, hh, hh / 2); fill(c, "#FFFFFF", .96); x = x0
    for (s, col), ww in zip(segs, sp): T(c, s.replace(" ", "\u00a0"), x, y + 1, px, col, "Bold", 1, "l"); x += ww * px / 170
    c.pop_group_to_source(); c.paint_with_alpha(k)


def compose(sf, zx):
    """레인 그림자를 깔고 바탕과 합쳐 BGR 프레임으로"""
    sf.flush(); A = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4); bg = BGIM.copy()
    if SH and zx < 24:
        q = np.zeros((480, 270), np.float32)
        for x, y, w, h, a in SH: cv2.rectangle(q, (int((x + 6) / 4), int((y + 26) / 4)), (int((x + w - 2) / 4), int((y + h + 22) / 4)), float(a) * .46, -1)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 7.5), (W, H)); bg = (bg * (1 - q[..., None] * np.array([.80, .86, .92], np.float32))).astype(np.uint8)
    al = A[..., 3:4].astype(np.uint16); return (A[..., :3] + bg.astype(np.uint16) * (255 - al) // 255).astype(np.uint8)
