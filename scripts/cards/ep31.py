"""EP.31 카드뉴스: 떨리는 프레임 앞 40초 제자리 뛰기 (Hine & Takano, 2020, Front Psychol 11:550682)
등장인물: 사람 4인방 중 동호인(긴장·시범)·코치(설명·할 일) + 말하는 심장 캐릭터(심박수가 오르내리는 입장)
색: 라즈베리 + 라임 마킹 (EP28 포레스트 그린 + 피치와 다르게)
python scripts/cards/ep31.py posts/2027-01-05-EP31/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from ep12 import key_white
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep31/")
T = {"main": (176, 46, 100), "mark": (226, 244, 150), "accent": (226, 244, 150), "ink": (34, 28, 32),
     "bg": (252, 251, 252), "gray": (122, 116, 120), "line": (232, 222, 228), "soft": (250, 236, 243),
     "base": (150, 148, 152), "basesoft": (241, 240, 242)}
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




def num_rows(d, y, items, col, fill, f=None, h=92, x0=110):
    f = f or font("Bold", 36)
    for k, t in enumerate(items):
        assert d.textlength(t, font=f) < W - 2 * x0 - 120, t
        d.rounded_rectangle((x0, y, W - x0, y + h - 14), radius=22, fill=fill)
        cy = y + (h - 14) / 2
        d.ellipse((x0 + 26, cy - 24, x0 + 74, cy + 24), fill=col)
        ctext(d, x0 + 50, cy - 20, str(k + 1), font("Black", 32), WHITE)
        d.text((x0 + 102, cy - 23), t, font=f, fill=T["ink"])
        y += h
    return y


# 1. 표지
def s_cover():
    im = Image.open(G + "01_cover.png").convert("RGBA")
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    top = 250; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.6) / (H * 0.4)) ** 0.9 * 0.96))
    shade = Image.new("RGBA", (W, H), (70, 16, 40, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, 70, "BOWLING SCIENCE  EP.31", font("Bold", 30), T["main"])
    f = font("ExtraBold", 68); y = H - 300
    for line in ["긴장될 때 40초 제자리 뛰기,", "점수를 *지켜 줄까요*?"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(60, 12, 34))
            x += d.textlength(p, font=f)
        y += 90
    ctext(d, W / 2, y + 22, "볼러 20명 · 압박 실험 · 심박수 측정", font("Medium", 32), (250, 234, 242))
    return img.convert("RGB")


# 2. 장면
def s_question():
    img, d = base()
    rc(d, 100, "중요한 프레임만 되면\n공이 *안 맞는* 경우가 있어요", font("SemiBold", 46), 66, T["ink"], mark=T["mark"])
    pic = art("02_amateur_nervous", h=540)
    paste_c(img, pic, W / 2, 280)
    y = 280 + pic.height + 36
    d.rounded_rectangle((90, y, W - 90, y + 150), radius=28, fill=T["soft"])
    ctext(d, W / 2, y + 26, "초킹", font("Black", 44), T["main"])
    ctext(d, W / 2, y + 88, "압박감 때문에 평소보다 못 치는 것", font("SemiBold", 32), T["ink"])
    rc(d, y + 190, "마음을 가라앉히려 해도 심장이\n쿵쾅거려서 *더 신경 쓰이죠*", font("Bold", 40), 62, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 연구 방법
def s_method():
    img, d = base()
    head(d, "일본 연구진이 볼러 20명에게", "*압박*을 걸어 봤어요")
    pic = art("06_coach_explain", h=720)
    paste_c(img, pic, W * 0.21, 330)
    x = 410; y = 320
    rows = [("20명", "20~24살 볼러", "볼링은 쳐 봤지만 대회 경험 없음"),
            ("3프레임씩", "평소 한 번, 압박 한 번", "순서는 사람마다 번갈아"),
            ("압박 조건", "영상 촬영 · 성적 경쟁 · 보상", "프로 선수가 평가한다고 알림"),
            ("1초마다", "가슴 센서로 심박수 측정", "도쿄의 한 볼링장에서 한 명씩")]
    for a, b, c in rows:
        d.rounded_rectangle((x, y, W - 60, y + 170), radius=24, fill=T["soft"])
        d.text((x + 30, y + 18), a, font=font("Black", 50), fill=T["main"])
        for t, f in ((b, font("Bold", 31)), (c, font("Medium", 26))):
            assert x + 30 + d.textlength(t, font=f) < W - 70, t
        d.text((x + 30, y + 86), b, font=font("Bold", 31), fill=T["ink"])
        d.text((x + 30, y + 128), c, font=font("Medium", 26), fill=T["gray"])
        y += 186
    rc(d, y + 30, "24명 중 자료가 빠진 4명을 빼고\n20명을 분석했어요", font("Medium", 30), 44, T["gray"])
    footer(d); return img


# 4. 두 그룹 (VS)
def s_vs():
    img, d = base()
    head(d, "던지기 직전 1분을", "*다르게* 보냈어요")
    cols = ((W * 0.27, "03_amateur_jog", "제자리 뛰기 그룹", "제자리 뛰기 40초", T["main"], T["soft"]),
            (W * 0.73, "04_amateur_stand", "서 있던 그룹", "가만히 서 있기 40초", T["base"], T["basesoft"]))
    for cx, nm, lab, first, col, fill in cols:
        pic = art(nm, h=440, w=440)
        paste_c(img, pic, cx, 290)
        y = 750
        ctext(d, cx, y, lab, font("ExtraBold", 38), col)
        ctext(d, cx, y + 52, "10명", font("Medium", 28), T["gray"])
        y += 106
        for k, t in enumerate([first, "앉아서 쉬기 20초", "3프레임 투구"]):
            bw = 430
            d.rounded_rectangle((cx - bw / 2, y, cx + bw / 2, y + 74), radius=20,
                                fill=col if k == 0 else fill)
            ctext(d, cx, y + 16, t, font("Bold", 32), WHITE if k == 0 else T["ink"])
            if k < 2:
                ctext(d, cx, y + 74, "↓", font("Bold", 30), T["gray"])
            y += 112
    d.ellipse((W / 2 - 44, 450, W / 2 + 44, 538), fill=T["ink"])
    ctext(d, W / 2, 469, "VS", font("Black", 38), WHITE)
    footer(d); return img


def bar2(d, x0, x1, base_y, top_y, items, mx, unit, fv=None):
    n = len(items); step = (x1 - x0) / n
    for i, (lab, v, col) in enumerate(items):
        cx = x0 + step * (i + 0.5)
        hgt = (base_y - top_y) * v / mx
        d.rounded_rectangle((cx - 90, base_y - hgt, cx + 90, base_y), radius=16, fill=col)
        ctext(d, cx, base_y - hgt - 76, f"{v}{unit}", fv or font("Black", 58), col)
        ctext(d, cx, base_y + 16, lab, font("Bold", 32), T["ink"])
    d.line((x0, base_y, x1, base_y), fill=T["line"], width=4)


# 5. 압박 확인
def s_anxiety():
    img, d = base()
    head(d, "먼저 확인한 것", "압박은 *제대로* 걸렸어요")
    ctext(d, W / 2, 310, "불안 점수 (지금 얼마나 불안한지 묻는 설문, 평균)", font("SemiBold", 30), T["gray"])
    bar2(d, 200, W - 200, 820, 430, [("평소", 36.6, T["base"]), ("압박 조건", 45.6, T["main"])], 50, "점")
    ctext(d, W / 2, 900, "p=0.02", font("Medium", 28), T["gray"])
    note_box(d, 970, "두 그룹의 불안 점수는 차이가 없었어요\n*똑같이 긴장한 상태*에서 시작한 셈이에요", 170, font("SemiBold", 34))
    footer(d); return img


# 6. 결과: 점수 변화
def s_result():
    img, d = base()
    head(d, "압박이 걸리자", "점수가 *갈렸어요*")
    ctext(d, W / 2, 300, "압박 조건 점수에서 평소 점수를 뺀 값 (쓰러뜨린 핀, 평균)", font("SemiBold", 28), T["gray"])
    zero = 700; sc = 46
    x0, x1 = 150, W - 150
    d.line((x0, zero, x1, zero), fill=T["ink"], width=4)
    ctext(d, x0 - 40, zero - 20, "0", font("Bold", 30), T["gray"])
    for cx, v, lab, col in ((W * 0.33, 5.7, "제자리 뛰기 그룹", T["main"]), (W * 0.67, -1.6, "서 있던 그룹", T["base"])):
        hgt = abs(v) * sc
        if v > 0:
            d.rounded_rectangle((cx - 100, zero - hgt, cx + 100, zero), radius=16, fill=col)
            ctext(d, cx, zero - hgt - 100, f"+{v}핀", font("Black", 72), col)
            ctext(d, cx, zero + 24, lab, font("Bold", 34), T["ink"])
        else:
            d.rounded_rectangle((cx - 100, zero, cx + 100, zero + hgt), radius=16, fill=col)
            ctext(d, cx, zero + hgt + 16, f"{v}핀".replace("-", "−"), font("Black", 72), col)
            ctext(d, cx, zero - 64, lab, font("Bold", 34), T["ink"])
    ctext(d, W / 2, 900, "p=0.05", font("Medium", 28), T["gray"])
    y = 960
    d.rounded_rectangle((90, y, W - 90, y + 160), radius=28, fill=T["main"])
    rc(d, y + 28, "뛰고 앉아 쉰 그룹은 압박 속에서\n*평소보다 더* 쓰러뜨렸어요", font("ExtraBold", 38), 56, WHITE, hl=T["mark"])
    footer(d); return img


def vs_tile(d, y, label, a, b, unit, note):
    d.rounded_rectangle((90, y, W - 90, y + 300), radius=28, fill=T["soft"])
    ctext(d, W / 2, y + 24, label, font("Bold", 34), T["main"])
    for cx, lab, v, col in ((W * 0.3, "제자리 뛰기 그룹", a, T["main"]), (W * 0.7, "서 있던 그룹", b, T["base"])):
        ctext(d, cx, y + 86, lab, font("SemiBold", 30), T["ink"])
        fv = font("Black", 92); fu = font("Bold", 34)
        tw = d.textlength(v, font=fv) + 8 + d.textlength(unit, font=fu)
        x0 = cx - tw / 2
        d.text((x0, y + 128), v, font=fv, fill=col)
        d.text((x0 + d.textlength(v, font=fv) + 8, y + 182), unit, font=fu, fill=col)
    ctext(d, W / 2, y + 250, note, font("Medium", 26), T["gray"])


# 7. 그대로였던 것
def s_same():
    img, d = base()
    head(d, "제자리 뛰기가", "*실력*을 올린 건 아니에요")
    vs_tile(d, 300, "압박이 없을 때 점수 (쓰러뜨린 핀, 평균)", "26.1", "27.8", "핀", "의미 있는 차이 없음")
    vs_tile(d, 630, "실험 전 앉아서 잰 심박수 (평균)", "95.7", "91.2", "회/분", "의미 있는 차이 없음")
    note_box(d, 970, "평소 실력과 몸 상태는 비슷했어요\n달라진 건 *압박 속 점수*뿐이었어요", 170, font("SemiBold", 34))
    footer(d); return img


# 8. 왜?
def s_why():
    img, d = base()
    head(d, "연구진은 이렇게 봤어요", "심박수가 *내려가는* 게 중요해요")
    pic = art("05_heart_calm", h=380)
    paste_c(img, pic, W / 2, 290)
    y = 290 + pic.height + 30
    rc(d, y, "제자리 뛰기 그룹의 심박수는", font("Bold", 34), 48, T["main"])
    y = num_rows(d, y + 64, ["앉아 쉬는 20초에 더 크게 내려갔어요", "직전 최저 심박수는 오히려 더 높았어요"],
                 T["main"], T["soft"], font("Bold", 34), h=100)
    note_box(d, y + 14, "심장이 가라앉는 느낌을 '불안이 줄었다'로\n*받아들였을 수 있다*는 해석이에요", 160, font("SemiBold", 32))
    rc(d, y + 196, "뛴 뒤 불안 점수는 다시 재지 않았어요", font("Medium", 28), 42, T["gray"])
    footer(d); return img


# 9. 할 일
def s_todo():
    img, d = base()
    rc(d, 90, "승부가 걸린 프레임 1분 전,\n*뛰고 앉아서* 숨을 골라 보세요", font("Bold", 46), 68, T["ink"], mark=T["mark"])
    pic = art("07_amateur_sit_breathe", h=480)
    paste_c(img, pic, W / 2, 270)
    y = 270 + 480 + 40
    y = num_rows(d, y, ["좌석 근처에서 40초 가볍게 제자리 뛰기", "앉아서 20초 숨 고르기", "일어나 평소 루틴대로 투구"],
                 T["main"], T["soft"], font("Bold", 34), h=104)
    rc(d, y + 14, "어프로치가 아니라 좌석 쪽에서,\n연습 게임에서 먼저 해 보세요", font("Medium", 30), 44, T["gray"])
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
    y = sec(y, "결과", ["압박 속 점수: +5.7핀 vs −1.6핀", "평소 점수·실험 전 심박수 비슷", "뛴 그룹 심박수가 더 크게 내려감"], T["soft"])
    y = sec(y, "연구 시사점", ["제자리 뛰기 40초 + 앉아 20초", "연습 게임에서 먼저 해 보기"], T["main"])
    y = sec(y, "한계", ["20대 초반 20명, 대회 경험 없음", "조건마다 3프레임, p=0.05", "두 그룹 성비가 다름"], T["soft"])
    hh = 1250 - y - 10
    pic = art("05_heart_calm", h=hh, w=760)
    paste_c(img, pic, W / 2, y)
    f = font("Regular", 21)
    ctext(d, W / 2, H - 80, "출처: Hine, K., & Takano, Y. (2020). Decreasing Heart Rate After", f, T["gray"])
    ctext(d, W / 2, H - 50, "Physical Activity Reduces Choking. Frontiers in Psychology, 11, 550682.", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_method, s_vs, s_anxiety, s_result, s_same, s_why, s_todo, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep31"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep31_sheet.jpg"), quality=90)
