"""새해 해돋이 풍경 도구 (EP.27): 깎인 산, 스스로 빛나는 볼링공 해, 운해, 하늘, 빛줄기.
산·볼·캐릭터는 Cycles 로 그리고(투명 배경, 색 + 위치 패스 EXR), 하늘·운해·빛 번짐은 이 파일이 위치 패스를 보고 합성한다.
Cycles 볼륨은 CPU 에서 느리고 거칠어서, 운해는 numba 로 짠 광선 추적(ray marching)을 쓴다.
"""
import math

import numpy as np
from numba import njit, prange

TAU = 2 * math.pi


# ---------------- 노이즈·지형 ----------------
def _hash(ix, iy, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFFFFFF


def perlin2(x, y, seed=0):
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)

    def g(dx, dy):
        a = _hash(ix + dx, iy + dy, seed) / 4294967296.0 * TAU
        return np.cos(a) * (fx - dx) + np.sin(a) * (fy - dy)
    a = g(0, 0) * (1 - ux) + g(1, 0) * ux
    b = g(0, 1) * (1 - ux) + g(1, 1) * ux
    return (a * (1 - uy) + b * uy) * 1.4


def fbm(x, y, seed=0, octv=5):
    s, a, f = 0, 0.5, 1.0
    for o in range(octv):
        s = s + a * perlin2(x * f, y * f, seed + o * 17); a *= 0.5; f *= 2.03
    return s


def ridged(x, y, seed=0, octv=7, gain=0.52):
    s, a, f, prev = 0, 0.5, 1.0, 1.0
    for o in range(octv):
        n = (1 - np.abs(perlin2(x * f, y * f, seed + o * 31))) ** 2
        s = s + n * a * prev; prev = np.clip(n * 1.3, 0, 1); a *= gain; f *= 2.07
    return s


@njit(cache=True)
def erode(h, drops, seed, cap=5.0, er=0.35, dep=0.3, life=60):
    """물방울 침식. h 는 칸 단위 높이(칸 간격 = 1)."""
    np.random.seed(seed)
    H, W = h.shape
    for _ in range(drops):
        x = np.random.random() * (W - 3) + 1; y = np.random.random() * (H - 3) + 1
        dx = dy = 0.0; v = 1.0; w = 1.0; s = 0.0
        for _k in range(life):
            ix, iy = int(x), int(y)
            u, q = x - ix, y - iy
            a, b, c, d = h[iy, ix], h[iy, ix + 1], h[iy + 1, ix], h[iy + 1, ix + 1]
            gx = (b - a) * (1 - q) + (d - c) * q; gy = (c - a) * (1 - u) + (d - b) * u
            z = a * (1 - u) * (1 - q) + b * u * (1 - q) + c * (1 - u) * q + d * u * q
            dx = dx * 0.08 - gx * 0.92; dy = dy * 0.08 - gy * 0.92
            L = math.sqrt(dx * dx + dy * dy)
            if L < 1e-6:
                break
            dx /= L; dy /= L; x += dx; y += dy
            if x < 1 or y < 1 or x >= W - 2 or y >= H - 2:
                break
            jx, jy = int(x), int(y); u2, q2 = x - jx, y - jy
            z2 = (h[jy, jx] * (1 - u2) + h[jy, jx + 1] * u2) * (1 - q2) + (h[jy + 1, jx] * (1 - u2) + h[jy + 1, jx + 1] * u2) * q2
            dz = z2 - z
            c_ = max(-dz, 0.01) * v * w * cap
            if s > c_ or dz > 0:
                am = min(dz, s) if dz > 0 else (s - c_) * dep
                s -= am
            else:
                am = -min((c_ - s) * er, -dz)
                s -= am
            h[iy, ix] += am * (1 - u) * (1 - q); h[iy, ix + 1] += am * u * (1 - q)
            h[iy + 1, ix] += am * (1 - u) * q; h[iy + 1, ix + 1] += am * u * q
            v = math.sqrt(max(0.0, v * v - dz * 1.2)) if dz < 0 else v * 0.6
            v = min(v, 4.0); w *= 0.98
    return h


