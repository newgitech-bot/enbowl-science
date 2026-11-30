"""EP.10 카드뉴스: 슬라이드하는 앞발의 좌우 흔들림과 에버리지 (Razman et al., 2010, ISBS)
캐릭터: 여우 볼러 (코발트 셔츠, 민트 깃) / 색: 코발트 + 민트 마킹
python scripts/cards/ep10.py posts/2026-12-03-EP10/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep10/")
T = {"main": (39, 71, 163), "mark": (166, 237, 208), "accent": (150, 236, 200), "ink": (24, 28, 40),
     "bg": (249, 250, 252), "gray": (120, 126, 140), "line": (214, 220, 236), "soft": (232, 238, 250),
     "light": (160, 176, 214), "orange": (236, 120, 40), "wood": (240, 222, 188)}
WHITE = (255, 255, 255)
MAXW = W - 120


def base():
    img = Image.new("RGB", (W, H), T["bg"]); return img, ImageDraw.Draw(img)


def footer(d):
    f = font("Medium", 22); t = "@enbowl_korea"
    d.text((W / 2 - d.textlength(t, font=f) / 2, H - 52), t, font=f, fill=(170, 178, 180))


def ctext(d, x, y, t, f, col):
    w = d.textlength(t, font=f)
    assert w <= MAXW, f"글자 넘침: {t} ({w:.0f}px)"
    d.text((x - w / 2, y), t, font=f, fill=col)


def rc(d, y, text, f, lh, col, hl=None, mark=None):
    for line in text.split("\n"):
        w = d.textlength(line.replace("*", ""), font=f)
        assert w <= MAXW, f"글자 넘침: {line} ({w:.0f}px)"
    return rich_center(d, y, text, f, lh, col, hl=hl, mark=mark)


def key_white(im):
    im = im.convert("RGBA")
    a = im.convert("L").point(lambda v: 0 if v > 246 else (255 if v < 228 else int((246 - v) / 18 * 255)))
    im.putalpha(a)
    bb = a.getbbox()
    return im.crop(bb) if bb else im


def art(name, h=None, w=None):
    im = key_white(Image.open(G + name + ".png"))
    if h and (not w or im.width * h / im.height <= w):
        return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def paste_c(img, im, cx, y):
    img.paste(im, (int(cx - im.width / 2), int(y)), im)


def chip(d, cx, y, t, f, fill, col, pad=24, h=60):
    tw = d.textlength(t, font=f)
    d.rounded_rectangle((cx - tw / 2 - pad, y, cx + tw / 2 + pad, y + h), radius=h // 2, fill=fill)
    d.text((cx - tw / 2, y + (h - f.size) / 2 - 4), t, font=f, fill=col)


def head(d, small, big):
    rc(d, 100, small, font("Medium", 44), 62, T["ink"])
    rc(d, 166, big, font("ExtraBold", 60), 84, T["main"], mark=T["mark"])


def note_box(d, y, text, h, f=None):
    d.rounded_rectangle((90, y, W - 90, y + h), radius=26, fill=T["soft"])
    rc(d, y + 28, text, f or font("SemiBold", 36), 54, T["ink"], hl=T["main"])


def shoe(d, cx, cy, s, col, outline=None):
    """위에서 본 볼링화(앞코가 위쪽)."""
    w, h = 44 * s, 120 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(22 * s), fill=col,
                        outline=outline, width=3 if outline else 0)


def boards(d, x0, y0, x1, y1, n=13):
    d.rectangle((x0, y0, x1, y1), fill=T["wood"])
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        d.line((x, y0, x, y1), fill=(226, 204, 166), width=2)


# 1. 표지
def s_cover():
    im = Image.open(G + "01_cover.png").convert("RGBA")
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    top = 10; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.5) / (H * 0.5)) ** 1.1 * 0.94))
    shade = Image.new("RGBA", (W, H), (14, 22, 58, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, H - 362, "@enbowl_korea", font("Medium", 26), (214, 222, 240))
    f = font("ExtraBold", 66); y = H - 310
    for line in ["같은 자리에서 던져도 들쭉날쭉할 때", "*슬라이드 발*부터 확인해 보세요"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(10, 16, 44))
            x += d.textlength(p, font=f)
        y += 88
    ctext(d, W / 2, y + 22, "볼러 30명의 마지막 스텝 연구 (ISBS, 2010)", font("Medium", 32), (222, 228, 244))
    return img.convert("RGB")


# 2. 질문
def s_question():
    img, d = base()
    rc(d, 110, "같은 보드에 서서 던졌는데\n공이 지나가는 자리가 매번 달라요", font("SemiBold", 46), 66, T["ink"])
    f = font("Bold", 34)
    for cx, y, t in ((W * 0.29, 300, "스윙이 문제?"), (W * 0.71, 300, "발이 문제?")):
        tw = d.textlength(t, font=f)
        d.rounded_rectangle((cx - tw / 2 - 34, y, cx + tw / 2 + 34, y + 76), radius=38, fill=WHITE, outline=T["main"], width=3)
        d.text((cx - tw / 2, y + 18), t, font=f, fill=T["main"])
    paste_c(img, art("02_puzzle", h=620, w=720), W / 2, 420)
    rc(d, 1100, "볼러 30명의\n*마지막 스텝*을 찍은 연구가 있어요.", font("Bold", 46), 68, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 연구 방법
def s_method():
    img, d = base()
    rc(d, 100, "카메라로 앞발을 따라갔어요", font("ExtraBold", 56), 78, T["main"])
    a = art("03_camera", h=380, w=400); img.paste(a, (70, 220), a)
    x0 = 510; y = 240
    for h, b in [("카메라", "4대, 1초에 100장"), ("표시", "볼링화 앞코·뒤꿈치"), ("투구", "7구 중 3~6번째 4구"), ("속도", "릴리스 속도도 측정")]:
        d.text((x0, y), h, font=font("Bold", 34), fill=T["main"])
        d.text((x0 + 130, y + 2), b, font=font("Medium", 31), fill=T["ink"])
        y += 70
    ctext(d, W / 2, 650, "대회 3개 에버리지(평균 점수)로 나눈 두 그룹", font("Bold", 38), T["ink"])
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2
    for i, (hd, n, avg, col) in enumerate([("엘리트", "18명", "평균 213.2점", T["main"]),
                                           ("아마추어", "12명", "평균 181.3점", T["light"])]):
        x = xs + i * (bw + gap); yy = 730
        d.rounded_rectangle((x, yy, x + bw, yy + 330), radius=28, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, yy, x + bw, yy + 80), radius=28, fill=col); d.rectangle((x, yy + 50, x + bw, yy + 80), fill=col)
        ctext(d, x + bw / 2, yy + 18, hd, font("Bold", 38), WHITE)
        ctext(d, x + bw / 2, yy + 120, n, font("Black", 100), col)
        ctext(d, x + bw / 2, yy + 255, avg, font("SemiBold", 34), T["ink"])
    rc(d, 1110, "엘리트는 에버리지 200점이 넘는 볼러예요.\n모두 스트라이크를 노리고 던졌어요.", font("Medium", 32), 50, T["gray"])
    footer(d); return img


# 4. 무엇을 쟀나
def s_what():
    img, d = base()
    head(d, "투구마다 앞발이 놓인 자리를 겹쳐 보고", "*얼마나 달랐는지* 쟀어요")
    x0, x1, y0, y1 = 140, W - 140, 330, 960
    boards(d, x0, y0, x1, y1)
    d.line((x0, y0 + 40, x1, y0 + 40), fill=(220, 70, 60), width=5)
    ctext(d, W / 2, y0 - 2, "파울라인", font("Medium", 26), T["gray"])
    cx, cy = W / 2, 650
    for k, (dx, dy) in enumerate([(-22, 10), (18, -16), (-6, 26), (26, 4)]):
        shoe(d, cx + dx, cy + dy, 1.6, None, outline=T["main"])
    shoe(d, cx, cy, 1.6, T["main"])
    # 좌우 화살표
    ay = cy + 150
    d.line((cx - 210, ay, cx + 210, ay), fill=T["orange"], width=6)
    d.polygon([(cx - 230, ay), (cx - 200, ay - 18), (cx - 200, ay + 18)], fill=T["orange"])
    d.polygon([(cx + 230, ay), (cx + 200, ay - 18), (cx + 200, ay + 18)], fill=T["orange"])
    chip(d, cx, ay + 34, "좌우", font("Bold", 32), T["orange"], WHITE, h=56)
    ax = cx + 250
    d.line((ax, cy - 170, ax, cy + 90), fill=T["main"], width=6)
    d.polygon([(ax, cy - 190), (ax - 18, cy - 160), (ax + 18, cy - 160)], fill=T["main"])
    d.polygon([(ax, cy + 110), (ax - 18, cy + 80), (ax + 18, cy + 80)], fill=T["main"])
    chip(d, ax + 2, cy - 280, "앞뒤", font("Bold", 32), T["main"], WHITE, h=56)
    note_box(d, 1010, "앞발 위치 = 볼링화 앞코와 뒤꿈치의 가운데\n*좌우*와 *앞뒤*로 나눠 흔들림을 계산했어요.", 170, font("SemiBold", 34))
    footer(d); return img


def bars(d, y, rows, vmax, unit_w):
    for lab, v, col in rows:
        d.text((110, y + 10), lab, font=font("Bold", 38), fill=col)
        x = 330
        d.rounded_rectangle((x, y, x + v / vmax * unit_w, y + 72), radius=20, fill=col)
        d.text((x + v / vmax * unit_w + 22, y + 2), f"{v:.3f}", font=font("Black", 60), fill=col)
        y += 110
    return y


# 5. 결과 1: 좌우
def s_lr():
    img, d = base()
    head(d, "슬라이드를 시작하는 순간 앞발의 좌우 흔들림", "*엘리트*가 덜 흔들렸어요")
    d.rounded_rectangle((90, 320, W - 90, 680), radius=28, fill=WHITE, outline=T["line"], width=3)
    chip(d, W / 2, 290, "슬라이드 시작 순간 · 좌우", font("Bold", 32), T["main"], WHITE, h=58)
    bars(d, 400, [("엘리트", 0.013, T["main"]), ("아마추어", 0.019, T["light"])], 0.019, 420)
    ctext(d, W / 2, 620, "두 그룹 차이가 통계적으로 의미 있었어요", font("Medium", 30), T["gray"])
    d.rounded_rectangle((90, 730, W - 90, 1020), radius=28, fill=WHITE, outline=T["line"], width=3)
    chip(d, W / 2, 700, "마지막 스텝 전체 · 좌우", font("Bold", 32), T["main"], WHITE, h=58)
    bars(d, 800, [("엘리트", 0.014, T["main"]), ("아마추어", 0.019, T["light"])], 0.019, 420)
    rc(d, 1060, "값이 작을수록 투구마다 같은 자리에 놓였다는 뜻이에요.\n원문에 단위가 없어 숫자를 그대로 옮겼어요.", font("Medium", 30), 48, T["gray"])
    footer(d); return img


def rbig(d, cx, y, label, r, col, sub):
    chip(d, cx, y, label, font("Bold", 32), col, WHITE, h=58)
    ctext(d, cx, y + 90, f"r = {r}", font("Black", 96), col)
    ctext(d, cx, y + 220, sub, font("Medium", 30), T["gray"])


# 6. 결과 2: 상관
def s_corr():
    img, d = base()
    head(d, "앞발의 좌우 흔들림이 작을수록", "*에버리지*가 높았어요")
    d.line((W / 2, 330, W / 2, 620), fill=T["line"], width=4)
    rbig(d, W * 0.27, 340, "슬라이드 시작 순간", "-0.46", T["main"], "좌우 흔들림 vs 에버리지")
    rbig(d, W * 0.73, 340, "마지막 스텝 전체", "-0.40", T["main"], "좌우 흔들림 vs 에버리지")
    # 개념 산점도(모식도)
    x0, y0, x1, y1 = 260, 690, W - 260, 1020
    d.line((x0, y1, x1, y1), fill=T["gray"], width=3); d.line((x0, y0, x0, y1), fill=T["gray"], width=3)
    import random
    rnd = random.Random(10)
    for i in range(30):
        t = i / 29
        px = x0 + 30 + t * (x1 - x0 - 60); py = y0 + 30 + t * (y1 - y0 - 60) + rnd.uniform(-120, 120)
        py = min(max(py, y0 + 14), y1 - 14)
        d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=T["main"])
    d.line((x0 + 30, y0 + 30, x1 - 30, y1 - 30), fill=T["orange"], width=4)
    ctext(d, (x0 + x1) / 2, y1 + 14, "좌우 흔들림 →", font("Medium", 28), T["gray"])
    d.text((x0 - 150, y0 + 10), "에버리지", font=font("Medium", 28), fill=T["gray"])
    d.text((x0 - 120, y0 + 46), "↑", font=font("Medium", 28), fill=T["gray"])
    ctext(d, W / 2, 1080, "점 그림은 이해를 돕는 모식도예요", font("Medium", 26), T["gray"])
    note_box(d, 1130, "r 은 -1에 가까울수록 반대로 함께 움직여요.\n-0.46 은 *중간 정도*의 관계예요.", 150, font("SemiBold", 32))
    footer(d); return img


# 7. 결과 3: 앞뒤
def s_ap():
    img, d = base()
    head(d, "앞뒤 방향은 반대였어요", "*엘리트*가 더 달랐어요")
    paste_c(img, art("07_stop", h=430, w=700), W / 2, 300)
    d.rounded_rectangle((90, 770, W - 90, 1010), radius=28, fill=WHITE, outline=T["line"], width=3)
    chip(d, W / 2, 740, "슬라이드 시작 순간 · 앞뒤", font("Bold", 32), T["main"], WHITE, h=58)
    rc(d, 830, "투구마다 앞뒤 위치가 *엘리트*가 더 달랐고", font("SemiBold", 38), 56, T["ink"], hl=T["main"])
    ctext(d, W / 2, 900, "앞뒤 흔들림 vs 에버리지  r = 0.46", font("Black", 50), T["main"])
    note_box(d, 1060, "앞뒤로는 많이 흔들린 볼러가\n오히려 *에버리지가 높았어요.*", 170, font("SemiBold", 36))
    footer(d); return img


# 8. 결과 4: 속도
def s_speed():
    img, d = base()
    head(d, "릴리스 속도(공이 손을 떠나는 순간의 속도)", "*빠를수록* 에버리지가 높았어요")
    d.line((W / 2, 340, W / 2, 640), fill=T["line"], width=4)
    rbig(d, W * 0.27, 350, "릴리스 속도", "0.59", T["main"], "vs 에버리지")
    rbig(d, W * 0.73, 350, "릴리스 속도", "0.52", T["orange"], "vs 앞발 최고 속도")
    d.rounded_rectangle((90, 690, W - 90, 1000), radius=28, fill=WHITE, outline=T["line"], width=3)
    rc(d, 720, "릴리스 속도는 앞발 움직임과도 함께 갔어요", font("Bold", 36), 54, T["main"])
    for i, (t, v) in enumerate([("앞발 최고 속도", "r = 0.52"), ("앞발 최고 가속", "r = 0.39"), ("앞발 최고 감속", "r = -0.48")]):
        y = 800 + i * 62
        d.text((180, y), t, font=font("SemiBold", 34), fill=T["ink"])
        d.text((W - 180 - d.textlength(v, font=font("Bold", 36)), y), v, font=font("Bold", 36), fill=T["main"])
    note_box(d, 1050, "모두 상관관계예요. 빠르게 던져서\n점수가 높아졌는지는 *알 수 없어요.*", 170, font("SemiBold", 34))
    footer(d); return img


# 9. 연구진의 해석
def s_why():
    img, d = base()
    rc(d, 100, "엘리트는 왜 앞뒤로 더 흔들릴까요?", font("ExtraBold", 54), 76, T["main"])
    a = art("09_explain", h=420, w=360); img.paste(a, (60, 230), a)
    cards = [("공이 빠르면", "파울라인 앞에서 멈추려고", "앞뒤 위치를 그때그때 맞춰요"),
             ("그래서 엘리트는", "앞뒤보다 좌우를", "일정하게 지키는 쪽을 챙겨요")]
    y = 230
    for h, l1, l2 in cards:
        x = 450
        d.rounded_rectangle((x, y, W - 80, y + 200), radius=26, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, y, x + 16, y + 200), radius=8, fill=T["main"])
        d.text((x + 40, y + 26), h, font=font("Bold", 38), fill=T["main"])
        for k, t in enumerate((l1, l2)):
            f = font("Medium", 32); assert d.textlength(t, font=f) < W - 80 - x - 50, t
            d.text((x + 40, y + 86 + k * 46), t, font=f, fill=T["ink"])
        y += 230
    rc(d, 730, "속도가 빨라지면 정확도를 지키기 어려워서", font("Medium", 40), 58, T["ink"])
    rc(d, 794, "*좌우 방향*을 먼저 지킨다는 해석이에요", font("ExtraBold", 50), 76, T["main"], mark=T["mark"])
    note_box(d, 940, "직접 잰 결과가 아니라 *연구진의 해석*이에요.", 120, font("SemiBold", 36))
    rc(d, 1100, "연구진은 연습 때 어프로치나 레인에\n표시나 선을 두고 발 위치를 맞춰 보라고 권했어요.", font("Medium", 32), 50, T["gray"])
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
    y = sec(y, "결과", ["좌우 흔들림: 엘리트 0.013 vs 0.019", "좌우 흔들림 작을수록 에버리지 높음", "앞뒤 흔들림은 엘리트가 더 컸음", "릴리스 속도 빠를수록 에버리지 높음"], T["soft"])
    y = sec(y, "연구 시사점", ["슬라이드가 멈춘 보드 번호를 매번 확인", "파울라인 거리보다 좌우 보드 먼저", "연습 때 어프로치에 표시 두고 맞추기"], T["main"])
    y = sec(y, "한계", ["볼러 30명, 한 사람당 4구 분석", "상관관계라 원인은 알 수 없음", "오일 상태·볼 종류는 다루지 않음"], T["soft"])
    a = art("10_cheer", h=1290 - y - 20, w=360); paste_c(img, a, W / 2, y)
    f = font("Regular", 22)
    ctext(d, W / 2, H - 52, "출처: Razman, Wan Abas & Abu Othman (2010), ISBS Proceedings Archive", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_method, s_what, s_lr, s_corr, s_ap, s_speed, s_why, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep10"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep10_sheet.jpg"), quality=90)
