"""3D 프레임 위에 자막·그래픽을 얹어 릴스 mp4 로 합성."""
from functools import lru_cache
import json, sys, subprocess, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from brand import font, ORANGE, WHITE, DARK, PEACH

FPS = 24; W, H = 1080, 1920; M = 70
AUDIO = sys.argv[4] if len(sys.argv) > 4 else None

def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def rich_lines(text):
    """'*강조*' 표시를 (조각, 강조여부) 목록으로"""
    out = []
    for line in text.split("\n"):
        segs = []; hl = False
        for i, part in enumerate(line.split("*")):
            if part: segs.append((part, i % 2 == 1))
        out.append(segs)
    return out

def caption_box(text, size=74):
    f = font("Black", size)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = rich_lines(text)
    lw = [sum(tmp.textlength(p, font=f) for p, _ in l) for l in lines]
    bw = int(max(lw) + 70); lh = int(size * 1.28); bh = lh * len(lines) + 50
    img = Image.new("RGBA", (bw + 8, bh + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((4, 4, bw + 3, bh + 3), fill=(12, 12, 14, 235), outline=(255, 255, 255, 255), width=4)
    y = 26
    for l, w in zip(lines, lw):
        x = (bw - w) / 2 + 4
        for p, hl in l:
            d.text((x, y), p, font=f, fill=ORANGE if hl else WHITE)
            x += d.textlength(p, font=f)
        y += lh
    return img

def caption_stroke(text, size=86):
    """레퍼런스풍 자막: 흰 글자 + 진한 남색 외곽선, 강조는 노랑 (배경 상자 없음)"""
    f = font("Black", size)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = rich_lines(text)
    sw = int(size * 0.13)
    lw = [sum(tmp.textlength(p, font=f) for p, _ in l) for l in lines]
    lh = int(size * 1.25)
    img = Image.new("RGBA", (int(max(lw)) + sw * 2 + 20, lh * len(lines) + sw * 2 + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = sw + 2
    for l, w in zip(lines, lw):
        x = (img.width - w) / 2
        for p, hl in l:
            d.text((x, y), p, font=f, fill=(255, 214, 60) if hl else WHITE, stroke_width=sw, stroke_fill=(32, 30, 58))
            x += d.textlength(p, font=f)
        y += lh
    return img

def subtitle(text, size=56, maxw=840):
    """나레이션 자막 (D안): 흰 글씨 + 남색 테두리, *강조* 는 노란색. 폭 maxw 넘으면 글자 줄임."""
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    segs = rich_lines(text)[0]
    while True:
        f = font("Black", size)
        w = sum(tmp.textlength(p, font=f) for p, _ in segs)
        if w <= maxw or size <= 42: break
        size -= 2
    sw = max(5, int(size * 0.12))
    img = Image.new("RGBA", (int(w) + sw * 2 + 8, int(size * 1.35) + sw * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img); x = sw + 4
    for p, hl in segs:
        d.text((x, sw), p, font=f, fill=(255, 214, 60) if hl else WHITE, stroke_width=sw, stroke_fill=(32, 30, 58))
        x += d.textlength(p, font=f)
    return img

# 자막 자리 (2026-12-03): 인스타 릴스 화면의 아래쪽(계정명·문구, y≈1550~)과 오른쪽 버튼(x≈960~)을
# 피한 하단 1/3 띠. 한 편 안에서 위치가 튀지 않게 기본 1290, 겹칠 때만 바로 아래 1400.
# 새 릴스의 칩·라벨·게이지는 y 1270 위에서 끝나게 둔다(게이지는 자막이 있으면 자동으로 올라감).
SUB_SLOTS = (1290, 1400)
SUB_TOP = 1270

def gauge_y(spec, g):
    h = 110 + len(g["rows"]) * 104
    if "y" in g: return g["y"]
    return min(1060, SUB_TOP - 10 - h) if spec.get("subtitles") else 1060

def busy_boxes(spec, s, e):
    """[s, e) 동안 화면에 나오는 오버레이들의 세로 구간"""
    out = []
    def on(a, b): return a < e and b > s
    for c in spec.get("chips", []):
        if on(c["start"], c["end"]): out.append((c["y"], c["y"] + 90))
    for lb in spec.get("labels", []):
        if on(lb["start"], lb["end"]): out.append((lb["y"], lb["y"] + 95))
    gs = spec.get("gauges")
    for g in (gs if isinstance(gs, list) else [gs] if gs else []):
        if on(g["start"], g["end"]):
            y0 = gauge_y(spec, g); out.append((y0, y0 + 110 + len(g["rows"]) * 104))
    c = spec.get("counter")
    if c and on(c["start"], c["end"]): out.append((700, 1020 + 58 * len(c["note"].split("\n")) + 20))
    return out

def sub_y(spec, s, e, h):
    boxes = busy_boxes(spec, s, e)
    for y in SUB_SLOTS:
        if all(y + h + 10 <= a or y - 10 >= b for a, b in boxes):
            return y
    return SUB_SLOTS[0]

PIX_FONT = str(Path(__file__).resolve().parents[2] / "fonts" / "Galmuri11-Bold.ttf")


def thought(text, size=50, kind="think", tail="left", px=5, vis=None):
    """픽셀 말풍선 (2026-12-06 준서님: 생각·대사 모두 픽셀 말풍선).
    kind: think(생각: 꼬리가 작은 네모 2개) / say(대사: 계단식 삼각 꼬리). tail: left / right (꼬리 방향).
    작은 캔버스에 갈무리11(픽셀 글꼴, OFL) 로 그린 뒤 px 배 최근접 확대. *강조* 는 주황."""
    f = ImageFont.truetype(PIX_FONT, 12)
    segs = rich_lines(text)[0]
    tmp = ImageDraw.Draw(Image.new("L", (1, 1))); tmp.fontmode = "1"
    tw = int(sum(tmp.textlength(p_, font=f) for p_, _ in segs))
    bw, bh = tw + 14, 20                       # 말풍선 몸 (픽셀 단위)
    cw, ch = bw + 3, bh + 13                   # 그림자·꼬리 자리
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = "1"
    INK, FILL, SH = (24, 24, 30, 255), (255, 255, 255, 255), (0, 0, 0, 70)

    def rbox(x0, y0, x1, y1, fill, outline=None):
        # 모서리 2칸 깎은 계단식 사각형
        d.rectangle((x0 + 2, y0, x1 - 2, y1), fill=fill); d.rectangle((x0, y0 + 2, x1, y1 - 2), fill=fill)
        d.point([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=fill)
        if outline:
            d.line((x0 + 2, y0, x1 - 2, y0), fill=outline); d.line((x0 + 2, y1, x1 - 2, y1), fill=outline)
            d.line((x0, y0 + 2, x0, y1 - 2), fill=outline); d.line((x1, y0 + 2, x1, y1 - 2), fill=outline)
            d.point([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=outline)

    rbox(2, 2, bw + 1, bh + 1, SH)                           # 그림자
    rbox(0, 0, bw - 1, bh - 1, FILL, INK)
    L = tail == "left"
    tx = 4 if L else bw - 12

    def px_(x, y, c):   # 꼬리 방향에 맞춰 좌우 뒤집어 찍기
        d.point((tx + x, y) if L else (tx + 7 - x, y), fill=c)

    if kind == "say":   # 계단식 직각 삼각 꼬리 (아래로)
        for i, b_ in enumerate((8, 7, 5, 3)):
            y = bh - 1 + i
            px_(0, y, INK); px_(b_, y, INK)
            for x in range(1, b_):
                px_(x, y, FILL)
        px_(0, bh + 3, INK); px_(1, bh + 3, INK); px_(2, bh + 3, INK)
        px_(0, bh + 4, INK)
    else:               # 생각: 모서리 깎은 작은 네모 2개 (동그라미 느낌)
        for (x0, y0, n) in ((2, bh + 1, 6), (0, bh + 8, 4)):
            for yy in range(n):
                for xx in range(n):
                    corner = (xx in (0, n - 1)) and (yy in (0, n - 1))
                    if corner:
                        continue
                    edge = xx in (0, n - 1) or yy in (0, n - 1) or ((xx in (1, n - 2)) and (yy in (1, n - 2)))
                    px_(x0 + xx, y0 + yy, INK if edge else FILL)
    x = 7
    for p_, hl in segs:
        if vis is not None:                   # 한 글자씩 나오는 말풍선: vis 글자까지만
            p_, vis = p_[:max(0, vis)], vis - len(p_)
        d.text((x, 3), p_, font=f, fill=(255, 114, 0, 255) if hl else INK)
        x += d.textlength(p_, font=f)
    return im.resize((cw * px, ch * px), Image.NEAREST)


HEART = ["..XX.XX..", ".XoOXOOX.", "XoOOOOOOX", "XOOOOOOOX", ".XOOOOOX.", "..XOOOX..", "...XOX...", "....X...."]


def pixel_heart(px=12):
    """픽셀 하트 (EP.19 엔딩). X 테두리, o 하이라이트, O 빨강."""
    cols = {"X": (90, 20, 40, 255), "O": (255, 70, 110, 255), "o": (255, 200, 215, 255)}
    im = Image.new("RGBA", (9, 8), (0, 0, 0, 0))
    for y, row in enumerate(HEART):
        for x, c in enumerate(row):
            if c in cols:
                im.putpixel((x, y), cols[c])
    return im.resize((9 * px, 8 * px), Image.NEAREST)


def pixel_star(px=6, col=(255, 214, 60, 255)):
    pat = ["..X..", "..X..", "XXOXX", "..X..", "..X.."]
    im = Image.new("RGBA", (5, 5), (0, 0, 0, 0))
    for y, row in enumerate(pat):
        for x, c in enumerate(row):
            if c != ".":
                im.putpixel((x, y), (255, 255, 255, 255) if c == "O" else col)
    return im.resize((5 * px, 5 * px), Image.NEAREST)


def draw_pops(fr, spec, t):
    """hearts: [{start,end,x,y,px}] 뿅 하고 커졌다 돌아오며 살짝 둥실 / sparkles: [{start,x,y}] 0.7초 별 반짝"""
    for h in spec.get("hearts", []):
        if h["start"] <= t < h["end"]:
            a = (t - h["start"]) / 0.22
            sc = 1.0 if a >= 1 else max(0.05, 0.5 + 0.75 * a - 0.25 * a * a)
            im = pixel_heart(h.get("px", 12))
            if sc != 1.0:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.NEAREST)
            k = min(1.0, ease(a * 1.5), ease((h["end"] - t) / 0.2))
            yy = h["y"] - 14 * math.sin((t - h["start"]) * 3.0)
            paste(fr, im, h["x"] - im.width / 2, yy - im.height / 2, k, rise=0)
    for s in spec.get("sparkles", []):
        dt = t - s["start"]
        if 0 <= dt < 0.7:
            for j, (dx, dy, d0) in enumerate(((-170, -90, 0.0), (160, -120, 0.08), (-120, 110, 0.15), (190, 70, 0.05),
                                             (0, -190, 0.12), (40, 150, 0.2))):
                u = dt - d0
                if 0 <= u < 0.45:
                    px = max(2, int(round(7 * math.sin(math.pi * u / 0.45))))
                    im = pixel_star(px, (255, 214, 60, 255) if j % 2 == 0 else (255, 255, 255, 255))
                    paste(fr, im, s["x"] + dx * (0.85 + 0.3 * u) - im.width / 2, s["y"] + dy * (0.85 + 0.3 * u) - im.height / 2,
                          1.0, rise=0)


def stage_pill(text, size=32):
    """POV 릴스 단계 표시 (예: '1프레임 · 투구 준비'). 제목 아래 작은 반투명 알약."""
    f = font("Bold", size)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f)
    img = Image.new("RGBA", (int(tw + 48), int(size * 1.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), img.height // 2, fill=(16, 18, 30, 150))
    d.text((24, img.height / 2), text, font=f, fill=WHITE, anchor="lm")
    return img

def greet_line(text, size, maxw=940):
    """인사 문구 한 줄: 흰 글자 + 남색 테두리 + 부드러운 그림자, *강조* 는 노랑 (EP.27 새해 인사)."""
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1))); segs = rich_lines(text)[0]
    while True:
        f = font("Black", size); w = sum(tmp.textlength(p, font=f) for p, _ in segs)
        if w <= maxw: break
        size -= 1
    sw = max(5, int(size * 0.11)); pad = 40
    im = Image.new("RGBA", (int(w) + pad * 2, int(size * 1.3) + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (20, 16, 44, 0))
    for lay, off in ((sh, 6), (im, 0)):
        d = ImageDraw.Draw(lay); x = pad
        for p, hl in segs:
            c = (20, 16, 44, 150) if lay is sh else (255, 214, 60) if hl else WHITE
            d.text((x, pad + off), p, font=f, fill=c, stroke_width=sw, stroke_fill=(20, 16, 44, 150) if lay is sh else (32, 30, 58))
            x += d.textlength(p, font=f)
        if lay is sh: sh = sh.filter(ImageFilter.GaussianBlur(9))
    return Image.alpha_composite(sh, im)

def clean_line(text, weight, size, track=0.0, maxw=960, col=WHITE):
    """테두리 없는 깔끔한 흰 글자 + 부드러운 어두운 그림자 (볼링 인커전). (그림, 글자 상자)"""
    while True:
        f = font(weight, size); g = size * track; ws = [f.getlength(c) for c in text]; w = sum(ws) + g * (len(text) - 1)
        if w <= maxw: break
        size -= 2
    a, d = f.getmetrics(); p = 60; m = Image.new("L", (int(w) + 2 * p, a + d + 2 * p), 0); dr = ImageDraw.Draw(m); x = p
    for c, cw in zip(text, ws):
        dr.text((x, p), c, font=f, fill=255); x += cw + g
    im = Image.new("RGBA", m.size, (0, 0, 0, 0))
    for r in (16, 5):
        b = m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * 1.12))); im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", m.size, q) for q in (12, 8, 18)], b)))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", m.size, q) for q in col[:3]], m))); return im, m.getbbox()

