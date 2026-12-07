"""EP.14 카드뉴스: 볼 움직임을 가장 크게 바꾸는 볼 성질 (USBC 볼 모션 연구, 2008)
등장인물: 사람 4인방 중 프로·연구원 + 볼 캐릭터 둘(거친 보라 볼, 매끈한 청록 볼) / 색: 딥 퍼플 + 레몬 마킹
python scripts/cards/ep14.py posts/2026-12-10-EP14/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from ep12 import key_white
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep14/")
T = {"main": (75, 46, 131), "mark": (255, 228, 92), "accent": (255, 228, 92), "ink": (28, 24, 36),
     "bg": (251, 251, 252), "gray": (122, 118, 132), "line": (222, 214, 236), "soft": (242, 237, 250),
     "light": (170, 152, 204), "teal": (63, 167, 160), "tealsoft": (226, 243, 241)}
WHITE = (255, 255, 255)
MAXW = W - 120


def base():
    img = Image.new("RGB", (W, H), T["bg"]); return img, ImageDraw.Draw(img)


def footer(d):
    f = font("Medium", 22); t = "@enbowl_korea"
    d.text((W / 2 - d.textlength(t, font=f) / 2, H - 52), t, font=f, fill=(170, 170, 182))


def ctext(d, x, y, t, f, col):
    w = d.textlength(t, font=f)
    assert w <= MAXW, f"글자 넘침: {t} ({w:.0f}px)"
    d.text((x - w / 2, y), t, font=f, fill=col)


def rc(d, y, text, f, lh, col, hl=None, mark=None):
    for line in text.split("\n"):
        w = d.textlength(line.replace("*", ""), font=f)
        assert w <= MAXW, f"글자 넘침: {line} ({w:.0f}px)"
    return rich_center(d, y, text, f, lh, col, hl=hl, mark=mark)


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


# 1. 표지
def s_cover():
    im = Image.open(G + "01_cover.png").convert("RGBA")
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    top = 40; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.55) / (H * 0.45)) * 0.95))
    shade = Image.new("RGBA", (W, H), (36, 20, 66, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, H - 362, "@enbowl_korea", font("Medium", 26), (232, 224, 246))
    f = font("ExtraBold", 66); y = H - 310
    for line in ["볼 움직임을 가장 크게 바꾸는 건", "*코어일까요, 표면일까요?*"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(30, 14, 56))
            x += d.textlength(p, font=f)
        y += 88
    ctext(d, W / 2, y + 22, "미국볼링협회(USBC) 볼 모션 연구 (2008)", font("Medium", 32), (238, 232, 248))
    return img.convert("RGB")


# 2. 질문
def s_question():
    img, d = base()
    rc(d, 100, "코어 숫자는 비슷한데\n던져 보면 반응이 다른 볼이 있어요", font("SemiBold", 46), 66, T["ink"])
    f = font("Bold", 34)
    for cx, t, col in ((W * 0.29, "표면(커버스톡)?", T["main"]), (W * 0.71, "코어(RG·디퍼렌셜)?", T["teal"])):
        tw = d.textlength(t, font=f)
        d.rounded_rectangle((cx - tw / 2 - 30, 290, cx + tw / 2 + 30, 366), radius=38, fill=WHITE, outline=col, width=3)
        d.text((cx - tw / 2, 308), t, font=f, fill=col)
    paste_c(img, art("02_vs", h=620, w=900), W / 2, 400)
    rc(d, 1080, "어느 쪽이 볼 움직임을 더 크게 바꾸는지\n*볼 성질 18가지*를 한꺼번에 비교한 연구가 있어요.", font("Bold", 40), 62, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 용어
def s_terms():
    img, d = base()
    rc(d, 90, "볼은 겉껍질과 속으로 나뉘어요", font("ExtraBold", 56), 78, T["main"])
    cx, cy, r = 300, 520, 230
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=T["main"])
    r2 = r - 44
    d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=T["tealsoft"])
    d.rounded_rectangle((cx - 56, cy - 120, cx + 56, cy + 120), radius=56, fill=T["teal"])
    d.ellipse((cx - 80, cy - 150, cx + 80, cy - 30), fill=T["teal"])
    lx = 580
    d.line((cx + 160, cy - 150, lx - 20, cy - 150), fill=T["main"], width=4)
    d.text((lx, cy - 186), "커버스톡", font=font("ExtraBold", 46), fill=T["main"])
    d.text((lx, cy - 126), "볼 겉껍질", font=font("Medium", 32), fill=T["gray"])
    d.line((cx + 60, cy + 60, lx - 20, cy + 60), fill=T["teal"], width=4)
    d.text((lx, cy + 24), "코어", font=font("ExtraBold", 46), fill=T["teal"])
    d.text((lx, cy + 84), "볼 속 무게 덩어리", font=font("Medium", 32), fill=T["gray"])
    ctext(d, cx, cy + r + 20, "모식도", font("Medium", 26), T["gray"])
    rows = [("표면 성질", "표면 거칠기 · 마찰계수 · 오일 흡수 속도", T["main"]),
            ("코어 성질", "RG · 디퍼렌셜", T["teal"])]
    y = 850
    for k, v, col in rows:
        d.rounded_rectangle((90, y, W - 90, y + 96), radius=24, fill=WHITE, outline=col, width=3)
        d.text((130, y + 26), k, font=font("Bold", 36), fill=col)
        f = font("SemiBold", 32); assert d.textlength(v, font=f) < W - 420, v
        d.text((340, y + 30), v, font=f, fill=T["ink"])
        y += 120
    rc(d, 1110, "RG: 무게가 볼 중심에서 얼마나 떨어져 있는지\n디퍼렌셜: 축 방향에 따라 RG가 다른 정도", font("Medium", 32), 50, T["gray"])
    footer(d); return img


# 4. 연구 방법
def s_method():
    img, d = base()
    head(d, "사람 대신 투구 로봇 '해리'가", "*같은 조건으로* 던졌어요")
    paste_c(img, art("03_robot", h=400, w=920), W / 2, 290)
    vals = [("시속 17마일", "약 27km"), ("1분에 275바퀴", "회전"), ("축 기울기", "13도"), ("축 회전", "55도")]
    bw = 210; g = 16; x0 = (W - (bw * 4 + g * 3)) / 2
    for i, (a, b) in enumerate(vals):
        x = x0 + i * (bw + g); y = 730
        d.rounded_rectangle((x, y, x + bw, y + 130), radius=22, fill=T["soft"])
        f = font("Bold", 30); assert d.textlength(a, font=f) < bw - 16, a
        ctext(d, x + bw / 2, y + 26, a, f, T["main"])
        ctext(d, x + bw / 2, y + 74, b, font("SemiBold", 30), T["ink"])
    ctext(d, W / 2, 878, "상급 볼러를 흉내 낸 설정이에요", font("Medium", 28), T["gray"])
    note_box(d, 950, "1단계 볼 *30여 개*, 2단계 볼 *22개*\n볼마다 *8번* 던진 평균을 썼어요.", 170, font("SemiBold", 36))
    rc(d, 1150, "레인에 깐 센서 23개로\n훅이 꺾이는 지점, 휘는 구간 길이 등을 쟀어요.", font("Medium", 32), 48, T["gray"])
    footer(d); return img


# 5. 결과 1: 순위
def s_rank():
    img, d = base()
    head(d, "볼 움직임에 영향이 큰 다섯 가지는", "모두 *커버스톡 성질*이었어요")
    rows = ["표면 거칠기 Ra", "레인 위 마찰계수", "표면 거칠기 Rs", "마른 레인 마찰계수", "오일 흡수 속도"]
    y = 310
    for i, t in enumerate(rows, 1):
        d.rounded_rectangle((110, y, W - 110, y + 104), radius=26, fill=T["main"] if i == 1 else WHITE, outline=T["main"], width=3)
        d.ellipse((136, y + 18, 204, y + 86), fill=T["mark"] if i == 1 else T["soft"])
        ctext(d, 170, y + 26, str(i), font("Black", 40), T["main"])
        d.text((236, y + 28), t, font=font("Bold", 40), fill=WHITE if i == 1 else T["ink"])
        y += 122
    d.rounded_rectangle((110, y + 14, W - 110, y + 118), radius=26, fill=T["tealsoft"])
    d.text((150, y + 42), "그다음", font=font("Bold", 36), fill=T["teal"])
    d.text((330, y + 42), "RG · 전체 디퍼렌셜 (코어)", font=font("SemiBold", 36), fill=T["ink"])
    rc(d, y + 150, "2단계, 볼 성질 18가지를 비교한 순위예요.\n코어도 영향이 있지만 표면보다 뒤였어요.", font("Medium", 32), 50, T["gray"])
    footer(d); return img


# 6. 결과 2: Ra
def s_ra():
    img, d = base()
    head(d, "그중 가장 크게 앞선 건", "*표면 거칠기 Ra*")
    paste_c(img, art("04_rough", h=520, w=620), W / 2, 300)
    note_box(d, 870, "Ra는 볼 표면의 아주 작은 요철 높이를\n평균 낸 값이에요.", 170, font("SemiBold", 36))
    rc(d, 1080, "볼이 레인을 얼마나 붙잡는지는\n*표면 상태*에 크게 달려 있다는 뜻이에요.", font("Bold", 40), 62, T["ink"], mark=T["mark"])
    footer(d); return img


# 7. 결과 3: 종류 이름보다 잰 값
def s_type():
    img, d = base()
    head(d, "리액티브, 파티클 같은 커버스톡 종류는", "*영향이 가장 작았어요*")
    f = font("Bold", 38)
    for cx, t in ((W * 0.3, "리액티브"), (W * 0.7, "파티클")):
        chip(d, cx, 340, t, f, T["soft"], T["gray"], pad=40, h=76)
    ctext(d, W / 2, 470, "1단계에서 영향이 큰 세 가지", font("SemiBold", 36), T["ink"])
    rows = [("1", "마른 레인 마찰계수"), ("2", "오일 흡수 속도"), ("3", "RG")]
    y = 540
    for n, t in rows:
        d.rounded_rectangle((200, y, W - 200, y + 92), radius=24, fill=WHITE, outline=T["line"], width=3)
        d.text((240, y + 22), n, font=font("Black", 40), fill=T["main"])
        d.text((310, y + 24), t, font=font("Bold", 38), fill=T["ink"])
        y += 110
    note_box(d, 900, "종류 이름보다 *실제로 잰 마찰·흡수 값*이\n볼 움직임을 더 잘 설명했어요.", 170, font("SemiBold", 36))
    rc(d, 1110, "2단계에서는 표면 거칠기, 레인 위 마찰계수도\n직접 재서 비교에 더했어요.", font("Medium", 34), 52, T["gray"])
    footer(d); return img


# 8. 영향이 작았던 것
def s_small():
    img, d = base()
    head(d, "영향이 가장 작은 쪽이었던 것", "*지름 · 웨이트 · 환경*")
    paste_c(img, art("05_small", h=420, w=760), W / 2, 290)
    items = ["볼 지름", "탑·사이드 웨이트", "중간 디퍼렌셜", "습도 같은 환경 조건"]
    f = font("Bold", 34); y = 750
    for row in (items[:2], items[2:]):
        cxs = (W * 0.3, W * 0.7)
        for cx, t in zip(cxs, row):
            chip(d, cx, y, t, f, T["soft"], T["main"], pad=30, h=70)
        y += 90
    note_box(d, 960, "연구진은 이 값들이 이미 *규정으로 좁게 묶여*\n차이가 작게 나왔을 수 있다고 적었어요.", 170, font("SemiBold", 35))
    rc(d, 1160, "규정을 풀어도 된다는 뜻은 아니에요.", font("Medium", 32), 48, T["gray"])
    footer(d); return img


# 9. 해석과 할 일
def s_why():
    img, d = base()
    rc(d, 90, "연구진의 결론", font("ExtraBold", 52), 74, T["main"])
    d.rounded_rectangle((90, 180, W - 90, 380), radius=28, fill=T["soft"])
    rc(d, 208, "볼 움직임을 좌우하는 건 *커버스톡 성질*이에요.\nUSBC는 2009년 4월 1일부터\n볼 표면 거칠기 기준을 새로 적용했어요.", font("SemiBold", 35), 52, T["ink"], hl=T["main"])
    paste_c(img, art("06_pro", h=400, w=560), W / 2, 410)
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2
    for i, (h, t) in enumerate((("볼을 고를 때", "RG 숫자와 함께\n커버스톡·표면 확인"), ("반응이 달라졌을 때", "볼 바꾸기 전에\n표면 오일·닳음 점검"))):
        x = xs + i * (bw + gap); y = 850
        d.rounded_rectangle((x, y, x + bw, y + 250), radius=26, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, y, x + bw, y + 16), radius=8, fill=T["main"])
        f = font("Bold", 36); assert d.textlength(h, font=f) < bw - 40, h
        ctext(d, x + bw / 2, y + 44, h, f, T["main"])
        yy = y + 120
        for ln in t.split("\n"):
            ctext(d, x + bw / 2, yy, ln, font("SemiBold", 34), T["ink"]); yy += 50
    rc(d, 1130, "두 번째는 결과를 레인에 옮긴 제안이에요.\n연구가 직접 잰 내용은 아니에요.", font("Medium", 28), 42, T["gray"])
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
    y = sec(y, "결과", ["영향 큰 다섯 가지 모두 커버스톡", "1위는 표면 거칠기 Ra", "지름·웨이트·환경은 영향 작음"], T["soft"])
    y = sec(y, "연구 시사점", ["볼 고를 때 표면까지 확인", "반응 바뀌면 표면 상태부터 점검"], T["main"])
    y = sec(y, "한계", ["로봇 한 가지 설정으로만 투구", "주로 한 레인·짧은 오일 패턴", "2008년 볼, 기술 보고서"], T["soft"])
    a = art("07_team", h=1290 - y - 20, w=640); paste_c(img, a, W / 2, y)
    f = font("Regular", 22)
    ctext(d, W / 2, H - 52, "출처: Stremmel, Ridenour & Sterbenz (2008), USBC Ball Motion Study", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_terms, s_method, s_rank, s_ra, s_type, s_small, s_why, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep14"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep14_sheet.jpg"), quality=90)