def soften(h, k=2):
    """침식이 남긴 자잘한 곰보를 지운다."""
    for _ in range(k):
        p = np.pad(h, 1, mode="edge")
        p = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        h = (p[:, :-2] + 2 * p[:, 1:-1] + p[:, 2:]) / 4
    return h


def mountain_map(seed, n=420, sharp=1.35, stretch=1.0, drops=130000):
    """가로·세로 -1~1, 높이 0~1 인 산 하나."""
    g = np.linspace(-1, 1, n)
    x, y = np.meshgrid(g, g)
    wx = x + 0.16 * fbm(x * 1.7, y * 1.7, seed + 5); wy = (y + 0.16 * fbm(x * 1.7 + 9, y * 1.7, seed + 6)) * stretch
    r = np.sqrt(wx ** 2 + wy ** 2)
    base = np.clip(1 - r, 0, 1) ** sharp
    rd = ridged(x * 1.6 + 3.1 * seed, y * 1.6, seed)
    h = base * (0.45 + 0.75 * rd) + 0.10 * np.clip(1 - r, 0, 1) * ridged(x * 5, y * 5, seed + 3, 5)
    h = h / h.max()
    k = n * 0.30
    h = soften(erode(h * k, drops, seed) / k)
    edge = np.clip((1 - np.maximum(np.abs(x), np.abs(y))) / 0.12, 0, 1)
    return h * edge - 0.12 * (1 - edge)


def ridge_map(seed, nx=520, ny=360, drops=170000):
    """x 방향으로 길게 뻗은 능선 벽. x -1~1, y -1~1, 능선 y=0 근처, 높이 0~1."""
    x, y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    ym = y + 0.10 * fbm(x * 3, y * 1.2, seed)
    base = np.clip(1 - np.abs(ym), 0, 1) ** 1.25
    prof = 0.80 + 0.30 * np.abs(x) ** 1.3 + 0.16 * fbm(x * 4.0, x * 0 + 2.2, seed + 9)
    rd = ridged(x * 4.2, y * 2.0, seed)
    h = base * prof * (0.62 + 0.5 * rd)
    k = ny * 0.34
    return soften(erode(h * k, drops, seed) / k)


# ---------------- 구름 무늬 (되풀이되는 3차원 노이즈) ----------------
@njit(parallel=True, cache=True)
def _worley(n, cells, px, py, pz):
    out = np.empty((n, n, n), np.float32)
    for i in prange(n):
        for j in range(n):
            for k in range(n):
                X, Y, Z = i / n * cells, j / n * cells, k / n * cells
                ci, cj, ck = int(X), int(Y), int(Z)
                m = 9.0
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        for c in range(-1, 2):
                            q = ((ci + a) % cells, (cj + b) % cells, (ck + c) % cells)
                            dx = ci + a + px[q] - X; dy = cj + b + py[q] - Y; dz = ck + c + pz[q] - Z
                            d = dx * dx + dy * dy + dz * dz
                            if d < m:
                                m = d
                out[i, j, k] = 1 - min(1.0, math.sqrt(m))
    return out


def cloud_tex(n=96, seed=4):
    r = np.random.default_rng(seed)
    s = 0; tot = 0
    for c, a in ((5, 0.55), (10, 0.28), (20, 0.17)):
        p = r.random((3, c, c, c))
        s = s + a * _worley(n, c, p[0], p[1], p[2]); tot += a
    s = s / tot
    lo, hi = np.percentile(s, 1), np.percentile(s, 99.5)
    return np.clip((s - lo) / (hi - lo), 0, 1).astype(np.float32)


@njit(fastmath=True, inline="always")
def _tx(T, x, y, z):
    n = T.shape[0]
    x = (x - math.floor(x)) * n; y = (y - math.floor(y)) * n; z = (z - math.floor(z)) * n
    i = int(x); j = int(y); k = int(z)
    u = x - i; v = y - j; w = z - k
    i %= n; j %= n; k %= n
    i2 = i + 1 if i + 1 < n else 0; j2 = j + 1 if j + 1 < n else 0; k2 = k + 1 if k + 1 < n else 0
    a = (T[i, j, k] * (1 - w) + T[i, j, k2] * w) * (1 - v) + (T[i, j2, k] * (1 - w) + T[i, j2, k2] * w) * v
    b = (T[i2, j, k] * (1 - w) + T[i2, j, k2] * w) * (1 - v) + (T[i2, j2, k] * (1 - w) + T[i2, j2, k2] * w) * v
    return a * (1 - u) + b * u


