"""EP.23 카드뉴스: 남녀 엘리트 볼러의 투구 자세는 어디가 달랐을까 (Chu, Zhang & Mau, 2002, ISBS)
등장인물: 사람 4인방 중 동호인(질문)·연구원(촬영·데이터)·코치(해석·할 일)
색: 브론즈 + 연하늘 마킹 (EP21 코발트 + 민트와 다르게). 남자 = 브론즈, 여자 = 스틸 블루
python scripts/cards/ep23.py posts/2026-12-24-EP23/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from ep12 import key_white
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep23/")
T = {"main": (140, 90, 20), "mark": (205, 231, 255), "accent": (205, 231, 255), "ink": (32, 28, 24),
     "bg": (252, 251, 249), "gray": (122, 118, 112), "line": (230, 222, 210), "soft": (247, 240, 228),
     "male": (140, 90, 20), "female": (58, 112, 168), "fsoft": (232, 241, 250), "same": (150, 146, 140)}
WHITE = (255, 255, 255)
MAXW = W - 120
def base():
    img = Image.new("RGB", (W, H), T["bg"]); return img, ImageDraw.Draw(img)


def footer(d):
    f = font("Medium", 22); t = "@enbowl_korea"
    d.text((W / 2 - d.textlength(t, font=f) / 2, H - 52), t, font=f, fill=(172, 178, 188))


def ctext(d, x, y, t, f, col):
    w = d.textlength(t, font=f)
    assert w <= MAXW, f"글자 넘침: {t} ({w:.0f}px)"
    d.text((x - w / 2, y), t, font=f, fill=col)


def rc(d, y, text, f, lh, col, hl=None, mark=None):
    for line in text.split("\n"):
        w = d.textlength(line.replace("*", ""), font=f)
        assert w <= MAXW, f"글자 넘침: {line} ({w:.0f}px)"
    return rich_center(d, y, text, f, lh, col, hl=hl, mark=mark)


def head(d, small, big):
    rc(d, 100, small, font("Medium", 44), 62, T["ink"])
    rc(d, 166, big, font("ExtraBold", 60), 84, T["main"], mark=T["mark"])


def note_box(d, y, text, h, f=None, fill=None):
    d.rounded_rectangle((90, y, W - 90, y + h), radius=26, fill=fill or T["soft"])
    rc(d, y + 28, text, f or font("SemiBold", 36), 54, T["ink"], hl=T["main"])


_art = {}


def art(name, h=None, w=None, box=None, blank=None):
    """blank: 자르기 전에 흰색으로 지울 영역(옆 인물 빼기)"""
    key = (name, box, blank)
    if key not in _art:
        im = Image.open(G + name + ".png").convert("RGB")
        if blank:
            ImageDraw.Draw(im).rectangle(blank, fill=WHITE)
        if box:
            im = im.crop(box)
        _art[key] = key_white(im)
    im = _art[key]
    if h and (not w or im.width * h / im.height <= w):
        return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def paste_c(img, im, cx, y):
    img.paste(im, (int(cx - im.width / 2), int(y)), im)


def say(d, x0, y0, text, f=None, fill=None, tail="left"):
    """말풍선 (x0, y0 = 왼쪽 위)"""
    f = f or font("SemiBold", 32)
    lines = text.split("\n")
    tw = max(d.textlength(l, font=f) for l in lines)
    x1 = x0 + tw + 56; y1 = y0 + 30 + 46 * len(lines)
    assert x1 <= W - 40, f"말풍선 넘침: {text}"
    fill = fill or T["mintsoft"]
    d.rounded_rectangle((x0, y0, x1, y1), radius=26, fill=fill)
    if tail == "left":
        d.polygon([(x0 + 2, y0 + 30), (x0 - 26, y0 + 50), (x0 + 2, y0 + 62)], fill=fill)
    else:
        d.polygon([(x1 - 2, y0 + 30), (x1 + 26, y0 + 50), (x1 - 2, y0 + 62)], fill=fill)
    for i, l in enumerate(lines):
        d.text((x0 + 28, y0 + 14 + i * 46), l, font=f, fill=T["ink"])
    return x1, y1



import math


def pair_tile(d, x, y, w, h, label, val, unit, col, fill):
    d.rounded_rectangle((x, y, x + w, y + h), radius=26, fill=fill)
    ctext(d, x + w / 2, y + 22, label, font("Bold", 32), col)
    fv = font("Black", 76); fu = font("Bold", 34)
    tw = d.textlength(val, font=fv) + 8 + d.textlength(unit, font=fu)
    x0 = x + w / 2 - tw / 2
    d.text((x0, y + 70), val, font=fv, fill=col)
    d.text((x0 + d.textlength(val, font=fv) + 8, y + 112), unit, font=fu, fill=col)


def chip(d, cx, y, t, col, fill):
    f = font("Bold", 30); w = d.textlength(t, font=f) + 56
    d.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + 56), radius=28, fill=fill)
    ctext(d, cx, y + 10, t, f, col)


# 1. 표지
def s_cover():
    im = Image.open(G + "01_cover.png").convert("RGBA")
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    top = 170; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.6) / (H * 0.4)) ** 0.9 * 0.96))
    shade = Image.new("RGBA", (W, H), (48, 32, 12, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, 70, "BOWLING SCIENCE  EP.23", font("Bold", 30), T["main"])
    ctext(d, W / 2, H - 352, "@enbowl_korea", font("Medium", 26), (240, 232, 220))
    f = font("ExtraBold", 68); y = H - 300
    for line in ["남녀 엘리트 볼러, 투구 자세는", "*어디가* 달랐을까요?"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(40, 26, 8))
            x += d.textlength(p, font=f)
        y += 90
    ctext(d, W / 2, y + 22, "엘리트 볼러 12명 옆모습 영상 분석 (ISBS 2002)", font("Medium", 32), (246, 238, 226))
    return img.convert("RGB")


# 2. 질문
def s_question():
    img, d = base()
    rc(d, 100, "남자 볼러와 여자 볼러의 투구 자세가\n달라 보이는 경우가 있어요", font("SemiBold", 44), 64, T["ink"])
    pic = art("02_amateur_think", h=560)
    paste_c(img, pic, W / 2, 260)
    yb = 260 + pic.height + 40
    bw = 420
    for cx, t, col, fill in ((W * 0.27, "같은 곳은?", T["male"], T["soft"]), (W * 0.73, "다른 곳은?", T["female"], T["fsoft"])):
        d.rounded_rectangle((cx - bw / 2, yb, cx + bw / 2, yb + 120), radius=30, fill=fill, outline=col, width=3)
        ctext(d, cx, yb + 32, t, font("Bold", 44), col)
    d.ellipse((W / 2 - 44, yb + 16, W / 2 + 44, yb + 104), fill=T["ink"])
    ctext(d, W / 2, yb + 35, "VS", font("Black", 38), WHITE)
    rc(d, yb + 170, "잘 치는 볼러의 폼,\n*어디까지* 따라 해야 할까요?", font("Bold", 42), 64, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 연구 방법
def s_method():
    img, d = base()
    head(d, "홍콩스포츠연구소 연구진은", "투구를 *옆에서* 찍었어요")
    pic = art("03_researcher_camera", w=880, h=440)
    paste_c(img, pic, W / 2, 300)
    y = 300 + pic.height + 34
    stats = [("12명", "엘리트 볼러\n남자 7 · 여자 5"), ("3구씩", "1명당\n투구 수"), ("초당 50장", "옆 약 10m에서\n카메라 1대")]
    bw = 300; g = 15; x0 = (W - (bw * 3 + g * 2)) / 2
    for i, (a, b) in enumerate(stats):
        x = x0 + i * (bw + g)
        d.rounded_rectangle((x, y, x + bw, y + 190), radius=24, fill=T["soft"])
        ctext(d, x + bw / 2, y + 20, a, font("Black", 46), T["main"])
        for k, ln in enumerate(b.split("\n")):
            ctext(d, x + bw / 2, y + 92 + k * 40, ln, font("SemiBold", 27), T["ink"])
    y += 222
    rc(d, y, "마지막 세 걸음부터 공을 놓는 순간까지\n손목·어깨·엉덩이·발끝 위치로 *8가지*를 쟀어요", font("SemiBold", 34), 54, T["ink"], mark=T["mark"])
    footer(d); return img


# 4. 결과 1: 같았던 것
def s_same():
    img, d = base()
    head(d, "남녀가 같았던 것", "*백스윙 높이*와 *팔 스윙 속도*")
    rows = [("백스윙 때 손목의 가장 높은 위치", ("1.44", "1.46"), "m"),
            ("팔을 휘두르는 속도 (초당 도는 각도)", ("617", "601"), "도/초")]
    y = 320
    for t, (m, f), u in rows:
        ctext(d, W / 2, y, t, font("Bold", 36), T["ink"])
        y += 66
        pair_tile(d, 90, y, 430, 220, "남자", m, u, T["male"], T["soft"])
        pair_tile(d, W - 90 - 430, y, 430, 220, "여자", f, u, T["female"], T["fsoft"])
        y += 220 + 22
        chip(d, W / 2, y, "차이 없음", T["gray"], (238, 236, 232))
        y += 110
    rc(d, y + 10, "남녀 모두 *비슷한 높이*에서\n*비슷한 빠르기*로 팔을 휘둘렀어요", font("SemiBold", 38), 58, T["ink"], mark=T["mark"])
    footer(d); return img


def shoe(d, x_toe, y, col):
    """옆에서 본 신발 (발끝이 오른쪽, 발끝 x = x_toe)"""
    d.rounded_rectangle((x_toe - 150, y - 46, x_toe, y), radius=22, fill=col)
    d.rectangle((x_toe - 150, y - 12, x_toe - 4, y), fill=tuple(max(0, c - 40) for c in col))


# 5. 결과 2: 파울라인 거리
def s_foul():
    img, d = base()
    head(d, "앞발 끝과 파울라인 사이 거리", "남자가 *약 20cm* 더 뒤였어요")
    fx = 860  # 파울라인 x
    scale = 1500  # px per m
    rows = [("남자", 0.348, "0.35 m", T["male"], T["soft"]), ("여자", 0.155, "0.16 m", T["female"], T["fsoft"])]
    y = 380
    for name, v, lab, col, fill in rows:
        d.rounded_rectangle((70, y - 20, W - 70, y + 200), radius=26, fill=fill)
        d.text((100, y), name, font=font("Bold", 36), fill=col)
        fy = y + 150
        d.line((100, fy, W - 100, fy), fill=T["line"], width=4)
        d.rectangle((fx - 4, fy - 120, fx + 4, fy + 20), fill=(200, 48, 48))
        xt = fx - v * scale
        shoe(d, xt, fy, col)
        # 치수선
        yy = fy - 80
        d.line((xt, yy, fx - 6, yy), fill=T["ink"], width=3)
        for xx in (xt, fx - 6): d.line((xx, yy - 12, xx, yy + 12), fill=T["ink"], width=3)
        f = font("Black", 40); t = lab
        tw = d.textlength(t, font=f)
        tx = (xt + fx) / 2 - tw / 2
        if tw > fx - xt - 10: tx = fx + 24
        d.text((tx, yy - 56 if tx < fx else yy - 26), t, font=f, fill=col)
        y += 270
    ctext(d, fx, y - 40, "파울라인", font("Bold", 28), (200, 48, 48))
    note_box(d, y + 20, "엘리트 선수끼리도 남녀 평균이\n*약 20cm* 달랐어요", 170, font("Bold", 38))
    rc(d, y + 220, "남자 0.348 m · 여자 0.155 m (통계적으로 유의한 차이)", font("Medium", 28), 42, T["gray"])
    footer(d); return img


def arm(d, cx, cy, ang, col, L=300):
    """어깨(cx,cy)에서 아래 앞쪽(오른쪽)으로 뻗은 팔, 수평선과 ang 도"""
    r = math.radians(ang)
    wx, wy = cx + L * math.cos(r), cy + L * math.sin(r)
    d.line((cx - 40, cy, cx + L + 20, cy), fill=T["gray"], width=3)
    for k in range(0, int(L + 60), 24):
        d.line((cx - 40 + k, cy, cx - 40 + k + 12, cy), fill=T["bg"], width=3)
    d.line((cx, cy, wx, wy), fill=col, width=14)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=T["ink"])
    d.ellipse((wx - 34, wy - 34, wx + 34, wy + 34), fill=col)
    # 각 호
    R = 110
    d.arc((cx - R, cy - R, cx + R, cy + R), 0, ang, fill=T["ink"], width=5)
    return wx, wy


# 6. 결과 3: 팔 각도
def s_arm():
    img, d = base()
    head(d, "공을 놓을 때 팔 각도", "남자 팔이 *수평에 더 가까웠어요*")
    y0 = 360
    for i, (name, ang, col, fill) in enumerate((("남자", 52.9, T["male"], T["soft"]), ("여자", 60.7, T["female"], T["fsoft"]))):
        x = 70 + i * 480
        d.rounded_rectangle((x, y0, x + 460, y0 + 560), radius=28, fill=fill)
        ctext(d, x + 230, y0 + 24, name, font("Bold", 38), col)
        arm(d, x + 110, y0 + 160, ang, col)
        ctext(d, x + 230, y0 + 450, f"{ang}도", font("Black", 72), col)
    rc(d, y0 + 600, "어깨와 손목을 이은 선이 *수평선*과 이루는 각도예요.\n각도가 작을수록 팔이 수평에 가까워요.", font("SemiBold", 32), 50, T["ink"], mark=T["mark"])
    rc(d, y0 + 730, "그림은 이해를 돕는 도식이에요 (통계적으로 유의한 차이)", font("Medium", 27), 40, T["gray"])
    footer(d); return img


# 7. 그대로였던 것
def s_rest():
    img, d = base()
    head(d, "나머지 세 가지도", "남녀 *차이가 없었어요*")
    rows = [("공을 놓을 때 앞뒤 발 간격", "1.16 m", "1.10 m"),
            ("백스윙 때 어깨를 뒤로 젖힌 각도", "91.8도", "98.8도"),
            ("어깨가 움직인 범위", "156.1도", "150.2도")]
    y = 340
    cols = (W * 0.62, W * 0.84)
    ctext(d, cols[0], y, "남자", font("Bold", 32), T["male"]); ctext(d, cols[1], y, "여자", font("Bold", 32), T["female"])
    y += 64
    for t, m, f in rows:
        d.rounded_rectangle((70, y, W - 70, y + 130), radius=24, fill=WHITE, outline=T["line"], width=3)
        tl = t if d.textlength(t, font=font("SemiBold", 31)) < 520 else None
        lines = [t] if tl else [t[:t.index(" ", 8)], t[t.index(" ", 8) + 1:]]
        for k, ln in enumerate(lines):
            f31 = font("SemiBold", 31); assert d.textlength(ln, font=f31) < 520, ln
            d.text((100, y + 65 - 22 * len(lines) + k * 44), ln, font=f31, fill=T["ink"])
        ctext(d, cols[0], y + 40, m, font("Black", 42), T["male"])
        ctext(d, cols[1], y + 40, f, font("Black", 42), T["female"])
        y += 154
    note_box(d, y + 20, "발 간격 *약 1.1 m*, 어깨 각도도\n남녀가 비슷했어요", 170, font("Bold", 38))
    rc(d, y + 230, "8가지 중 차이가 난 건 파울라인 거리, 팔 각도,\n엉덩이·어깨·손목 각도 세 가지예요", font("Medium", 28), 44, T["gray"])
    footer(d); return img


# 8. 왜?
def s_why():
    img, d = base()
    head(d, "연구진의 해석", "왜 *달랐을까요?*")
    coach = art("04_coach_explain", h=460)
    paste_c(img, coach, W * 0.22, 300)
    say(d, 400, 330, "남자 볼러는 몸과 볼의\n운동량이 커서, 멈추고\n공을 놓을 공간이\n더 필요했다고 봤어요", font("SemiBold", 33), fill=T["soft"])
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2; y = 810
    for i, (h, t, col) in enumerate((("파울라인 거리", "운동량이 커서\n멈출 여유가 필요", T["male"]),
                                     ("팔 각도", "근력 차이, 여자는\n가벼운 볼로 메움", T["female"]))):
        x = xs + i * (bw + gap)
        d.rounded_rectangle((x, y, x + bw, y + 230), radius=26, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, y, x + bw, y + 16), radius=8, fill=col)
        ctext(d, x + bw / 2, y + 40, h, font("Bold", 38), col)
        yy = y + 112
        for ln in t.split("\n"):
            f = font("SemiBold", 32); assert d.textlength(ln, font=f) < bw - 30, ln
            ctext(d, x + bw / 2, yy, ln, f, T["ink"]); yy += 48
    rc(d, 1090, "운동량은 움직이는 무게와 속도를 곱한 값이에요.\n볼 무게와 근력은 *재지 않아서* 연구진의 해석이에요.", font("SemiBold", 31), 48, T["ink"], mark=T["mark"])
    footer(d); return img


# 9. 할 일
def s_todo():
    img, d = base()
    rc(d, 90, "파울라인 거리를\n다른 볼러에게 맞출 필요는 없어요", font("SemiBold", 44), 64, T["ink"])
    pic = art("05_film_slide", w=820, h=400)
    paste_c(img, pic, W / 2, 250)
    y = 250 + pic.height + 30
    d.rounded_rectangle((90, y, W - 90, y + 130), radius=28, fill=T["main"])
    rc(d, y + 32, "옆에서 영상을 찍어 *투구마다 일정한지*", font("ExtraBold", 42), 64, WHITE, hl=T["mark"])
    y += 160
    items = ["앞발 끝과 파울라인 사이 거리", "공을 놓을 때 팔 각도", "마지막 걸음과 팔이 내려오는 박자"]
    for k, t in enumerate(items):
        d.rounded_rectangle((120, y, W - 120, y + 84), radius=22, fill=T["soft"])
        d.ellipse((146, y + 18, 194, y + 66), fill=T["main"])
        ctext(d, 170, y + 22, str(k + 1), font("Black", 32), WHITE)
        d.text((222, y + 20), t, font=font("Bold", 36), fill=T["ink"])
        y += 100
    rc(d, y + 10, "연구진은 발걸음을 스윙 박자에 맞추면\n타이밍과 균형이 좋아진다고 봤어요", font("Medium", 30), 46, T["gray"])
    footer(d); return img


# 10. 정리
def s_summary():
    img, d = base()
    rc(d, 70, "BOWLING SCIENCE · 정리", font("Bold", 30), 44, T["gray"])

    def sec(y, title, lines, fill):
        d.rounded_rectangle((70, y, W - 70, y + 58 + 50 * len(lines)), radius=24, fill=fill)
        d.text((104, y + 18), title, font=font("Bold", 32), fill=T["main"] if fill != T["main"] else T["mark"])
        for i, t in enumerate(lines):
            f = font("SemiBold", 31); assert d.textlength(t, font=f) < W - 140 - 260, t
            d.text((300, y + 18 + i * 50), t, font=f, fill=WHITE if fill == T["main"] else T["ink"])
        return y + 58 + 50 * len(lines) + 22
    y = 140
    y = sec(y, "결과", ["백스윙 높이·팔 스윙 속도 같음", "파울라인 거리 0.35 vs 0.16 m", "팔 각도 52.9 vs 60.7도"], T["soft"])
    y = sec(y, "연구 시사점", ["옆에서 영상을 찍어 파울라인", "거리·팔 각도가 일정한지 확인"], T["main"])
    y = sec(y, "한계", ["12명, 1명당 3구", "카메라 1대 2차원 분석", "볼 속도·회전·무게·근력 안 잼"], T["soft"])
    hh = 1290 - y - 10
    pic = art("01_cover", h=hh, box=(120, 360, 960, 1240))
    paste_c(img, pic, W / 2, y)
    f = font("Regular", 22)
    ctext(d, W / 2, H - 52, "출처: Chu, Zhang & Mau (2002). Tenpin bowling technique on elite players. ISBS, 123-125", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_method, s_same, s_foul, s_arm, s_rest, s_why, s_todo, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep23"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep23_sheet.jpg"), quality=90)
