"""EP.28 카드뉴스: 한 단계 무거운 볼로 바꾸면 (Goh et al., 2024, ISBS 42(1) 319-322)
등장인물: 사람 4인방 중 동호인(질문·시범)·연구원(데이터) + 말하는 팔꿈치 캐릭터(무거운 볼을 버티는 입장)
색: 포레스트 그린 + 피치 마킹 (EP26 플럼 + 레몬과 다르게)
python scripts/cards/ep28.py posts/2026-12-31-EP28/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from ep12 import key_white
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep28/")
T = {"main": (45, 106, 79), "mark": (255, 214, 191), "accent": (255, 214, 170), "ink": (28, 32, 30),
     "bg": (251, 252, 251), "gray": (116, 122, 118), "line": (220, 230, 224), "soft": (233, 244, 237),
     "elbow": (214, 88, 52), "elbowsoft": (253, 234, 226), "base": (150, 156, 152), "basesoft": (240, 241, 240)}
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
    top = 240; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.6) / (H * 0.4)) ** 0.9 * 0.96))
    shade = Image.new("RGBA", (W, H), (18, 46, 32, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, 70, "BOWLING SCIENCE  EP.28", font("Bold", 30), T["main"])
    f = font("ExtraBold", 68); y = H - 300
    for line in ["한 단계 무거운 볼로 바꾸면,", "점수가 *떨어질까요*?"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(14, 40, 26))
            x += d.textlength(p, font=f)
        y += 90
    ctext(d, W / 2, y + 22, "볼러 8명 · 0.45kg 무거운 볼 · 3D 동작 분석", font("Medium", 32), (234, 246, 238))
    return img.convert("RGB")


# 2. 질문
def s_question():
    img, d = base()
    rc(d, 100, "볼 무게를 한 단계 올려 볼까\n*고민하는* 경우가 있어요", font("SemiBold", 46), 66, T["ink"], mark=T["mark"])
    pic = art("02_amateur_two_balls", h=540)
    paste_c(img, pic, W / 2, 280)
    yb = 280 + pic.height + 40
    bw = 420
    for cx, t, col, fill in ((W * 0.27, "점수가 떨어질까?", T["elbow"], T["elbowsoft"]), (W * 0.73, "그대로일까?", T["main"], T["soft"])):
        d.rounded_rectangle((cx - bw / 2, yb, cx + bw / 2, yb + 120), radius=30, fill=fill, outline=col, width=3)
        ctext(d, cx, yb + 34, t, font("Bold", 40), col)
    d.ellipse((W / 2 - 44, yb + 16, W / 2 + 44, yb + 104), fill=T["ink"])
    ctext(d, W / 2, yb + 35, "VS", font("Black", 38), WHITE)
    rc(d, yb + 170, "공이 느려지고 자세가\n*흐트러질까 봐* 선뜻 못 바꾸게 되죠", font("Bold", 40), 62, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 연구 방법
def s_method():
    img, d = base()
    head(d, "싱가포르 연구진이 볼러 8명에게", "*두 가지 볼*로 던지게 했어요")
    pic = art("03_researcher_tablet", h=720)
    paste_c(img, pic, W * 0.23, 330)
    x = 430; y = 320
    rows = [("8명", "성장 단계 오른손 볼러", "아직 무거운 볼로 바꾸기 전"),
            ("+0.45kg", "평소 볼보다 무거운 볼", "약 1파운드 더 무겁게"),
            ("10구씩", "볼마다 첫 투구", "점수 좋은 3구를 분석"),
            ("12대", "카메라로 3D 동작 분석", "관절 각도·속도·힘")]
    for a, b, c in rows:
        d.rounded_rectangle((x, y, W - 70, y + 170), radius=24, fill=T["soft"])
        d.text((x + 30, y + 18), a, font=font("Black", 52), fill=T["main"])
        d.text((x + 30, y + 86), b, font=font("Bold", 31), fill=T["ink"])
        d.text((x + 30, y + 128), c, font=font("Medium", 26), fill=T["gray"])
        assert x + 30 + d.textlength(b, font=font("Bold", 31)) < W - 80, b
        y += 186
    rc(d, y + 20, "어느 볼부터 던질지는 사람마다 번갈아 정했어요", font("Medium", 28), 42, T["gray"])
    footer(d); return img


def vs_tile(d, y, label, a, b, unit, note):
    d.rounded_rectangle((90, y, W - 90, y + 300), radius=28, fill=T["soft"])
    ctext(d, W / 2, y + 24, label, font("Bold", 34), T["main"])
    for cx, lab, v, col in ((W * 0.3, "평소 볼", a, T["base"]), (W * 0.7, "무거운 볼", b, T["main"])):
        ctext(d, cx, y + 86, lab, font("SemiBold", 30), T["ink"])
        fv = font("Black", 92); fu = font("Bold", 34)
        tw = d.textlength(v, font=fv) + 8 + d.textlength(unit, font=fu)
        x0 = cx - tw / 2
        d.text((x0, y + 128), v, font=fv, fill=col)
        d.text((x0 + d.textlength(v, font=fv) + 8, y + 182), unit, font=fu, fill=col)
    ctext(d, W / 2, y + 150, "→", font("Black", 60), T["gray"])
    ctext(d, W / 2, y + 250, note, font("Medium", 26), T["gray"])


# 4. 결과 1: 그대로였던 것
def s_same():
    img, d = base()
    head(d, "0.45kg 무거워져도", "점수와 속도는 *그대로*였어요")
    vs_tile(d, 300, "첫 투구에 쓰러뜨린 핀 (평균)", "8.22", "8.39", "개", "의미 있는 차이 없음 (p=0.68)")
    vs_tile(d, 630, "릴리스 속도 (공이 손을 떠나는 순간)", "7.90", "7.90", "m/s", "의미 있는 차이 없음 (p=0.95)")
    note_box(d, 970, "어깨·팔꿈치·손목이 움직이는 최대 속도도\n잰 7가지 모두 *의미 있는 차이가 없었어요*", 170, font("SemiBold", 34))
    footer(d); return img


# 5. 결과 2: 팔꿈치
def s_elbow():
    img, d = base()
    head(d, "그런데 달라진 곳이 있었어요", "*팔꿈치를 펴는 힘*이 커졌어요")
    pic = art("04_elbow_lift", h=470)
    paste_c(img, pic, W * 0.27, 300)
    ctext(d, W * 0.72, 320, "팔꿈치를 펴는 쪽 힘", font("Bold", 32), T["ink"])
    ctext(d, W * 0.72, 362, "(관절 모멘트) 최댓값 평균", font("Medium", 28), T["gray"])
    base_y = 760; top_y = 430; mx = 200.0
    for cx, v, lab, col in ((W * 0.6, 55.8, "평소 볼", T["base"]), (W * 0.84, 180.9, "무거운 볼", T["elbow"])):
        hgt = (base_y - top_y) * v / mx
        d.rounded_rectangle((cx - 70, base_y - hgt, cx + 70, base_y), radius=14, fill=col)
        ctext(d, cx, base_y - hgt - 56, f"{v}", font("Black", 44), col)
        ctext(d, cx, base_y + 14, lab, font("SemiBold", 28), T["ink"])
    ctext(d, W * 0.72, base_y + 56, "단위 Nm · p=0.05", font("Medium", 26), T["gray"])
    y = 900
    d.rounded_rectangle((90, y, W - 90, y + 150), radius=28, fill=T["elbow"])
    rc(d, y + 26, "속도는 그대로인데\n*팔꿈치 부담*은 커지는 쪽이었어요", font("ExtraBold", 38), 56, WHITE, hl=T["mark"])
    rc(d, y + 182, "사람마다 차이가 아주 커서 숫자 크기보다\n'커지는 쪽이었다' 정도로 읽어 주세요", font("Medium", 28), 42, T["gray"])
    footer(d); return img


# 6. 결과 3: 세 번째 스텝
def s_step():
    img, d = base()
    head(d, "발도 조금 달라졌어요", "세 번째 스텝이 *짧아졌어요*")
    pic = art("05_amateur_step", h=560)
    paste_c(img, pic, W * 0.27, 320)
    x = 540; y = 320
    for lab, a, b, u in (("세 번째 스텝 길이", "0.64", "0.61", "m"), ("어프로치 시간 중 비율", "20.2", "19.4", "%")):
        d.rounded_rectangle((x, y, W - 70, y + 250), radius=26, fill=T["soft"])
        ctext(d, (x + W - 70) / 2, y + 22, lab, font("Bold", 30), T["main"])
        fa = font("Bold", 50); fb = font("Black", 70); fu = font("Bold", 32)
        cx = (x + W - 70) / 2
        t1 = a; t2 = b
        tw = d.textlength(t1, font=fa) + 70 + d.textlength(t2, font=fb) + 6 + d.textlength(u, font=fu)
        x0 = cx - tw / 2
        d.text((x0, y + 96), t1, font=fa, fill=T["base"]); x0 += d.textlength(t1, font=fa) + 14
        d.text((x0, y + 92), "→", font=font("Bold", 46), fill=T["gray"]); x0 += 56
        d.text((x0, y + 78), t2, font=fb, fill=T["main"]); x0 += d.textlength(t2, font=fb) + 6
        d.text((x0, y + 112), u, font=fu, fill=T["main"])
        ctext(d, cx, y + 186, "평소 볼 → 무거운 볼", font("Medium", 26), T["gray"])
        y += 276
    y = 930
    note_box(d, y, "다섯 걸음 어프로치에서 세 번째 스텝이\n*짧고 빨라졌어요*", 170, font("Bold", 36))
    rc(d, y + 196, "왼쪽 발목·어깨 각도에도 작은 차이가 있었어요", font("Medium", 28), 42, T["gray"])
    footer(d); return img


# 7. 연구진의 해석
def s_why():
    img, d = base()
    head(d, "연구진은 이렇게 봤어요", "*들어 올리고 조절하는* 힘")
    pic = art("03_researcher_tablet", h=430)
    paste_c(img, pic, W / 2, 290)
    y = 290 + pic.height + 40
    y = num_rows(d, y, ["백스윙 꼭대기까지 볼을 들어 올리고", "내려오는 볼을 조절하느라", "팔꿈치를 펴는 근육이 더 일했어요"],
                 T["main"], T["soft"], font("Bold", 36), h=104)
    note_box(d, y + 16, "세 번째 스텝이 빨라진 건 템포 때문일 수 있지만\n*이유는 알 수 없다*고 했어요", 160, font("SemiBold", 32))
    footer(d); return img


# 8. 할 일
def s_todo():
    img, d = base()
    rc(d, 90, "볼 무게를 올리기 전에\n*팔꿈치 근력*부터 준비해 보세요", font("Bold", 46), 68, T["ink"], mark=T["mark"])
    pic = art("06_amateur_train", h=520)
    paste_c(img, pic, W / 2, 270)
    y = 270 + 520 + 40
    y = num_rows(d, y, ["삼두근(위팔 뒤쪽)·어깨·팔 근력 운동", "옆에서 찍어 세 번째 스텝 길이·리듬 비교", "손목·손가락을 살피며 던지는 양 늘리기"],
                 T["main"], T["soft"], font("Bold", 34), h=104)
    rc(d, y + 14, "1번은 연구진이 권한 준비예요", font("Medium", 28), 42, T["gray"])
    footer(d); return img


# 9. 정리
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
    y = sec(y, "결과", ["점수·릴리스 속도 그대로", "팔꿈치를 펴는 힘이 커짐", "세 번째 스텝이 짧아짐"], T["soft"])
    y = sec(y, "연구 시사점", ["바꾸기 전 삼두근·어깨 운동", "바꾼 뒤 스텝을 영상으로 비교"], T["main"])
    y = sec(y, "한계", ["볼러 8명, 수준·나이 정보 없음", "10구 중 3구만 분석, 한 번 비교", "달라진 값들의 p값 0.02~0.05"], T["soft"])
    hh = 1250 - y - 10
    pic = art("04_elbow_lift", h=hh, w=760)
    paste_c(img, pic, W / 2, y)
    f = font("Regular", 21)
    ctext(d, W / 2, H - 80, "출처: Goh, W. X., Chow, J. Y., Komar, J., et al. (2024).", f, T["gray"])
    ctext(d, W / 2, H - 50, "Transition to a heavier ball in ten-pin bowling. ISBS Proceedings Archive, 42(1), 319-322.", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_method, s_same, s_elbow, s_step, s_why, s_todo, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep28"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep28_sheet.jpg"), quality=90)