@njit(fastmath=True, inline="always")
def _dens(T, x, y, z, zb, zt, S, t, det, far=0.0):
    h = (z - zb) / (zt - zb)
    if h >= 1:
        return 0.0
    if h <= 0:
        return 1.0
    big = _tx(T, x / (S * 5.3) + 0.37, y / (S * 5.3) + 0.11, 0.3)
    shp = _tx(T, x / S + t * 0.004, y / S, z / S * 1.1 + t * 0.003)
    shp = shp * (1 - far) + 0.5 * far
    d = 0.42 * big + 0.62 * shp - (0.10 + 0.86 * h ** 1.15)
    if d > -0.12 and det:
        d -= 0.17 * (1 - _tx(T, x / S * 3.7, y / S * 3.7 - t * 0.01, z / S * 3.7))
    d *= 5.0
    return 0.0 if d <= 0 else (1.0 if d > 1 else d)


@njit(parallel=True, fastmath=True, cache=True)
def clouds(T, org, right, up, fwd, thx, thy, dist, sun, suncol, amb_t, amb_b, zb, zt, S, sig, tm, w, h, tmax, k_haze, seed):
    """운해. 돌려주는 값: (색 rgb 앞곱, 덮는 정도, 평균 거리)"""
    out = np.zeros((h, w, 5), np.float32)
    for j in prange(h):
        for i in range(w):
            sx = (2 * (i + 0.5) / w - 1) * thx; sy = (1 - 2 * (j + 0.5) / h) * thy
            dx = fwd[0] + right[0] * sx + up[0] * sy; dy = fwd[1] + right[1] * sx + up[1] * sy; dz = fwd[2] + right[2] * sx + up[2] * sy
            L = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= L; dy /= L; dz /= L
            tend = min(dist[j, i], tmax)
            t = 0.5
            if org[2] > zt:
                if dz >= -1e-5:
                    continue
                t = (zt - org[2]) / dz
            elif dz > 1e-5:
                tend = min(tend, (zt - org[2]) / dz)
            if t >= tend:
                continue
            cs = dx * sun[0] + dy * sun[1] + dz * sun[2]
            g = 0.72; ph1 = (1 - g * g) / (1 + g * g - 2 * g * cs) ** 1.5
            g = 0.25; ph2 = (1 - g * g) / (1 + g * g - 2 * g * cs) ** 1.5
            ph = 0.35 * min(ph1, 9.0) + 0.65 * ph2
            jit = (52.9829189 * ((0.06711056 * (i + seed * 5.588)) + 0.00583715 * (j + seed * 5.588)) % 1.0) % 1.0
            dt = 0.9 + t * 0.0055
            t += dt * jit
            tr = 1.0; r = gg = b = 0.0; tw = 0.0; ws = 0.0
            for _ in range(800):
                if t >= tend or tr < 0.012:
                    break
                dt = 0.9 + t * 0.0055
                x = org[0] + dx * t; y = org[1] + dy * t; z = org[2] + dz * t
                fa = min(0.8, max(0.0, (t - S * 8) / (S * 40)))
                d = _dens(T, x, y, z, zb, zt, S, tm, t < S * 14, fa)
                if d > 0.002:
                    # 해 쪽으로 몇 걸음 가서 그늘 재기
                    od = 0.0; ls = S * 0.035
                    for q in range(5):
                        dd = ls * (0.5 + q) * (1 + 0.55 * q)
                        od += _dens(T, x + sun[0] * dd, y + sun[1] * dd, z + sun[2] * dd, zb, zt, S, tm, False) * ls * (1 + 1.1 * q)
                    od *= sig * 0.8
                    li = math.exp(-od) * ph + 0.32 * math.exp(-od * 0.22)
                    hh = min(1.0, max(0.0, (z - zb) / (zt - zb)))
                    a = 1 - math.exp(-d * sig * min(dt, tend - t))
                    k = tr * a
                    r += k * (suncol[0] * li + amb_b[0] + (amb_t[0] - amb_b[0]) * hh)
                    gg += k * (suncol[1] * li + amb_b[1] + (amb_t[1] - amb_b[1]) * hh)
                    b += k * (suncol[2] * li + amb_b[2] + (amb_t[2] - amb_b[2]) * hh)
                    tw += k * t; ws += k
                    tr *= 1 - a
                    t += dt
                else:
                    t += dt * 1.35
            out[j, i, 0] = r; out[j, i, 1] = gg; out[j, i, 2] = b; out[j, i, 3] = 1 - tr
            out[j, i, 4] = tw / ws if ws > 0 else 0
    return out


