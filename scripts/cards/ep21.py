"""EP.21 카드뉴스: 핀에 줄이 달리면 스트라이크가 줄어들까 (USBC 스트링 핀세터 연구 2020·2023)
등장인물: 사람 4인방 중 연구원(데이터)·프로(진입각 시범) + 핀 캐릭터(줄 달린 핀, 맞는 입장 해설)
색: 코발트 + 민트 마킹 (EP18 브릭 + 라일락과 다르게)
python scripts/cards/ep21.py posts/2026-12-22-EP21/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from ep12 import key_white
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep21/")
T = {"main": (30, 78, 140), "mark": (191, 240, 212), "accent": (191, 240, 212), "ink": (24, 28, 38),
     "bg": (251, 251, 252), "gray": (116, 122, 134), "line": (220, 228, 238), "soft": (236, 242, 250),
     "free": (150, 160, 176), "mint": (36, 150, 108), "mintsoft": (232, 248, 240)}
WHITE = (255, 255, 255)
MAXW = W - 120
ANG = list(range(11))
FREE = [36.3, 39.1, 41.4, 48.4, 53.3, 57.2, 58.8, 60.2, 58.8, 51.1, 39.3]
STR = [24.8, 27.1, 32.7, 38.0, 44.1, 50.0, 54.4, 55.7, 51.8, 49.0, 40.7]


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


# 1. 표지
def s_cover():
    im = Image.open(G + "01_cover.png").convert("RGBA")
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    top = 150; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.6) / (H * 0.4)) ** 0.9 * 0.96))
    shade = Image.new("RGBA", (W, H), (14, 34, 66, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, 70, "BOWLING SCIENCE  EP.21", font("Bold", 30), T["main"])
    ctext(d, W / 2, H - 352, "@enbowl_korea", font("Medium", 26), (226, 234, 246))
    f = font("ExtraBold", 70); y = H - 300
    for line in ["핀에 *줄*이 달리면", "스트라이크가 줄어들까요?"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(10, 26, 52))
            x += d.textlength(p, font=f)
        y += 90
    ctext(d, W / 2, y + 22, "USBC 핀세터 실험 45,540구 (2020~2023)", font("Medium", 32), (232, 238, 248))
    return img.convert("RGB")


# 2. 질문: 프리폴 vs 스트링
def s_question():
    img, d = base()
    rc(d, 100, "핀 머리마다 줄이 달린 레인에서\n치는 경우가 있어요", font("SemiBold", 46), 66, T["ink"])
    pic = art("02_free_vs_string", w=900, h=560)
    paste_c(img, pic, W / 2, 270)
    yb = 270 + pic.height + 30
    bw = 420
    for cx, t, sub, col, fill in ((W * 0.27, "프리폴 핀세터", "줄 없이 핀을 집어 세워요", T["free"], (242, 244, 247)),
                                  (W * 0.73, "스트링 핀세터", "줄로 핀을 끌어올려요", T["main"], T["soft"])):
        d.rounded_rectangle((cx - bw / 2, yb, cx + bw / 2, yb + 150), radius=30, fill=fill, outline=col, width=3)
        ctext(d, cx, yb + 26, t, font("Bold", 38), col if col != T["free"] else T["gray"])
        ctext(d, cx, yb + 88, sub, font("Medium", 29), T["ink"])
    d.ellipse((W / 2 - 44, yb + 31, W / 2 + 44, yb + 119), fill=T["ink"])
    ctext(d, W / 2, yb + 50, "VS", font("Black", 38), WHITE)
    rc(d, yb + 200, "같은 볼을 같은 자리에 넣으면\n*스트라이크 비율*도 같을까요?", font("Bold", 42), 64, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 연구 방법
def s_method():
    img, d = base()
    head(d, "미국볼링협회(USBC)는", "*기계*로 볼을 굴려 비교했어요")
    pic = art("03_researcher_ramp", w=860, h=470)
    paste_c(img, pic, W / 2, 290)
    y = 290 + pic.height + 30
    stats = [("0~10도", "진입각 1도씩"), ("0~5.5인치", "헤드핀에서 벗어난 거리"), ("10구씩", "자리마다")]
    bw = 300; g = 15; x0 = (W - (bw * 3 + g * 2)) / 2
    for i, (a, b) in enumerate(stats):
        x = x0 + i * (bw + g)
        d.rounded_rectangle((x, y, x + bw, y + 140), radius=24, fill=T["soft"])
        ctext(d, x + bw / 2, y + 20, a, font("Black", 44), T["main"])
        f = font("SemiBold", 25); ctext(d, x + bw / 2, y + 88, b, f, T["ink"])
    y += 170
    note_box(d, y, "프리폴 *30,360구* · 스트링 *15,180구*", 110, font("Bold", 40))
    rc(d, y + 140, "진입각은 볼이 핀에 들어가는 각도예요.\n볼은 일반 볼러 수준(시속 약 17마일, 분당 약 250회전)으로 설계했어요.",
       font("Medium", 29), 46, T["gray"])
    footer(d); return img


# 4. 결과 1: 전체 스트라이크 비율
def s_result():
    img, d = base()
    head(d, "모든 각도를 합친 스트라이크 비율", "*스트링*이 더 낮았어요")
    cy = 330; bw = 360; g = 80; x0 = (W - bw * 2 - g) / 2
    chart_h = 520; vmax = 60
    base_y = cy + chart_h + 60
    for i, (name, v, col) in enumerate((("프리폴", 49.4, T["free"]), ("스트링", 42.6, T["main"]))):
        x = x0 + i * (bw + g)
        h = chart_h * v / vmax
        d.rounded_rectangle((x + 40, base_y - h, x + bw - 40, base_y), radius=18, fill=col)
        ctext(d, x + bw / 2, base_y - h - 104, f"{v}%", font("Black", 84), col if i else T["gray"])
        ctext(d, x + bw / 2, base_y + 18, name, font("Bold", 40), T["ink"])
    d.line((x0, base_y, x0 + bw * 2 + g, base_y), fill=T["line"], width=4)
    note_box(d, base_y + 100, "100구를 던지면 스트라이크가\n*약 7개* 덜 나온 셈이에요", 170, font("Bold", 40))
    rc(d, base_y + 300, "스트링 6,462구 / 15,180구 · 프리폴 15,011구 / 30,360구", font("Medium", 28), 42, T["gray"])
    footer(d); return img


# 5. 결과 2: 진입각별
def s_angle():
    img, d = base()
    head(d, "차이는 진입각이 작을수록", "*더 컸어요*")
    lx, rx, ty, by = 170, W - 90, 340, 820
    lo, hi = 20, 65
    def py(v): return by - (by - ty) * (v - lo) / (hi - lo)
    def px(a): return lx + (rx - lx) * a / 10
    # 동호인·프로 구간 띠
    for a0, a1, t, col in ((3, 4, "리그 볼러 3~4도", (255, 241, 214)), (5, 7, "엘리트 프로 5~7도", T["mintsoft"])):
        d.rectangle((px(a0) - 18, ty - 10, px(a1) + 18, by), fill=col)
        ctext(d, (px(a0) + px(a1)) / 2, ty - 48, t, font("Bold", 24), T["ink"])
    for v in (20, 30, 40, 50, 60):
        d.line((lx, py(v), rx, py(v)), fill=T["line"], width=2)
        d.text((lx - 74, py(v) - 16), f"{v}%", font=font("Medium", 26), fill=T["gray"])
    for a in ANG:
        ctext(d, px(a), by + 16, str(a), font("SemiBold", 28), T["ink"])
    ctext(d, (lx + rx) / 2, by + 60, "진입각 (도)", font("Medium", 28), T["gray"])
    for vals, col in ((FREE, T["free"]), (STR, T["main"])):
        pts = [(px(a), py(v)) for a, v in zip(ANG, vals)]
        d.line(pts, fill=col, width=7, joint="curve")
        for x, y in pts: d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col)
    # 범례
    for i, (t, col) in enumerate((("프리폴", T["free"]), ("스트링", T["main"]))):
        x = lx + 20 + i * 200; y = py(62)
        d.rounded_rectangle((x, y + 10, x + 44, y + 24), radius=6, fill=col)
        d.text((x + 56, y - 2), t, font=font("Bold", 28), fill=T["ink"])
    rows = [("0도", "36.3%", "24.8%", "-11.5"), ("3도", "48.4%", "38.0%", "-10.4"), ("6도", "58.8%", "54.4%", "-4.3"), ("10도", "39.3%", "40.7%", "+1.3")]
    y = 940
    hdr = font("SemiBold", 26)
    cols = [200, 430, 660, 880]
    for x, t in zip(cols, ("진입각", "프리폴", "스트링", "차이(%p)")):
        ctext(d, x, y, t, hdr, T["gray"])
    y += 44
    for k, r in enumerate(rows):
        if k % 2 == 0: d.rounded_rectangle((110, y - 6, W - 110, y + 50), radius=14, fill=T["soft"])
        for j, (x, t) in enumerate(zip(cols, r)):
            col = T["main"] if j == 2 else T["ink"]
            ctext(d, x, y, t, font("Bold", 32), col)
        y += 58
    footer(d); return img


# 6. 내 진입각은?
def s_mine():
    img, d = base()
    head(d, "USBC가 본 리그 볼러의 진입각은", "*3~4도*쯤이에요")
    pro = art("04_pro_release", h=500, box=(0, 450, 650, 1150), blank=(562, 0, 1024, 968))
    paste_c(img, pro, W * 0.24, 330)
    tiles = [("3도", "48.4 → 38.0%"), ("4도", "53.3 → 44.1%")]
    y = 340
    for a, b in tiles:
        d.rounded_rectangle((560, y, W - 90, y + 200), radius=26, fill=T["soft"])
        ctext(d, (560 + W - 90) / 2, y + 24, a, font("Black", 64), T["main"])
        ctext(d, (560 + W - 90) / 2, y + 120, b, font("Bold", 38), T["ink"])
        y += 230
    ctext(d, (560 + W - 90) / 2, y - 6, "프리폴 → 스트링", font("Medium", 26), T["gray"])
    note_box(d, 900, "엘리트 프로(5~7도)보다\n*동호인이 자주 던지는 각도*에서 차이가 더 컸어요.", 170, font("SemiBold", 36))
    rc(d, 1110, "에버리지 180~200 리그 볼러 3~4도, 엘리트 프로 5~7도는\nUSBC 보고서가 든 기준이에요.", font("Medium", 28), 44, T["gray"])
    footer(d); return img


# 7. 왜?
def s_why():
    img, d = base()
    head(d, "USBC의 설명", "줄이 *핀의 움직임*을 죽여요")
    pin = art("05_pin_tangled", h=380, box=(380, 560, 690, 990))
    paste_c(img, pin, W * 0.24, 330)
    say(d, 400, 360, "쓰러지긴 하는데요,\n줄 때문에 데크 위에서\n돌거나 굴러가질 못해요", font("SemiBold", 34))
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2; y = 760
    for i, (h, t, col) in enumerate((("얇게 맞은 공", "튀는 핀이 적어\n스트라이크가 줄었어요", T["main"]),
                                     ("10도로 깊숙이", "엉킨 줄이 오히려\n스트라이크를 도왔어요", T["mint"]))):
        x = xs + i * (bw + gap)
        d.rounded_rectangle((x, y, x + bw, y + 250), radius=26, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, y, x + bw, y + 16), radius=8, fill=col)
        ctext(d, x + bw / 2, y + 44, h, font("Bold", 38), col)
        yy = y + 120
        for ln in t.split("\n"):
            f = font("SemiBold", 32); assert d.textlength(ln, font=f) < bw - 30, ln
            ctext(d, x + bw / 2, yy, ln, f, T["ink"]); yy += 48
    rc(d, 1070, "포켓에 얇게 맞으면 핀끼리 부딪혀 쓰러지는 일이\n*줄 때문에 덜 일어난다*는 설명이에요.", font("SemiBold", 34), 52, T["ink"], mark=T["mark"])
    footer(d); return img


# 8. 그 뒤
def s_after():
    img, d = base()
    head(d, "실험 뒤 USBC는", "*규격*을 만들고 *점수*를 확인했어요")
    rows = [("2020.12", "초기 결과", "스트라이크 49.4% vs 42.6%"),
            ("2023.4", "최종 규격", "줄 길이 최소 54인치(약 137cm)\n실험실 기준 스트라이크 7.1% 낮음"),
            ("2023.8.1", "따로 공인", "프리폴과 구분한 경기로 공인"),
            ("2023.11", "점수 확인", "두 기계 점수에 의미 있는 차이 없음\n에버리지 그대로, 대회에서도 똑같이")]
    x_line = 230; y = 330
    d.line((x_line, y + 20, x_line, 1150), fill=T["line"], width=6)
    for i, (dt, t, desc) in enumerate(rows):
        last = i == len(rows) - 1
        col = T["mint"] if last else T["main"]
        d.ellipse((x_line - 16, y + 8, x_line + 16, y + 40), fill=col)
        f = font("Bold", 30); d.text((x_line - 40 - d.textlength(dt, font=f), y + 6), dt, font=f, fill=T["gray"])
        n = desc.count("\n") + 1
        hgt = 80 + 46 * n
        d.rounded_rectangle((x_line + 40, y - 6, W - 80, y - 6 + hgt), radius=22, fill=T["mintsoft"] if last else T["soft"])
        d.text((x_line + 70, y + 8), t, font=font("ExtraBold", 36), fill=col)
        for k, ln in enumerate(desc.split("\n")):
            f2 = font("SemiBold", 30); assert d.textlength(ln, font=f2) < W - 80 - x_line - 100, ln
            d.text((x_line + 70, y + 62 + k * 46), ln, font=f2, fill=T["ink"])
        y += hgt + 34
    rc(d, 1180, "점수 확인은 USBC 발표(FAQ) 기준이에요. 미국 USBC 결정이라\n국내 대회 규정과는 별개예요.", font("Medium", 27), 42, T["gray"])
    footer(d); return img


# 9. 할 일
def s_todo():
    img, d = base()
    rc(d, 90, "줄 달린 레인에서 얇게 맞은 공에\n핀이 자주 남는다면", font("SemiBold", 44), 64, T["ink"])
    duo = art("06_duo", w=700, h=500)
    paste_c(img, duo, W / 2, 250)
    y = 250 + duo.height + 30
    d.rounded_rectangle((90, y, W - 90, y + 200), radius=28, fill=T["main"])
    rc(d, y + 34, "볼을 바꾸기 전에\n*포켓에 들어가는 자리와 각도*부터", font("ExtraBold", 44), 66, WHITE, hl=T["mark"])
    y += 240
    rc(d, y, "실험에서는 진입각이 작을수록 차이가 컸고\n*6도*를 넘기면 좁혀졌어요.", font("SemiBold", 36), 56, T["ink"], mark=T["mark"])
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
    y = sec(y, "결과", ["기계 실험 스트라이크 49.4 → 42.6%", "진입각이 작을수록 차이가 큼", "실제 점수는 차이 없음(USBC)"], T["soft"])
    y = sec(y, "연구 시사점", ["얇게 맞아 남는 핀이 많다면", "포켓 자리와 각도부터 확인"], T["main"])
    y = sec(y, "한계", ["한 레인, 경사로 장치 실험", "속도·오일·기계 브랜드 비교 없음", "실제 점수 분석의 숫자는 미확인", "미국 USBC 결정"], T["soft"])
    hh = 1290 - y - 10
    pic = art("06_duo", h=hh)
    paste_c(img, pic, W / 2, y)
    f = font("Regular", 22)
    ctext(d, W / 2, H - 52, "출처: USBC (2020, 2023). String Pinsetter Research Report · FAQ (2023.11.9)", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_method, s_result, s_angle, s_mine, s_why, s_after, s_todo, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep21"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep21_sheet.jpg"), quality=90)
