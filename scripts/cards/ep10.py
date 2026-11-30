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
# 3. 연구 방법
def s_method():
    img, d = base()
    rc(d, 100, "카메라로 앞발을 따라갔어요", font("ExtraBold", 56), 78, T["main"])
    a = art("03_camera", h=380, w=400); img.paste(a, (70, 220), a)
    x0 = 510; y = 250
    for h, b in [("어디서", "실제 볼링장"), ("무엇을", "마지막 스텝의 앞발"), ("몇 번", "한 사람당 4구 분석"), ("그리고", "공 속도도 측정")]:
        d.text((x0, y), h, font=font("Bold", 34), fill=T["main"])
        d.text((x0 + 130, y + 2), b, font=font("Medium", 31), fill=T["ink"])
        y += 70
    ctext(d, W / 2, 650, "대회 평균 점수로 두 그룹을 비교했어요", font("Bold", 38), T["ink"])
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2
    for i, (hd, n, avg, col) in enumerate([("엘리트", "18명", "평균 213.2점", T["main"]),
                                           ("아마추어", "12명", "평균 181.3점", T["light"])]):
        x = xs + i * (bw + gap); yy = 730
        d.rounded_rectangle((x, yy, x + bw, yy + 330), radius=28, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, yy, x + bw, yy + 80), radius=28, fill=col); d.rectangle((x, yy + 50, x + bw, yy + 80), fill=col)
        ctext(d, x + bw / 2, yy + 18, hd, font("Bold", 38), WHITE)
        ctext(d, x + bw / 2, yy + 120, n, font("Black", 100), col)
        ctext(d, x + bw / 2, yy + 255, avg, font("SemiBold", 34), T["ink"])
    rc(d, 1110, "엘리트는 대회 평균 200점이 넘는 볼러예요.\n모두 스트라이크를 노리고 던졌어요.", font("Medium", 32), 50, T["gray"])
    footer(d); return img


# 4. 무엇을 쟀나
def s_what():
    img, d = base()
    head(d, "4번 던질 때 앞발이 놓인 자리를 겹쳐 보고", "*매번 같은 자리였는지* 봤어요")
    x0, x1, y0, y1 = 140, W - 140, 330, 900
    boards(d, x0, y0, x1, y1)
    d.line((x0, y0 + 40, x1, y0 + 40), fill=(220, 70, 60), width=5)
    ctext(d, W / 2, y0 - 2, "파울라인", font("Medium", 26), T["gray"])
    cx, cy = W / 2 - 40, 620
    for dx, dy in [(-22, 10), (18, -16), (-6, 26), (26, 4)]:
        shoe(d, cx + dx, cy + dy, 1.5, None, outline=T["main"])
    shoe(d, cx, cy, 1.5, T["main"])
    ay = cy + 140
    d.line((cx - 190, ay, cx + 190, ay), fill=T["orange"], width=6)
    d.polygon([(cx - 210, ay), (cx - 180, ay - 18), (cx - 180, ay + 18)], fill=T["orange"])
    d.polygon([(cx + 210, ay), (cx + 180, ay - 18), (cx + 180, ay + 18)], fill=T["orange"])
    chip(d, cx, ay + 30, "좌우", font("Bold", 32), T["orange"], WHITE, h=56)
    ax = cx + 270
    d.line((ax, cy - 160, ax, cy + 80), fill=T["main"], width=6)
    d.polygon([(ax, cy - 180), (ax - 18, cy - 150), (ax + 18, cy - 150)], fill=T["main"])
    d.polygon([(ax, cy + 100), (ax - 18, cy + 70), (ax + 18, cy + 70)], fill=T["main"])
    chip(d, ax, cy - 250, "앞뒤", font("Bold", 32), T["main"], WHITE, h=56)
    y = 950
    for lab, col, t in (("좌우", T["orange"], "오른쪽·왼쪽 보드가 달라졌나"), ("앞뒤", T["main"], "파울라인 쪽으로 더 갔나, 덜 갔나")):
        d.rounded_rectangle((90, y, W - 90, y + 110), radius=26, fill=T["soft"])
        chip(d, 190, y + 26, lab, font("Bold", 32), col, WHITE, h=58)
        d.text((290, y + 32), t, font=font("SemiBold", 36), fill=T["ink"])
        y += 130
    footer(d); return img