def undither(C):
    """광선 시작점을 흩뜨린 무늬(3x3 주기)를 지운다. 먼 구름일수록 한 번 더."""
    def box3(x):
        p = np.pad(x, ((1, 1), (1, 1), (0, 0)), mode="edge")
        p = p[:-2] + p[1:-1] + p[2:]
        return (p[:, :-2] + p[:, 1:-1] + p[:, 2:]) / 9
    X = C.copy(); X[..., 4] *= X[..., 3]
    a = box3(X); b = box3(a)
    k = np.clip((C[..., 4:5] - 250) / 900, 0, 1)
    o = a * (1 - k) + b * k
    o[..., 4] /= np.maximum(o[..., 3], 1e-4)
    return o


# ---------------- 하늘·후반 작업 ----------------
def lerp(a, b, k):
    return a + (b - a) * k


def sstep(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def haze_col(d, L):
    """방향 d(…,3) 의 안개 색: 해 쪽은 따뜻하게, 반대쪽은 차갑게. 산 재질의 노드(anim_ep27)와 같은 식."""
    c = np.clip(d @ L["sun"], 0, 1)[..., None] ** L["hp"]
    return L["cool"] * (1 - c) + L["warm"] * c


def sky(d, L, T, tm):
    e = np.clip(d[..., 2:3], 0, 1)
    hz = haze_col(d, L)
    c = lerp(hz, L["mid"], 1 - np.exp(-e / L["e1"]))
    c = lerp(c, L["zen"], 1 - np.exp(-np.maximum(e - 0.05, 0) / L["e2"]))
    # 높은 새털구름 (아래에서 해 빛을 받음)
    m = d[..., 2] > 0.012
    if m.any() and L["cir"] > 0:
        dd = d[m]; u = dd[:, 0] / (dd[:, 2] + 0.10); v = dd[:, 1] / (dd[:, 2] + 0.10)
        n = fbm(u * 0.9 + 0.7 * fbm(u * 0.5, v * 0.5, 3, 3), v * 0.33 + tm * 0.004, 21, 6)
        a = sstep(0.02, 0.42, n) * sstep(0.012, 0.12, dd[:, 2]) * L["cir"]
        g = np.clip(dd @ L["sun"], 0, 1)[:, None] ** 3
        c[m] = lerp(c[m], L["cirA"] * (1 - g) + L["cirB"] * g, a[:, None])
    ang = np.arccos(np.clip(d @ L["sun"], -1, 1))[..., None]
    c = c + L["glow"] * (0.75 * np.exp(-ang / 0.16) + 0.25 * np.exp(-ang / 0.45))
    if L["stars"] > 0:
        q = np.floor(d * 420).astype(np.int64)
        h = _hash(q[..., 0] + 77 * q[..., 2], q[..., 1], 5) / 4294967296.0
        fr = d * 420 - q - 0.5
        s = (h > 0.9975) * (0.4 + 1.1 * ((h * 1e5) % 1)) * np.exp(-(fr ** 2).sum(-1) / 0.045) * sstep(0.15, 0.5, d[..., 2]) * np.exp(-c.sum(-1) * 2.5) * 2.2
        c = c + (s * L["stars"])[..., None]
    return c


def _blur(x, r):
    """상자 흐림 3번 (가우시안 근사)."""
    for _ in range(3):
        for ax in (0, 1):
            p = [(0, 0)] * x.ndim; p[ax] = (r + 1, r)
            c = np.cumsum(np.pad(x, p, mode="edge"), axis=ax, dtype=np.float64)
            n = x.shape[ax]
            hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax); lo = np.take(c, np.arange(n), axis=ax)
            x = ((hi - lo) / (2 * r + 1)).astype(np.float32)
    return x