def put_line(im, l, cx, top):
    """글자 가운데를 cx, 윗선을 top 에 맞춰 얹고 아랫선을 돌려준다"""
    l, b = l; im.alpha_composite(l, (max(0, int(cx - (b[0] + b[2]) / 2)), max(0, int(top - b[1])))); return top + b[3] - b[1]

def title_card(tt):
    """첫 화면 제목 (볼링 인커전): 작은 윗줄 + 큰 제목 + 영어 부제목. 흰색 Pretendard, 테두리·효과 없음 (2026-12-28 준서님: 밝지도 어둡지도 않은 글꼴)."""
    im = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); y = put_line(im, clean_line(tt["kicker"], "SemiBold", 48), W / 2, 60); y = put_line(im, clean_line(tt["title"], "Black", 204, maxw=960), W / 2, y + 30)
    put_line(im, clean_line(tt["sub"], "Bold", 58, .11, 880), W / 2, y + 36); return im

@lru_cache(64)
def countdown_im(n, label, en, big):
    """충돌까지 / IMPACT IN + 남은 초. big 0(제목 아래) → 1(제목이 사라진 뒤 크게)"""
    a, e, m = clean_line(label, "Bold", int(46 + 10 * big)), clean_line(en, "SemiBold", int(26 + 6 * big), .08), clean_line(str(n), "Black", int(132 + 58 * big), col=(255, 92, 72) if n <= 3 else WHITE)
    sz = lambda q: (q[1][2] - q[1][0], q[1][3] - q[1][1]); wl = max(sz(a)[0], sz(e)[0]); wn, hn = sz(m); g = 30; w = wl + g + wn; im = Image.new("RGBA", (int(w) + 120, int(hn) + 120), (0, 0, 0, 0)); h = sz(a)[1] + 16 + sz(e)[1]; my = 60 + hn / 2
    y = put_line(im, a, 60 + wl / 2, my - h / 2); put_line(im, e, 60 + wl / 2, y + 16); put_line(im, m, 60 + wl + g + wn / 2, 60); return im