def bars(d, y, rows, vmax, unit_w):
    for lab, v, col in rows:
        d.text((110, y + 10), lab, font=font("Bold", 38), fill=col)
        x = 330
        d.rounded_rectangle((x, y, x + v / vmax * unit_w, y + 60), radius=20, fill=col)
        d.text((x + v / vmax * unit_w + 22, y - 4), f"{v:.3f}", font=font("Black", 56), fill=col)
        y += 80
    return y


def prints(d, cx, cy, offs, col):
    for dx, dy in offs:
        shoe(d, cx + dx, cy + dy, 1.3, None, outline=col)


# 5. 결과 1: 좌우
def s_lr():
    img, d = base()
    head(d, "앞발이 좌우로 흔들린 정도", "*엘리트*는 매번 비슷한 보드였어요")
    x0, x1, y0, y1 = 90, W - 90, 320, 700
    for i, (lab, offs, col) in enumerate((("엘리트", [(-10, 6), (8, -14), (-3, 18), (11, 3)], T["main"]),
                                          ("아마추어", [(-50, 10), (34, -16), (-16, 24), (54, 0)], T["light"]))):
        bx0 = x0 + i * (x1 - x0) / 2 + 10; bx1 = bx0 + (x1 - x0) / 2 - 20
        boards(d, bx0, y0, bx1, y1, n=7)
        prints(d, (bx0 + bx1) / 2, (y0 + y1) / 2 + 20, offs, col if i == 0 else (90, 110, 170))
        chip(d, (bx0 + bx1) / 2, y0 - 28, lab, font("Bold", 32), col, WHITE, h=58)
    ctext(d, W / 2, y1 + 14, "그림은 이해를 돕는 모식도예요", font("Medium", 26), T["gray"])
    d.rounded_rectangle((90, 780, W - 90, 1040), radius=28, fill=WHITE, outline=T["line"], width=3)
    ctext(d, W / 2, 806, "좌우 흔들림 값 (작을수록 일정해요)", font("SemiBold", 32), T["ink"])
    bars(d, 870, [("엘리트", 0.013, T["main"]), ("아마추어", 0.019, T["light"])], 0.019, 420)
    note_box(d, 1080, "엘리트가 *약 3분의 1 작았어요.*\n원문에 단위가 없어 숫자를 그대로 옮겼어요.", 170, font("SemiBold", 34))
    footer(d); return img


# 6. 결과 2: 30명 전체
def s_corr():
    img, d = base()
    head(d, "30명 전체로 봐도 같았어요", "*좌우가 일정할수록* 점수가 높은 편")
    x0, y0, x1, y1 = 240, 340, W - 160, 820
    d.line((x0, y1, x1, y1), fill=T["gray"], width=3); d.line((x0, y0, x0, y1), fill=T["gray"], width=3)
    import random
    rnd = random.Random(10)
    for i in range(30):
        t = i / 29
        px = x0 + 30 + t * (x1 - x0 - 60); py = y0 + 30 + t * (y1 - y0 - 60) + rnd.uniform(-120, 120)
        py = min(max(py, y0 + 14), y1 - 14)
        d.ellipse((px - 11, py - 11, px + 11, py + 11), fill=T["main"])
    d.line((x0 + 30, y0 + 30, x1 - 30, y1 - 30), fill=T["orange"], width=4)
    ctext(d, (x0 + x1) / 2, y1 + 14, "앞발 좌우 흔들림 →", font("Medium", 30), T["gray"])
    d.text((x0 - 170, y0 + 10), "평균 점수", font=font("Medium", 30), fill=T["gray"])
    d.text((x0 - 130, y0 + 50), "↑", font=font("Medium", 30), fill=T["gray"])
    ctext(d, W / 2, 880, "점 하나가 볼러 한 명이에요 (이해를 돕는 모식도)", font("Medium", 26), T["gray"])
    note_box(d, 950, "앞발이 매번 같은 보드에 놓인 볼러일수록\n평균 점수가 *높은 편*이었어요.", 170, font("SemiBold", 36))
    rc(d, 1160, "딱 맞아떨어지는 관계는 아니고,\n중간 정도의 경향이 보였다는 뜻이에요.", font("Medium", 30), 46, T["gray"])
    footer(d); return img


