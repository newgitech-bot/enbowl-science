"""EP.12 카드뉴스: 연속 스트라이크는 다음 프레임을 바꿀까 (Yaari & David, 2012, PLoS ONE)
등장인물: 사람 4인방 중 동호인·연구원·코치 / 색: 와인 + 하늘색 마킹
python scripts/cards/ep12.py posts/2026-12-07-EP12/cards
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card2 import W, H, rich_center, font
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
G = os.path.join(ROOT, "assets/gpt/ep12/")
T = {"main": (138, 28, 59), "mark": (191, 227, 255), "accent": (176, 220, 255), "ink": (30, 24, 30),
     "bg": (251, 250, 250), "gray": (124, 118, 124), "line": (232, 214, 220), "soft": (248, 234, 238),
     "light": (214, 160, 176), "sky": (70, 140, 210), "wood": (240, 222, 188)}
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
    """테두리와 이어진 흰 배경만 지운다(흰·연회색 옷은 남김)."""
    import numpy as np
    from scipy import ndimage
    im = im.convert("RGBA"); a = np.asarray(im).astype(np.int16)
    rgb = a[..., :3]
    white = (rgb.min(axis=2) > 236) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 14)
    lab, _ = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8)))
    out = Image.fromarray(np.dstack([a[..., :3].astype(np.uint8), alpha]), "RGBA")
    bb = out.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    return out.crop(bb) if bb else out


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


def frame_row(d, cx, y, seq, size=64, gap=12, on=None, off=None):
    """프레임 결과 줄: 1 = 스트라이크(채운 칸), 0 = 아님(빈 칸)."""
    n = len(seq); tw = n * size + (n - 1) * gap; x = cx - tw / 2
    for v in seq:
        if v:
            d.rounded_rectangle((x, y, x + size, y + size), radius=12, fill=on or T["main"])
            d.line((x + 16, y + 16, x + size - 16, y + size - 16), fill=WHITE, width=6)
            d.line((x + size - 16, y + 16, x + 16, y + size - 16), fill=WHITE, width=6)
        else:
            d.rounded_rectangle((x, y, x + size, y + size), radius=12, fill=WHITE, outline=off or T["light"], width=4)
        x += size + gap


# 1. 표지
def s_cover():
    im = Image.open(G + "01_cover.png").convert("RGBA")
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    top = 110; img = im.crop((0, top, W, top + H))
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * max(0, (y - H * 0.52) / (H * 0.48)) ** 1.0 * 0.95))
    shade = Image.new("RGBA", (W, H), (52, 10, 24, 255)); shade.putalpha(grad.resize((W, H)))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    ctext(d, W / 2, H - 362, "@enbowl_korea", font("Medium", 26), (240, 220, 228))
    f = font("ExtraBold", 66); y = H - 310
    for line in ["연속 스트라이크 다음 프레임,", "*직전 결과에 끌려갈까요?*"]:
        segs = [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]
        w = sum(d.textlength(p, font=f) for p, _ in segs); assert w <= MAXW, (line, w)
        x = (W - w) / 2
        for p, h in segs:
            d.text((x, y), p, font=f, fill=T["accent"] if h else WHITE, stroke_width=2, stroke_fill=(40, 6, 18))
            x += d.textlength(p, font=f)
        y += 88
    ctext(d, W / 2, y + 22, "PBA 프로 41,966게임 분석 (PLoS ONE, 2012)", font("Medium", 32), (244, 228, 234))
    return img.convert("RGB")


# 2. 질문
def s_question():
    img, d = base()
    rc(d, 100, "스트라이크가 서너 번 이어지면\n다음 프레임도 들어갈 것 같아요", font("SemiBold", 46), 66, T["ink"])
    f = font("Bold", 34)
    for cx, y, t in ((W * 0.29, 290, "흐름을 탄다?"), (W * 0.71, 290, "프레임마다 따로?")):
        tw = d.textlength(t, font=f)
        d.rounded_rectangle((cx - tw / 2 - 34, y, cx + tw / 2 + 34, y + 76), radius=38, fill=WHITE, outline=T["main"], width=3)
        d.text((cx - tw / 2, y + 18), t, font=f, fill=T["main"])
    paste_c(img, art("02_hot", h=600, w=860), W / 2, 410)
    rc(d, 1080, "PBA 프로 기록으로\n*직전 결과의 영향*을 확인한 연구가 있어요.", font("Bold", 44), 66, T["ink"], mark=T["mark"])
    footer(d); return img


# 3. 연구 자료
def s_data():
    img, d = base()
    rc(d, 100, "PBA가 공개한 10년 치 기록", font("ExtraBold", 56), 78, T["main"])
    ctext(d, W / 2, 190, "2002~2011년 프레임별 점수 기록", font("Medium", 34), T["gray"])
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2
    for i, (hd, a, b, col) in enumerate([("전체 기록", "374명", "47,653게임", T["light"]),
                                         ("분석한 기록", "100명", "41,966게임", T["main"])]):
        x = xs + i * (bw + gap); yy = 270
        d.rounded_rectangle((x, yy, x + bw, yy + 300), radius=28, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, yy, x + bw, yy + 80), radius=28, fill=col); d.rectangle((x, yy + 50, x + bw, yy + 80), fill=col)
        ctext(d, x + bw / 2, yy + 18, hd, font("Bold", 36), WHITE)
        ctext(d, x + bw / 2, yy + 105, a, font("Black", 90), col if i else (180, 120, 140))
        ctext(d, x + bw / 2, yy + 225, b, font("SemiBold", 36), T["ink"])
    ctext(d, W / 2, 600, "기록이 가장 많은 상위 100명만 골랐어요", font("Medium", 30), T["gray"])
    a = art("03_tablet", h=470, w=470); paste_c(img, a, W * 0.28, 660)
    x = W * 0.71
    ctext(d, x, 720, "프레임 수", font("SemiBold", 34), T["ink"])
    ctext(d, x, 770, "459,423", font("Black", 84), T["main"])
    ctext(d, x, 900, "평균 스트라이크 비율", font("SemiBold", 34), T["ink"])
    ctext(d, x, 950, "57.9%", font("Black", 84), T["main"])
    note_box(d, 1140, "프레임마다 *스트라이크인지 아닌지*만 봤어요.", 110, font("SemiBold", 36))
    footer(d); return img


# 4. 분석 방법: 섞어 보기
def s_shuffle():
    img, d = base()
    head(d, "실제 기록의 순서를 10만 번 섞어", "*섞은 기록*과 비교했어요")
    a = art("04_shuffle", h=370, w=520); paste_c(img, a, W / 2, 290)
    ctext(d, W / 2, 680, "실제 기록", font("Bold", 32), T["main"])
    frame_row(d, W / 2, 730, [1, 1, 1, 0, 1, 1, 0, 0, 1, 1])
    ctext(d, W / 2, 820, "순서를 섞은 기록", font("Bold", 32), T["gray"])
    frame_row(d, W / 2, 870, [1, 0, 1, 1, 0, 1, 1, 1, 0, 1], on=(176, 160, 168))
    ctext(d, W / 2, 950, "칸 그림은 이해를 돕는 예시예요", font("Medium", 26), T["gray"])
    rc(d, 1010, "실제 기록에서 스트라이크가 *더 몰려 나오면*\n흐름이 있다는 뜻이에요.", font("SemiBold", 36), 54, T["ink"], hl=T["main"])
    f = font("Bold", 30); labs = ["한 게임", "한 대회", "한 시즌", "경력 전체"]; cw = 200; g = 20
    x0 = (W - (cw * 4 + g * 3)) / 2
    for i, t in enumerate(labs):
        cx = x0 + i * (cw + g) + cw / 2
        chip(d, cx, 1150, t, f, T["soft"], T["main"], h=58)
    ctext(d, W / 2, 1222, "네 단위로 나눠서 봤어요", font("Medium", 28), T["gray"])
    footer(d); return img


# 5. 결과 1: 한 게임 안
def s_ingame():
    img, d = base()
    head(d, "한 게임 안에서는", "스트라이크가 *몰려 나오지 않았어요*")
    paste_c(img, art("05_miss", h=520, w=700), W / 2, 300)
    d.rounded_rectangle((90, 860, W - 90, 1060), radius=28, fill=WHITE, outline=T["line"], width=3)
    rc(d, 892, "직전 프레임이 스트라이크든 아니든\n다음 프레임 결과는\n*섞은 기록과 다르지 않았어요.*", font("SemiBold", 38), 50, T["ink"], hl=T["main"])
    note_box(d, 1100, "방금 친 스트라이크가 다음 스트라이크를\n불러온다는 *증거는 없었어요.*", 170, font("SemiBold", 35))
    footer(d); return img


# 6. 결과 2: 단위별
def s_levels():
    img, d = base()
    head(d, "단위를 넓히면 달랐어요", "*대회·시즌·경력*에서는 몰려 나왔어요")
    rows = [("한 게임", False), ("한 대회", True), ("한 시즌", True), ("경력 전체", True)]
    y = 330
    for lab, hot in rows:
        col = T["main"] if hot else (176, 160, 168)
        d.rounded_rectangle((90, y, W - 90, y + 130), radius=26, fill=WHITE, outline=col, width=4)
        d.text((140, y + 38), lab, font=font("Bold", 44), fill=T["ink"])
        chip(d, W - 300, y + 34, "몰려 나옴" if hot else "차이 없음", font("Bold", 34), col, WHITE, pad=30, h=62)
        y += 160
    note_box(d, 990, "같은 선수라도 스트라이크가 *잘 나오는 게임*과\n*안 나오는 게임*이 뚜렷하게 갈렸어요.", 170, font("SemiBold", 35))
    rc(d, 1190, "한 게임 단위만 통계적으로 의미 있는 차이가 없었어요.", font("Medium", 30), 46, T["gray"])
    footer(d); return img


# 7. 결과 3: 9·10프레임
def s_late():
    img, d = base()
    head(d, "1~8프레임에 스트라이크가 많았던 게임일수록", "*9·10프레임* 스트라이크 비율도 높은 편")
    x0, y0, x1, y1 = 220, 360, W - 140, 820
    d.line((x0, y1, x1, y1), fill=T["gray"], width=3); d.line((x0, y0, x0, y1), fill=T["gray"], width=3)
    n = 8
    for i in range(n + 1):
        t = i / n
        px = x0 + 40 + t * (x1 - x0 - 80)
        hgt = 60 + t * (y1 - y0 - 120) + (18 if i in (3, 6) else -10 if i in (4,) else 0)
        d.rounded_rectangle((px - 22, y1 - hgt, px + 22, y1), radius=8, fill=T["main"])
        ctext(d, px, y1 + 12, str(i), font("Medium", 26), T["gray"])
    ctext(d, (x0 + x1) / 2, y1 + 56, "1~8프레임 스트라이크 수", font("Medium", 30), T["gray"])
    d.text((70, y0 - 10), "9·10프레임", font=font("Medium", 28), fill=T["gray"])
    d.text((70, y0 + 28), "스트라이크", font=font("Medium", 28), fill=T["gray"])
    d.text((70, y0 + 66), "비율 ↑", font=font("Medium", 28), fill=T["gray"])
    ctext(d, W / 2, 935, "막대는 경향을 보여 주는 모식도예요", font("Medium", 26), T["gray"])
    note_box(d, 1000, "대부분의 선수에게서 보인 *경향*이에요.\n선수마다 기록이 적어 들쭉날쭉했어요.", 170, font("SemiBold", 35))
    footer(d); return img


# 8. 결과 4: 1·2프레임
def s_gauge():
    img, d = base()
    head(d, "한 게임 안에서 프레임별로 보면", "*1·2프레임* 스트라이크 비율이 낮았어요")
    a = art("07_gauge", h=470, w=380); img.paste(a, (60, 330), a)
    x0, y1 = 470, 760
    vals = [0.55, 0.75, 1, 1, 1, 1, 1, 1, 1, 1]
    for i, v in enumerate(vals):
        x = x0 + i * 54
        hgt = 330 * v
        d.rounded_rectangle((x, y1 - hgt, x + 40, y1), radius=8, fill=T["sky"] if i < 2 else T["light"])
        ctext(d, x + 20, y1 + 12, str(i + 1), font("Medium", 26), T["gray"])
    ctext(d, x0 + 260, y1 + 56, "프레임", font("Medium", 28), T["gray"])
    ctext(d, x0 + 260, 380, "모식도", font("Medium", 26), T["gray"])
    note_box(d, 900, "연구진은 직전 투구의 감각을 근육이 잠깐 기억해\n*다음 투구를 맞춰 가는 과정*일 수 있다고 봤어요.", 170, font("SemiBold", 33))
    rc(d, 1110, "직접 잰 것이 아니라 연구진이 내놓은 설명이에요.", font("Medium", 30), 46, T["gray"])
    footer(d); return img


# 9. 연구진의 해석과 할 일
def s_why():
    img, d = base()
    rc(d, 90, "연속 스트라이크가 흐름처럼 보이는 이유", font("ExtraBold", 48), 70, T["main"])
    d.rounded_rectangle((90, 180, W - 90, 400), radius=28, fill=T["soft"])
    rc(d, 206, "연구진은 방금 친 스트라이크 덕분이 아니라\n*게임마다 스트라이크 비율이 오르내리기*\n때문으로 봤어요.", font("SemiBold", 36), 56, T["ink"], hl=T["main"])
    rc(d, 420, "대회 16강 이후 경기만 봐도 결과가 같았어요.", font("Medium", 30), 46, T["gray"])
    a = art("09_coach", h=400, w=760); paste_c(img, a, W / 2, 490)
    bw = 430; gap = 40; xs = (W - bw * 2 - gap) / 2
    for i, (h, t) in enumerate((("한 프레임 놓쳐도", "평소 루틴대로\n다음 투구하기"), ("스트라이크가 계속 줄면", "그때 라인이나\n볼 조정 고민하기"))):
        x = xs + i * (bw + gap); y = 930
        d.rounded_rectangle((x, y, x + bw, y + 250), radius=26, fill=WHITE, outline=T["line"], width=3)
        d.rounded_rectangle((x, y, x + bw, y + 16), radius=8, fill=T["main"])
        f = font("Bold", 36); assert d.textlength(h, font=f) < bw - 40, h
        ctext(d, x + bw / 2, y + 44, h, f, T["main"])
        yy = y + 120
        for ln in t.split("\n"):
            ctext(d, x + bw / 2, yy, ln, font("SemiBold", 34), T["ink"]); yy += 50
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
    y = sec(y, "결과", ["한 게임 안: 스트라이크 몰림 없음", "대회·시즌·경력: 몰림 있음", "1·2프레임 스트라이크 비율 낮음"], T["soft"])
    y = sec(y, "연구 시사점", ["한 프레임 놓쳐도 루틴 그대로", "스트라이크가 계속 줄면 라인·볼 조정"], T["main"])
    y = sec(y, "한계", ["PBA 프로, 공개된 상위 라운드 기록", "오일 상태·볼 종류는 분석 안 함", "비율이 오르내린 이유는 못 밝힘"], T["soft"])
    a = art("10_team", h=1290 - y - 20, w=520); paste_c(img, a, W / 2, y)
    f = font("Regular", 22)
    ctext(d, W / 2, H - 52, "출처: Yaari & David (2012), PLoS ONE 7(1): e30112", f, T["gray"])
    return img


SLIDES = [s_cover, s_question, s_data, s_shuffle, s_ingame, s_levels, s_late, s_gauge, s_why, s_summary]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ep12"
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        fn().save(f"{out}/{i:02d}.jpg", quality=92)
    ims = [Image.open(f"{out}/{i:02d}.jpg").resize((324, 405)) for i in range(1, len(SLIDES) + 1)]
    sh = Image.new("RGB", (334 * 5 + 10, 415 * 2 + 10), "white")
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 5) * 334, 10 + (i // 5) * 415))
    sh.save(os.environ.get("SHEET", "ep12_sheet.jpg"), quality=90)