def chip(text, size=46, bg=ORANGE, fg=WHITE):
    f = font("Bold", size)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f)
    img = Image.new("RGBA", (int(tw + 64), size + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=(size + 40) // 2, fill=bg + (245,))
    d.text((32, 14), text, font=f, fill=fg)
    return img

def paste(frame, im, x, y, k, rise=40):
    if k <= 0: return
    if k < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda a: int(a * k)))
    frame.alpha_composite(im, (int(x), int(y + (1 - k) * rise)))

def outline_text(d, xy, text, f, fill, stroke=8):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 12))

def make_bg():
    bg = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        c = tuple(int(a + (b - a) * k) for a, b in zip((226, 233, 244), (250, 250, 252)))
        d.line((0, y, W, y), fill=c + (255,))
    for j, y in enumerate((60, 150, 230)):
        d.rounded_rectangle((-40, y, W + 40, y + 22 - j * 5), radius=10, fill=(255, 255, 255, 255))
    return bg

BG = make_bg()

def rich_draw(d, xy, text, f, lh, base=(22, 22, 24)):
    x0, y = xy
    for segs in rich_lines(text):
        x = x0
        for p, hl in segs:
            d.text((x, y), p, font=f, fill=ORANGE if hl else base)
            x += d.textlength(p, font=f)
        y += lh
    return y