# 7. 결과 3: 앞뒤
def s_ap():
    img, d = base()
    head(d, "파울라인까지 미끄러지는 거리는", "*엘리트*가 더 들쭉날쭉했어요")
    paste_c(img, art("07_stop", h=430, w=700), W / 2, 300)
    d.rounded_rectangle((90, 790, W - 90, 1000), radius=28, fill=WHITE, outline=T["line"], width=3)
    rc(d, 822, "앞뒤 방향은 좌우와 반대였어요.\n앞뒤가 들쭉날쭉한 볼러일수록\n*점수도 높은 편*이었어요.", font("SemiBold", 38), 52, T["ink"], hl=T["main"])
    note_box(d, 1050, "앞뒤 흔들림은 꼭\n*나쁜 신호가 아니었어요.*", 170, font("SemiBold", 36))
    footer(d); return img


# 8. 결과 4: 속도
def s_speed():
    img, d = base()
    head(d, "공이 손을 떠나는 속도도 쟀더니", "*빠른 볼러*일수록 점수가 높은 편")
    a = art("09_explain", h=420, w=360); img.paste(a, (70, 320), a)
    y = 340
    for h, t in (("공이 빠르면", "평균 점수도 높은 편"), ("공이 빠르면", "앞발도 더 빠르게 움직여요")):
        x = 460
        d.rounded_rectangle((x, y, W - 80, y + 180), radius=26, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, y, x + 16, y + 180), radius=8, fill=T["main"])
        d.text((x + 40, y + 28), h, font=font("Bold", 38), fill=T["main"])
        d.text((x + 40, y + 92), t, font=font("SemiBold", 34), fill=T["ink"])
        y += 210
    note_box(d, 860, "연구진은 이 빠른 속도 때문에\n*앞뒤 위치가 흔들린다*고 봤어요.", 170, font("SemiBold", 36))
    rc(d, 1080, "다만 공을 빠르게 던져서 점수가 오른 건지는\n이 연구로 알 수 없어요.", font("Medium", 32), 50, T["gray"])
    footer(d); return img


# 9. 연구진의 해석
def s_why():
    img, d = base()
    rc(d, 100, "잘 치는 볼러는 어떻게 맞출까요?", font("ExtraBold", 54), 76, T["main"])
    steps = [("1", "공을 빠르게 던지면 스텝도 빨라져요"),
             ("2", "파울라인을 넘지 않으려고"),
             ("", "멈추는 자리를 그때그때 맞춰요"),
             ("3", "대신 좌우 보드는 매번 지켜요")]
    y = 250
    for n, t in steps:
        if n:
            d.ellipse((110, y, 180, y + 70), fill=T["main"])
            ctext(d, 145, y + 10, n, font("Bold", 40), WHITE)
        f = font("SemiBold", 40); assert d.textlength(t, font=f) < W - 330, t
        d.text((210, y + 8), t, font=f, fill=T["ink"])
        y += 100 if n != "2" else 70
    rc(d, 700, "앞뒤는 조금 달라져도", font("Medium", 44), 62, T["ink"])
    rc(d, 768, "*좌우는 같은 보드*를 지켜요", font("ExtraBold", 58), 80, T["main"], mark=T["mark"])
    note_box(d, 920, "직접 잰 결과가 아니라 *연구진의 해석*이에요.", 120, font("SemiBold", 36))
    rc(d, 1090, "연구진은 연습 때 어프로치에 표시를 두고\n발 위치를 맞춰 보라고 권했어요.", font("Medium", 32), 50, T["gray"])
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
    y = sec(y, "결과", ["엘리트는 앞발이 매번 비슷한 보드", "좌우가 일정할수록 점수 높은 편", "멈추는 거리는 엘리트가 더 들쭉날쭉", "공이 빠를수록 점수 높은 편"], T["soft"])
    y = sec(y, "연구 시사점", ["던진 뒤 앞발이 멈춘 보드 번호 보기", "파울라인 거리보다 좌우 보드 먼저", "연습 때 어프로치에 표시 두고 맞추기"], T["main"])
    y = sec(y, "한계", ["볼러 30명, 한 사람당 4구 분석", "발 때문에 점수가 오른 건지는 모름", "오일 상태·볼 종류는 다루지 않음"], T["soft"])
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
