"""EP.26 카드뉴스: 오일을 빨리 먹는 볼과 리그 중 이동 거리 (USBC Bowling Technology Study, 오일 흡수 연구·5인조 리그 시뮬레이션)
등장인물: 사람 4인방 중 동호인(질문·기록)·프로(이동·마른 수건 시범) + 볼 캐릭터 둘(빨리 먹는 볼 = 플럼, 급함 / 천천히 먹는 볼 = 틸, 차분)
색: 플럼 + 레몬 마킹 (EP23 브론즈 + 연하늘과 다르게)
python scripts/cards/ep26.py posts/2026-12-29-EP26/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from ep12 import key_white
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep26/")
T = {"main": (106, 44, 112), "mark": (255, 240, 160), "accent": (255, 236, 140), "ink": (30, 26, 34),
     "bg": (252, 251, 252), "gray": (120, 116, 124), "line": (228, 220, 230), "soft": (245, 236, 246),
     "fast": (155, 45, 107), "fastsoft": (250, 232, 242), "slow": (46, 140, 136), "slowsoft": (226, 243, 241),
     "oil": (226, 170, 40)}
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
    shade = Image.new("RGBA", (W, H), (46, 18, 50, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, 70, "BOWLING SCIENCE  EP.26", font("Bold", 30), T["main"])
    ctext(d, W / 2, H - 352, "@enbowl_korea", font("Medium", 26), (240, 226, 240))
    f = font("ExtraBold", 68); y = H - 300
    for line in ["오일을 빨리 먹는 볼,", "자리를 *더 많이* 옮기게 할까요?"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(40, 14, 44))
            x += d.textlength(p, font=f)
        y += 90
    ctext(d, W / 2, y + 22, "USBC 5인조 리그 실험 · 볼러 10명 · 사흘", font("Medium", 32), (246, 234, 246))
    return img.convert("RGB")


# 2. 질문
def s_question():
    img, d = base()
    rc(d, 100, "리그 게임을 치다 보면 점점\n*안쪽으로* 옮겨 서게 되는 경우가 있어요", font("SemiBold", 44), 64, T["ink"], mark=T["mark"])
    pic = art("02_amateur_move", h=540)
    paste_c(img, pic, W / 2, 270)
    yb = 270 + pic.height + 40
    bw = 420
    for cx, t, col, fill in ((W * 0.27, "레인 때문?", T["main"], T["soft"]), (W * 0.73, "볼 때문?", T["fast"], T["fastsoft"])):
        d.rounded_rectangle((cx - bw / 2, yb, cx + bw / 2, yb + 120), radius=30, fill=fill, outline=col, width=3)
        ctext(d, cx, yb + 32, t, font("Bold", 44), col)
    d.ellipse((W / 2 - 44, yb + 16, W / 2 + 44, yb + 104), fill=T["ink"])
    ctext(d, W / 2, yb + 35, "VS", font("Black", 38), WHITE)
    rc(d, yb + 170, "오늘은 왜 이렇게\n많이 *옮겨야* 할까요?", font("Bold", 42), 64, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 오일 흡수 시간
def s_absorb():
    img, d = base()
    head(d, "볼 겉면(커버스톡)은", "레인 오일을 *빨아들여요*")
    pic = art("03_balls_drink", w=880, h=380)
    paste_c(img, pic, W / 2, 290)
    y = 290 + pic.height + 30
    rc(d, y, "USBC는 볼이 오일을 빨아들이는 데 걸리는 시간,\n*오일 흡수 시간*을 정해 둔 절차로 재요", font("SemiBold", 34), 52, T["ink"], mark=T["mark"])
    y += 130
    ctext(d, W / 2, y, "볼 500개 넘게 재 본 결과", font("Bold", 34), T["main"])
    y += 60
    parts = [(29, "10분 미만", T["fast"]), (49, "10~19분", T["main"]), (22, "21분 이상", T["slow"])]
    x = 90; tot = W - 180
    for v, lab, col in parts:
        w = tot * v / 100
        d.rectangle((x, y, x + w - 4, y + 110), fill=col)
        ctext(d, x + w / 2, y + 22, f"{v}%", font("Black", 56), WHITE)
        ctext(d, x + w / 2, y + 128, lab, font("Bold", 30), col)
        x += w
    note_box(d, y + 210, "흡수 시간이 *짧을수록*\n오일을 빨리 먹는 볼이에요", 170, font("Bold", 38))
    footer(d); return img


# 4. 실험 방법
def s_method():
    img, d = base()
    head(d, "USBC는 볼러 10명에게", "*사흘* 동안 리그를 치게 했어요")
    y = 310
    stats = [("10명", "에버리지\n190 이상"), ("5인조", "팀 리그\n방식"), ("같게", "볼러마다\n지공 배치")]
    bw = 300; g = 15; x0 = (W - (bw * 3 + g * 2)) / 2
    for i, (a, b) in enumerate(stats):
        x = x0 + i * (bw + g)
        d.rounded_rectangle((x, y, x + bw, y + 190), radius=24, fill=T["soft"])
        ctext(d, x + bw / 2, y + 20, a, font("Black", 50), T["main"])
        for k, ln in enumerate(b.split("\n")):
            ctext(d, x + bw / 2, y + 96 + k * 40, ln, font("SemiBold", 29), T["ink"])
    y += 230
    days = [("첫날", "오일을 천천히 먹는 볼", "", T["slow"], T["slowsoft"]),
            ("둘째 날", "오일을 빨리 먹는 볼", "", T["fast"], T["fastsoft"]),
            ("셋째 날", "오일을 천천히 먹는 볼", "오일 양 80% 레인", T["slow"], T["slowsoft"])]
    for day, t, extra, col, fill in days:
        d.rounded_rectangle((90, y, W - 90, y + 110), radius=24, fill=fill)
        d.rounded_rectangle((90, y, 290, y + 110), radius=24, fill=col)
        ctext(d, 190, y + 32, day, font("Bold", 36), WHITE)
        f = font("Bold", 36)
        if extra:
            d.text((320, y + 14), t, font=f, fill=T["ink"])
            d.text((320, y + 62), "+ " + extra, font=font("SemiBold", 28), fill=col)
        else:
            d.text((320, y + 32), t, font=f, fill=T["ink"])
        y += 130
    y += 20
    rc(d, y, "오일 흡수 시간: 빨리 먹는 볼 *4분 13초~10분 58초*\n천천히 먹는 볼 *15분 7초~50분 37초*", font("SemiBold", 32), 52, T["ink"], mark=T["mark"])
    rc(d, y + 120, "(보고서 표의 볼별 측정값 범위)", font("Medium", 26), 40, T["gray"])
    footer(d); return img


# 5. 결과 1
def s_result1():
    img, d = base()
    head(d, "오일을 빨리 먹는 볼을 쓴 날", "*세 가지*가 가장 컸어요")
    pic = art("03_balls_drink", h=360, box=(0, 0, 760, 1024))
    paste_c(img, pic, W / 2, 300)
    y = 300 + pic.height + 50
    y = num_rows(d, y, ["볼이 가장 많이 휘었어요", "볼러들이 가장 많이 옮겨 섰어요", "레인 더 안쪽의 오일까지 줄었어요"],
                 T["fast"], T["fastsoft"], font("Bold", 38), h=110)
    note_box(d, y + 20, "USBC는 '모든 연구가\n*이 결과*를 가리켰다'고 정리했어요", 170, font("Bold", 36))
    footer(d); return img


# 6. 결과 2: 이동 거리
def s_move():
    img, d = base()
    head(d, "사흘 평균, 볼러들이 옮긴 거리", "발 *6보드* · 스폿 *약 4보드*")
    pic = art("04_pro_step", h=520)
    paste_c(img, pic, W * 0.24, 300)
    x = 470; y = 320
    for lab, v, u, sub in (("발 위치", "6", "보드", "안쪽으로"), ("스폿 (레인 위 화살표)", "약 4", "보드", "왼쪽으로")):
        d.rounded_rectangle((x, y, W - 80, y + 230), radius=26, fill=T["soft"])
        ctext(d, (x + W - 80) / 2, y + 22, lab, font("Bold", 32), T["main"])
        fv = font("Black", 86); fu = font("Bold", 36)
        tw = d.textlength(v, font=fv) + 10 + d.textlength(u, font=fu)
        x0 = (x + W - 80) / 2 - tw / 2
        d.text((x0, y + 66), v, font=fv, fill=T["main"])
        d.text((x0 + d.textlength(v, font=fv) + 10, y + 116), u, font=fu, fill=T["main"])
        ctext(d, (x + W - 80) / 2, y + 176, sub, font("SemiBold", 30), T["ink"])
        y += 254
    y = 860
    d.rounded_rectangle((90, y, W - 90, y + 150), radius=28, fill=T["fast"])
    rc(d, y + 26, "빨리 먹는 볼을 쓴 날은\n발을 *한 보드 더* 안쪽으로", font("ExtraBold", 40), 58, WHITE, hl=T["mark"])
    rc(d, y + 190, "오른손 볼러 기준이에요. 보드 한 칸은 약 2.7cm예요.\n보고서에 통계 검정 결과는 없어요.", font("Medium", 28), 44, T["gray"])
    footer(d); return img


# 7. 규정
def s_rule():
    img, d = base()
    head(d, "USBC는 그래서", "*2분 15초* 선을 그었어요")
    rc(d, 290, "레인 오일 양은 40년 동안 *거의 세 배*로 늘었어요.\nUSBC는 빨리 먹는 볼이 패턴을 빨리 무너뜨린다고 봤어요.", font("SemiBold", 33), 52, T["ink"], mark=T["mark"])
    y = 440
    rows = [("2019.8.1", "시합 중에는 마른 수건으로만", "액체 클리너는 시합 전이나 후에"),
            ("2020.8.1", "흡수 시간 2분 15초보다 짧은 볼", "USBC 승인을 받을 수 없어요"),
            ("지금도", "이미 나온 볼은", "계속 쓸 수 있어요")]
    lx = 170
    d.line((lx, y + 40, lx, y + 3 * 170 - 90), fill=T["line"], width=6)
    for k, (dt, a, b) in enumerate(rows):
        yy = y + k * 170
        d.ellipse((lx - 22, yy + 18, lx + 22, yy + 62), fill=T["main"])
        ctext(d, lx, yy + 70, dt, font("Bold", 28), T["main"])
        d.rounded_rectangle((250, yy, W - 80, yy + 140), radius=24, fill=T["soft"] if k != 1 else T["fastsoft"])
        d.text((280, yy + 22), a, font=font("Bold", 36), fill=T["ink"])
        d.text((280, yy + 78), b, font=font("SemiBold", 30), fill=T["gray"])
    y += 3 * 170 + 10
    note_box(d, y, "USBC는 볼러들이 *몇 보드 더 바깥*에서 시작하고\n패턴이 조금 더 오래 버틸 거라고 봤어요", 160, font("SemiBold", 32))
    footer(d); return img


# 8. 할 일
def s_todo():
    img, d = base()
    rc(d, 90, "리그에서 몇 보드 옮겼는지\n*적어 보세요*", font("Bold", 48), 70, T["ink"], mark=T["mark"])
    a = art("06_amateur_note", h=440); b = art("05_pro_towel", h=440)
    paste_c(img, a, W * 0.28, 270); paste_c(img, b, W * 0.74, 270)
    y = 270 + 440 + 40
    y = num_rows(d, y, ["게임마다 발 위치·스폿 이동을 기록", "볼을 바꾼 날과 옮긴 폭을 비교", "시합 중에는 마른 수건으로 닦기"],
                 T["main"], T["soft"], font("Bold", 36), h=104)
    rc(d, y + 14, "마른 수건 규정은 USBC 공인 시합 기준이에요", font("Medium", 28), 42, T["gray"])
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
    y = sec(y, "결과", ["빨리 먹는 볼이 가장 많이 휨", "볼러 이동도 가장 큼", "평균 발 6보드 · 스폿 약 4보드"], T["soft"])
    y = sec(y, "연구 시사점", ["게임마다 옮긴 보드 수를 기록", "시합 중엔 마른 수건으로만"], T["main"])
    y = sec(y, "한계", ["볼러 10명, 에버리지 190 이상", "날마다 볼 바꿈, 통계 검정 없음", "모든 볼 정적 무게를 늘린 상태"], T["soft"])
    hh = 1250 - y - 10
    pic = art("03_balls_drink", h=hh, w=760)
    paste_c(img, pic, W / 2, y)
    f = font("Regular", 21)
    ctext(d, W / 2, H - 80, "출처: USBC (2018). Bowling Technology Study Conclusion.", f, T["gray"])
    ctext(d, W / 2, H - 50, "USBC. Bowling Technology Study: Continued Research, Section II.", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_absorb, s_method, s_result1, s_move, s_rule, s_todo, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep26"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep26_sheet.jpg"), quality=90)