def gauges(fr, g, t, fade, y0=1060):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, x1 = 60, W - 130
    rows = g["rows"]; h = 110 + len(rows) * 104
    d.rounded_rectangle((x0, y0, x1, y0 + h), radius=36, fill=(255, 255, 255, 250))
    d.text((x0 + 44, y0 + 30), g["title"], font=font("Bold", 32), fill=(140, 140, 146))
    for n, r in enumerate(rows):
        y = y0 + 90 + n * 104
        k = ease((t - 0.3 - n * 0.35) / 0.8)
        d.text((x0 + 44, y + 10), r["label"], font=font("Bold", 44), fill=(22, 22, 24))
        bx0, bx1 = x0 + 290, x1 - 190
        d.rounded_rectangle((bx0, y + 20, bx1, y + 52), radius=16, fill=(236, 236, 232))
        v = r["from"] + (r["to"] - r["from"]) * k
        col = tuple(r.get("color", ORANGE))
        d.rounded_rectangle((bx0, y + 20, bx0 + int((bx1 - bx0) * v), y + 52), radius=16, fill=col)
        if k > 0.6:
            d.text((bx1 + 22, y + 8), r["tag"], font=font("Black", 44), fill=col)
    if g.get("note"):
        d.text((x0 + 44, y0 + h - 2), g["note"], font=font("Regular", 28), fill=(255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 24))
    paste(fr, lay, 0, 0, min(fade, ease(t / 0.3)), rise=0)