def _down(x, f):
    h, w = x.shape[0] // f * f, x.shape[1] // f * f
    return x[:h, :w].reshape(h // f, f, w // f, f, -1).mean((1, 3))


def _upto(x, h, w):
    H, W = x.shape[:2]
    yy = np.clip((np.arange(h) + 0.5) * H / h - 0.5, 0, H - 1); xx = np.clip((np.arange(w) + 0.5) * W / w - 0.5, 0, W - 1)
    y0 = np.floor(yy).astype(int); x0 = np.floor(xx).astype(int); y1 = np.minimum(y0 + 1, H - 1); x1 = np.minimum(x0 + 1, W - 1)
    fy = (yy - y0)[:, None, None]; fx = (xx - x0)[None, :, None]
    return ((x[y0][:, x0] * (1 - fx) + x[y0][:, x1] * fx) * (1 - fy) + (x[y1][:, x0] * (1 - fx) + x[y1][:, x1] * fx) * fy).astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def _rays(src, cx, cy, n, decay, reach):
    h, w = src.shape
    out = np.zeros((h, w), np.float32)
    for j in prange(h):
        for i in range(w):
            dx = (cx - i) / n * reach; dy = (cy - j) / n * reach
            x = float(i); y = float(j); s = 0.0; k = 1.0; tot = 0.0
            for _ in range(n):
                xi = int(x); yi = int(y)
                if 0 <= xi < w and 0 <= yi < h:
                    s += src[yi, xi] * k
                tot += k; k *= decay; x += dx; y += dy
            out[j, i] = s / tot
    return out


def tonemap(x):
    """ACES 근사 (밝은 곳을 부드럽게 눌러 구멍·무늬가 날아가지 않게)."""
    x = np.maximum(x, 0)
    return np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)


def finish(hdr, src_mask, sunpx, L, frame):
    """hdr: (h,w,3) 선형, src_mask: 빛줄기 광원(하늘·해가 보이는 곳) 0~1, sunpx: 화면 속 해 위치."""
    h, w, _ = hdr.shape
    f = max(2, round(4 * w / 1080))
    lum = hdr @ np.array([0.25, 0.6, 0.15])
    if L["rays"] > 0:
        s = _down((np.clip(lum - L["rayth"], 0, 3) * src_mask)[..., None], f)[..., 0].astype(np.float32)
        r = _rays(s, sunpx[0] / f, sunpx[1] / f, 110, 0.982, 0.94)
        jj, ii = np.mgrid[0:r.shape[0], 0:r.shape[1]]
        th = np.arctan2(jj - sunpx[1] / f, ii - sunpx[0] / f)
        st = 0.72 + 0.55 * perlin2(np.cos(th) * 6 + 3 + frame * 0.003, np.sin(th) * 6 + 3, 8) + 0.35 * perlin2(np.cos(th) * 17, np.sin(th) * 17 + frame * 0.004, 9)
        r = _blur((r * np.clip(st, 0.05, 2))[..., None], 2)
        hdr = hdr + _upto(r, h, w) * L["raycol"] * L["rays"]
    br = _down(np.clip(hdr - L["blth"], 0, 6), f).astype(np.float32)
    b1 = _blur(br, max(1, int(6 * w / 1080 * 4 / f))); b2 = _blur(br, max(2, int(26 * w / 1080 * 4 / f)))
    hdr = hdr + _upto(0.6 * b1 + 0.75 * b2, h, w) * L["bloom"]
    y, x = np.mgrid[0:h, 0:w]
    vg = 1 - 0.30 * (((x / w - 0.5) / 0.72) ** 2 + ((y / h - 0.5) / 0.72) ** 2)
    im = tonemap(hdr * L["exp"] * vg[..., None])
    im = im ** (1 / 2.2)
    im = np.clip(im + 0.05 * (im - 0.5) * 2 * (1 - np.abs(im - 0.5) * 2), 0, 1)
    g = np.random.default_rng(frame).normal(0, 0.008, (h, w, 1))
    im = np.clip(im + g, 0, 1)
    if L["bars"] > 0:
        b = int(round(h * 0.062 * L["bars"]))
        im[:b] = 0; im[h - b:] = 0
    return (im * 255 + 0.5).astype(np.uint8)
