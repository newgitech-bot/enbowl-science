"""정비표 비행 무대 (금요일 '오일패턴 공략' 1부 공통 모듈). 코드는 anim_ep20.py(EP.20)를 모듈로 묶은 것.
정비표가 화면을 꽉 채우고, 학사모를 쓴 작은 앤볼이 날아다니며 노란 지시봉으로 칸을 짚는다. 짚는 칸에 주황 테두리.

SheetStage(img_pad, src_px, fields, beats, times)
  img_pad  원본 + 흰 여백(왼 1.0, 오른 1.5, 위 1.0, 아래 4.0 m, 시트 폭 6.37 m 기준)을 붙인 png
  src_px   원본 픽셀 크기 (w, h)
  fields   {이름: (x0, y0, x1, y1)} 원본 픽셀
  beats    [(장면, 시작 비율, 칸 이름 또는 None, 카메라 최소 높이 m)]
  times    {장면: (시작초, 끝초)}
frame(t, face) 를 부르면 그 시각의 앤볼·테두리·카메라를 놓는다. 무대는 z = Z0 만큼 떨어져 있다.
"""
import math
import os

import bpy
from mathutils import Vector

import sets as S
import world as W

R = math.radians
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = 50 / 1080, 920 / 1080, 420 / 1920, 1110 / 1920
ASPECT = 9 / 16
PW = 6.37
PAD_L, PAD_R, PAD_T, PAD_B = 1.0, 1.5, 1.0, 4.0
UP_DX, UP_DZ = 0.507, 0.709
DEPTH_E = -0.6
HIDE = (0, 30, -30)


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class SheetStage:
    def __init__(self, img_pad, src_px, fields, beats, times, z0=200.0):
        self.z0 = z0
        self.k = PW / src_px[0]
        self.ph = src_px[1] * self.k
        self.f = fields
        self.bt = sorted([(times[b[0]][0] + (times[b[0]][1] - times[b[0]][0]) * b[1],) + tuple(b) for b in beats])
        self.bx0, self.bx1 = -PW / 2 - PAD_L, PW / 2 + PAD_R
        self.bz0, self.bz1 = -self.ph / 2 - PAD_B, self.ph / 2 + PAD_T
        W.plane(((self.bx0 + self.bx1) / 2, 0, z0 + (self.bz0 + self.bz1) / 2),
                (self.bx1 - self.bx0, self.bz1 - self.bz0), self._flat(img_pad), rot=(R(90), 0, 0))
        hl = W.mat((255, 100, 0), 0.3, emit=2.5)
        self.edge = [W.box(HIDE, (1, 1, 1), None, 0.0, m=hl) for _ in range(4)]
        self._char()
        self.face_now = None

    @staticmethod
    def _flat(path):
        m = bpy.data.materials.new("sheet")
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out, em, tx = (nt.nodes.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeTexImage"))
        tx.image = bpy.data.images.load(path)
        tx.interpolation = "Cubic"
        nt.links.new(tx.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m

    def _char(self):
        E = self.E = S.person("enbowl", HIDE, 0, "smile", scale=0.36)
        cap = W.empty("cap", (0, 0, E["hz"] + 0.33), E["head"])
        dk = (24, 24, 28)
        W.box((0, 0, 0), (0.5, 0.5, 0.14), dk, 0.01, P=cap)
        W.box((0, 0, 0.09), (0.7, 0.7, 0.035), dk, 0.006, P=cap, rot=(0, 0, R(8)))
        W.box((0, 0, 0.115), (0.07, 0.07, 0.03), W.ORANGE, 0.005, P=cap)
        W.box((0.16, -0.16, 0.105), (0.34, 0.025, 0.012), W.ORANGE, 0.0, P=cap, rot=(0, 0, R(-37)))
        self.tassel = W.empty("tassel", (0.29, -0.29, 0.1), cap)
        W.box((0, 0, -0.12), (0.05, 0.05, 0.24), W.ORANGE, 0.01, P=self.tassel)
        yel = (255, 214, 40)
        self.ptr = {}
        for h in "RL":
            e = W.empty("ptr" + h, (0, 0, 0), E["hand" + h])
            W.box((0, 0, -0.55), (0.06, 0.06, 1.0), yel, 0.01, P=e)
            W.box((0, 0, -1.12), (0.2, 0.14, 0.2), yel, 0.03, P=e)
            W.box((0, 0, -1.3), (0.06, 0.06, 0.2), yel, 0.02, P=e)
            self.ptr[h] = e

    def lights(self):
        """이 무대 전용 조명 (무대 컬렉션에 들어가 다른 무대에는 안 비친다)"""
        for x in (-2.0, 2.0):
            ld = bpy.data.lights.new("shl", "AREA")
            ld.size, ld.energy = 4, 260
            o = bpy.data.objects.new("shl", ld)
            o.location = (x, -4.5, self.z0 + 2.5)
            o.rotation_euler = (R(75), 0, 0)
            W.coll().objects.link(o)

    def P(self, x, y):
        return Vector((-PW / 2 + x * self.k, 0, self.ph / 2 - y * self.k))

    def _target(self, b):
        key = b[3]
        if key is None:
            q = self.P(1900, 1500)
            return Vector((q.x, 0, q.z)), "R", "side"
        x0, y0, x1, y1 = self.f[key]
        tx = (x0 + x1) / 2
        side = "L" if tx > 1550 else "R"
        tp = self.P(tx, y1 + 12)
        return Vector((tp.x + (UP_DX if side == "R" else -UP_DX), 0, tp.z - UP_DZ)), side, "up"

    def _cam(self, b):
        key, hmin = b[3], b[4]
        if key is None:
            return 0.0, -0.4, self.ph + 1.2
        p, side, _ = self._target(b)
        tip = p.x - UP_DX if side == "R" else p.x + UP_DX
        a, c = self.P(*self.f[key][:2]), self.P(*self.f[key][2:])
        x0, x1 = min(a.x, p.x - 0.3, tip) - 0.08, max(c.x, p.x + 0.3, tip) + 0.08
        z0, z1 = min(c.z, p.z - 0.1) - 0.05, a.z + 0.08
        h = max(hmin, (x1 - x0) / ((SAFE_X1 - SAFE_X0) * ASPECT), (z1 - z0) / (SAFE_Y1 - SAFE_Y0))
        w = h * ASPECT
        return ((x0 + x1) / 2 + (0.5 - (SAFE_X0 + SAFE_X1) / 2) * w, (z0 + z1) / 2 - (0.5 - (SAFE_Y0 + SAFE_Y1) / 2) * h, h)

    def frame(self, t, cam, kind="smile"):
        i = max([k for k, b in enumerate(self.bt) if b[0] <= t + 1e-6] or [0])
        cur, prv = self.bt[i], self.bt[max(0, i - 1)]
        dt = t - cur[0]
        k = smooth(dt / 0.6)
        p0, s0, _ = self._target(prv)
        p1, s1, m1 = self._target(cur)
        if i == 0:
            p0 = Vector((-PW / 2 - 1.5, 0, p1.z + 1.5))
            k = smooth((dt - 0.1) / 1.0)
        pos = p0.lerp(p1, k)
        moving = 0 < k < 1
        c0, c1 = self._cam(prv), self._cam(cur)
        cx, cz, h = (a + (b - a) * smooth(dt / 0.6) for a, b in zip(c0, c1))
        w = h * ASPECT
        cx = max(self.bx0 + w / 2, min(self.bx1 - w / 2, cx))
        cz = max(self.bz0 + h / 2, min(self.bz1 - h / 2, cz))
        cam.data.type = "ORTHO"
        cam.data.dof.use_dof = False
        cam.rotation_mode = "XYZ"
        cam.rotation_euler = (R(90), 0, 0)
        cam.location = (cx, -10, self.z0 + cz)
        cam.data.ortho_scale = h
        # 앤볼
        J, side = self.E, (s1 if k > 0.5 else s0)
        if self.face_now != kind:
            W.set_face(J, kind)
            self.face_now = kind
        key = cur[3]
        aim = 0.0 if (moving or not key) else smooth((dt - 0.5) / 0.2)
        J["root"].location = (pos.x, DEPTH_E, self.z0 + pos.z + 0.04 * math.sin(t * 3.2))
        J["root"].rotation_euler = (0, R(max(-18, min(18, -(p1 - p0).x * 9)) if moving else 0), 0)
        J["legL"].rotation_euler.x = R(14) + R(6) * math.sin(t * 4)
        J["legR"].rotation_euler.x = R(8) - R(6) * math.sin(t * 4)
        self.tassel.rotation_euler = (R(18) * math.sin(t * 5), 0, 0)
        ang = 165 + (140 - 165) * aim
        tap = 0.07 * math.sin(t * 10) * aim
        J["head"].rotation_euler = (0, 0, R(-22 if side == "R" else 22) * aim)
        on, off = ("shR", "shL") if side == "R" else ("shL", "shR")
        sg = 1 if side == "R" else -1
        J[on].rotation_euler = (R(-8) * aim, sg * (R(ang) + tap), 0)
        J[off].rotation_euler = (R(-15), 0, 0)
        if not key and not moving:
            J["shL"].rotation_euler = (0, R(-150) + R(20) * math.sin(t * 9), 0)
        for s, e in self.ptr.items():
            e.scale = (1, 1, 1) if s == side and key else (0, 0, 0)
        # 주황 테두리
        for o in self.edge:
            o.location = HIDE
        if key and dt > 0.5:
            kk = 1 - (1 - min(1, (dt - 0.5) / 0.25)) ** 3
            a, c = self.P(*self.f[key][:2]), self.P(*self.f[key][2:])
            mx, mz, ww, hh, th = (a.x + c.x) / 2, (a.z + c.z) / 2, (c.x - a.x) * kk, (a.z - c.z) * kk, 0.026
            for j, o in enumerate(self.edge):
                if j < 2:
                    o.location = (mx, -0.03, self.z0 + mz + (hh / 2 if j == 0 else -hh / 2))
                    o.scale = (ww + th, 0.01, th)
                else:
                    o.location = (mx + (ww / 2 if j == 2 else -ww / 2), -0.03, self.z0 + mz)
                    o.scale = (th, 0.01, hh + th)