def summary_table(fr, tb, x0, x1, y, t):
    """정리 카드 안의 표. tb = {"head": ["", "오른손", "왼손"], "colors": [[r,g,b], ...], "rows": [[상황, 칸, 칸] 또는 [상황, 두 칸을 합친 글]]}"""
    cw = 190; w2 = (x1 - x0 - cw) / 2; rh = 138
    for n in range(-1, len(tb["rows"])):
        kk = ease((t - 0.7 - (n + 1) * 0.55) / 0.35)
        if kk <= 0: continue
        im = Image.new("RGBA", (W, rh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if n < 0:
            for j in (0, 1):
                a = x0 + cw + j * w2
                d.rounded_rectangle((a + 6, 0, a + w2 - 6, 74), radius=20, fill=tuple(tb["colors"][j]))
                d.text((a + w2 / 2, 36), tb["head"][j + 1], font=font("ExtraBold", 42), fill=WHITE, anchor="mm")
            paste(fr, im, 0, y, kk, rise=20); continue
        row = tb["rows"][n]
        d.line((x0, 0, x1, 0), fill=(230, 230, 228), width=3)
        d.text((x0, rh / 2), row[0], font=font("ExtraBold", 38), fill=(60, 62, 72), anchor="lm")
        cells = [(x0 + cw + w2, row[1])] if len(row) == 2 else [(x0 + cw + w2 * (j + 0.5), row[j + 1]) for j in (0, 1)]
        for cx, txt in cells:
            ls = txt.split("\n")
            for i, l in enumerate(ls):
                d.text((cx, rh / 2 + (i - (len(ls) - 1) / 2) * 52), l, font=font("Bold", 40), fill=(32, 34, 48), anchor="mm")
        paste(fr, im, 0, y + 92 + n * rh, kk, rise=20)

def summary_card(fr, sm, t):
    k = ease(t / 0.4)
    if k <= 0: return
    x0, x1, y0 = 60, W - 130, 360
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 + 8, y0 + 14, x1 + 8, 1500 + 14), radius=44, fill=(0, 0, 0, 40))
    d.rounded_rectangle((x0, y0, x1, 1500), radius=44, fill=(255, 255, 255, 255))
    px = x0 + 56; y = y0 + 54
    d.text((px, y), "BOWLING SCIENCE  ·  정리", font=font("Bold", 34), fill=ORANGE); y += 80
    d.text((px, y), sm.get("result_label", "결과"), font=font("Bold", 34), fill=(140, 140, 146)); y += 54
    y = rich_draw(d, (px, y), sm["result"], font("ExtraBold", 60), 80) + 36
    d.line((px, y, x1 - 56, y), fill=(230, 230, 228), width=4); y += 44
    d.text((px, y), sm.get("tips_label", "이렇게 해보세요"), font=font("Bold", 34), fill=(140, 140, 146)); y += 64
    paste(fr, lay, 0, (1 - k) * 60, k, rise=0)
    if sm.get("table"): summary_table(fr, sm["table"], px, x1 - 56, y, t)
    for n, tip in enumerate(sm.get("tips") or []):
        kk = ease((t - 1.6 - n * 0.8) / 0.4)
        if kk <= 0: continue
        tl = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
        td.ellipse((px, 4, px + 64, 68), fill=ORANGE)
        nf = font("Black", 36); td.text((px + 32 - td.textlength(str(n + 1), font=nf) / 2, 12), str(n + 1), font=nf, fill=WHITE)
        rich_draw(td, (px + 92, 0), tip, font("Bold", 48), 62)
        paste(fr, tl, 0, y + n * 120, kk, rise=30)
    if t > 1.0:
        sd = ImageDraw.Draw(fr)
        if sm.get("note"):
            sd.text((px, 1356), sm["note"], font=font("Regular", 28), fill=(150, 150, 156))
        sd.text((px, 1400), "출처  " + sm["source"], font=font("Regular", 28), fill=(150, 150, 156))

def render(spec, frames_dir, out):
    cap_fn = caption_stroke if spec.get("caption_style") == "stroke" else caption_box
    caps = [(c["start"], c["end"], cap_fn(c["text"], c["size"]) if c.get("size") else cap_fn(c["text"])) for c in spec["captions"]]
    chips = [(c["start"], c["end"], chip(c["text"]), c["y"]) for c in spec.get("chips", [])]
    cnt = spec.get("counter")
    subs = []
    for c in spec.get("subtitles") or []:
        if not isinstance(c, dict): continue
        im = subtitle(c["text"])
        subs.append((c["start"], c["end"], im, c.get("y") or sub_y(spec, c["start"], c["end"], im.height)))
    thoughts = [(c["start"], c["end"], thought(c["text"], kind=c.get("kind", "think"), tail=c.get("tail", "left"),
                                                px=c.get("px", 5)), c.get("x", W / 2), c.get("y", 1150))
                for c in spec.get("thoughts", [])]
    typed = {}                              # "type": 초당 글자 수 → 글자 수별 그림을 미리 만든다
    for j, c in enumerate(spec.get("thoughts", [])):
        if c.get("type"):
            typed[j] = (c["type"], [thought(c["text"], kind=c.get("kind", "think"), tail=c.get("tail", "left"), px=c.get("px", 5), vis=v)
                                    for v in range(len(c["text"].replace("*", "")) + 1)])
    stages = [(c["start"], c["end"], stage_pill(c["text"], c.get("size", 32))) for c in spec.get("stage", [])]
    greets = [(c["start"], greet_line(c["text"], c.get("size", 80)), c["y"]) for c in spec.get("greet", [])]   # 끝까지 남는 인사 문구
    ttl = spec.get("title"); ttl_im = title_card(ttl) if ttl else None; cd = spec.get("countdown")
    n = spec["frames"]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", AUDIO, "-shortest",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        fr = BG.copy()
        src = Path(f"{frames_dir}/{i:04d}.png")
        if not src.exists(): src = Path(f"{frames_dir}/{i-1:04d}.png")
        fr.alpha_composite(Image.open(src).convert("RGBA"))
        d = ImageDraw.Draw(fr)
        # 상단 라벨
        summ = spec.get("summary") or {"start": 1e9}
        for s, e, im in caps:
            if s <= t < e:
                k = min(ease((t - s) / 0.25), ease((e - t) / 0.2))
                paste(fr, im, (W - im.width) / 2, 270, k, rise=0)
        for s, im, y in greets:      # 천천히 떠오르며 또렷해짐
            if t >= s:
                k = min(1.0, (t - s) / 0.9); k = k * k * (3 - 2 * k)
                paste(fr, im, (W - im.width) / 2, y - 40, k, rise=26)
        for s, e, im in stages:
            if s <= t < e:
                k = min(ease((t - s) / 0.25), ease((e - t) / 0.2))
                paste(fr, im, (W - im.width) / 2, spec.get("stage_y", 390), k, rise=0)
        for j, (s, e, im, x, y) in enumerate(thoughts):
            if s <= t < e:
                if j in typed:
                    im = typed[j][1][max(0, min(len(typed[j][1]) - 1, int((t - s - 0.08) * typed[j][0]) + 1))]
                a = (t - s) / 0.18
                sc = 1.0 if a >= 1 else max(0.05, 0.6 + 0.55 * a - 0.15 * a * a)   # 뿅 (살짝 커졌다 돌아옴)
                k = min(1.0, ease(a * 1.5), ease((e - t) / 0.15))
                im2 = im if sc == 1.0 else im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.NEAREST)
                paste(fr, im2, x - im2.width / 2, y - im2.height / 2, k, rise=0)
        if ttl and ttl["start"] <= t < ttl["end"]:                # 첫 프레임부터 바로 보인다
            paste(fr, ttl_im, 0, 150, min(1.0, ease((ttl["end"] - t) / 0.2)), rise=0)
        if cd and cd["start"] <= t < cd["hit"]:
            big = ease((t - cd["move"]) / 0.3); left = max(1, math.ceil(cd["hit"] - t - 1e-6)); q = (cd["hit"] - t) % 1.0; bump = 1 + .16 * max(0, (q - .8) / .2) if t > .2 else 1
            im = countdown_im(left, cd["label"], cd["label_en"], big); im = im if bump == 1 else im.resize((int(im.width * bump), int(im.height * bump)))
            y = cd["y0"] + (cd["y1"] - cd["y0"]) * big; paste(fr, im, (W - im.width) / 2, y - (bump - 1) * 60, 1.0, rise=0)
        draw_pops(fr, spec, t)
        for a_, b_ in spec.get("black", []):                      # 까만 화면
            if a_ <= t < b_: fr.paste((0, 0, 0, 255), (0, 0, W, H))
        for a_, b_ in spec.get("flash_in", []):                   # 충돌: 하얗게 타오르다 까만 화면으로
            if a_ <= t < b_: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 220, int(255 * ((t - a_) / (b_ - a_)) ** 1.6))))
        for a_, dd in spec.get("flash", []):
            if a_ <= t < a_ + dd: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(235 * (1 - (t - a_) / dd)))))
        for s, e, im, y in chips:
            if s <= t < e:
                k = min(ease((t - s) / 0.3), ease((e - t) / 0.2))
                paste(fr, im, M, y, k)
        for lb in spec.get("labels", []):
            if lb["start"] <= t < lb["end"]:
                k = min(ease((t - lb["start"]) / 0.3), ease((lb["end"] - t) / 0.2))
                im = chip(lb["text"], 50, tuple(lb["color"]))
                paste(fr, im, lb["x"] - im.width / 2, lb["y"], k, rise=20)
        gs = spec.get("gauges")
        for g in (gs if isinstance(gs, list) else [gs] if gs else []):   # 하나(dict) 또는 여러 개(list)
            if g["start"] <= t < g["end"]:
                gauges(fr, g, t - g["start"], min(1, ease((g["end"] - t) / 0.2)), gauge_y(spec, g))
        if cnt and cnt["start"] <= t < cnt["end"]:
            k = ease((t - cnt["start"] - 0.3) / 1.6)
            v = cnt["from"] + (cnt["to"] - cnt["from"]) * k
            a = min(ease((t - cnt["start"]) / 0.3), ease((cnt["end"] - t) / 0.2))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            outline_text(ld, (M, 700), cnt["label"], font("Black", 54), WHITE, 7)
            num = f"{v:.0f}"
            nf = font("Black", 220)
            outline_text(ld, (M - 6, 760), num, nf, ORANGE, 10)
            outline_text(ld, (M + ld.textlength(num, font=nf) + 6, 880), cnt["unit"], font("Black", 90), ORANGE, 8)
            for j, line in enumerate(cnt["note"].split("\n")):
                outline_text(ld, (M, 1020 + j * 58), line, font("Bold", 40), WHITE, 6)
            paste(fr, lay, 0, 0, a, rise=0)
        if t >= summ["start"]:
            summary_card(fr, summ, t - summ["start"])
        if i == int(spec.get("cover_t", 1.5) * FPS):
            fr.convert("RGB").save(Path(out).with_name("cover.jpg"), quality=92)
        if t < summ["start"]:
            for s, e, im, sy in subs:
                if s <= t < e:
                    k = min(ease((t - s) / 0.1), ease((e - t) / 0.1))
                    paste(fr, im, (W - im.width) / 2, sy, k, rise=0)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    render(spec, sys.argv[2], sys.argv[3])
