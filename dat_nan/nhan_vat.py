"""Nhân vật đất nặn: ghép dáng (ảnh) với mắt, mí, miệng, điện thoại vẽ bằng mã. ve(...) trả ảnh BGRA đã nhân độ trong."""
import cv2, json, os
import numpy as np
O = os.path.dirname(os.path.abspath(__file__)); ss = lambda p, q, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - p) / (q - p), 0, 1))
# vẻ mặt: mí 2 mắt, xếch (+ giận, - buồn), mí dưới, tròng 2 mắt lệch, miệng cong, nửa rộng, mở sẵn, cỡ tròng
MAT = dict(
    thuong=((.17, .17), 0, 0, ((5, 2), (-5, 2)), 42, 215, 0, 1), vui=((.08, .08), 0, .24, ((5, 0), (-5, 0)), 82, 285, 0, 1), ngo=((.06, .32), 0, 0, ((-34, -6), (-42, -6)), -8, 125, 0, 1),
    gian=((.30, .30), 1, .1, ((14, 8), (-14, 8)), -38, 185, 0, 1), ngac=((0, 0), 0, 0, ((4, -2), (-4, -2)), -14, 92, 74, .8), buon=((.27, .27), -1.1, 0, ((6, 20), (-6, 20)), -56, 165, 0, 1),
    nghiem=((.2, .2), .35, 0, ((5, 2), (-5, 2)), -6, 170, 0, 1), nghi=((.12, .12), -.2, 0, ((-22, -44), (-30, -44)), 10, 120, 0, 1), giat=((0, 0), 0, 0, ((4, -4), (-4, -4)), -10, 80, 55, .65),
    votri=((0, 0), 0, 0, ((-48, 14), (44, -30)), 84, 318, 0, 1), do=((0, 0), 0, 0, ((4, 0), (-4, 0)), 6, 120, 0, .85), tutin=((.42, .42), .15, .08, ((12, 6), (-4, 6)), 66, 270, 0, 1), canloi=((.40, .40), 0, .1, ((-40, 4), (-48, 4)), -4, 150, 0, 1))
# mỗi nhân vật: số đo trên ảnh (điểm ảnh gốc). mat: cỡ mắt so với Ếch, trong: cỡ tròng, mieng: (tâm x, y lúc thường, y lùi lên khi cười, cỡ), cam: (chỗ cằm tắt dần, độ hạ),
# co: (tâm xoay cổ, cổ bắt đầu, hết; với dáng giơ tay), chan: đáy bàn chân, tay: cẳng tay lúc vẫy (mép x, từ y nào nới, nới bao nhiêu, đường cắt trên, dưới, khuỷu x, y, hệ số góc, góc thêm), dt: tâm điện thoại, van: mảng da lấy vân
NV = dict(
    ech=dict(mat=1, trong=1, mieng=(862, 838, 38, 1), cam=(960, 1075, .42), co=(1060, 1000, 1130, 1080, 1260), chan=2148, tay=(447, 9999, 0, (1058, 1074), (1086, 1100), 392, 1080, 1, 0), dt=(452, 782), van=(880, 970, 760, 960), cao=1., mau=(1, 1, 1)),
    capy=dict(mat=.71, trong=1.03, mieng=(864, 1030, 26, .64), cam=(1050, 1100, .25), co=(1120, 1060, 1200, 1190, 1380), chan=2018, tay=(452, 1040, .62, (1108, 1124), (1136, 1150), 430, 1140, .75, 5), dt=(432, 868), van=(460, 550, 760, 960), cao=1.04, mau=(1.10, 1.03, .90)))
KHO = {}
def nap(ten='ech'):
    if ten in KHO: return KHO[ten]
    d = f'{O}/nhan_vat/{ten}'; TIN = json.load(open(f'{d}/tin.json')); X0, Y0, X1, Y1 = TIN['khung']; doc = lambda f: cv2.imdecode(np.fromfile(f'{d}/{f}', np.uint8), -1)
    TIN.update(X0=X0, Y0=Y0, W=X1 - X0, H=Y1 - Y0, trong=doc('trong.png').astype(np.float32), ANH={}); TIN['GX'], TIN['GY'] = np.meshgrid(np.arange(X0, X1, dtype=np.float32), np.arange(Y0, Y1, dtype=np.float32))
    for k in TIN['da']:
        a = doc(k + '.webp').astype(np.float32); TIN['ANH'][k] = a[..., :3], a[..., 3] / 255
    a, b, c, e = NV[ten]['van']; t = TIN['ANH']['dung'][0][a - Y0:b - Y0, c - X0:e - X0]; r = 2 * int(95 * NV[ten]['mat']); TIN['van'] = cv2.resize(t / cv2.GaussianBlur(t, (0, 0), 30), (r, r), interpolation=cv2.INTER_CUBIC); KHO[ten] = TIN; return TIN
def tron(k):  # mắt lệch dần sang vô tri
    b = MAT['votri']; n = tuple(tuple(p * (1 - k) + q * k for p, q in zip(x, y)) for x, y in zip(((4, 0), (-4, 0)), b[3])); c = float(ss(.35, 1, k)); return (0, 0), 0, 0, n, 10 + 70 * c, 110 + 200 * c, 0, .85 + .15 * k
def ve(dang='dung', mat=MAT['thuong'], mo=0., rong=.5, chop=(0, 0), ngh=0., bep=0., vay=0., ten='ech'):  # mat: bộ 8 số như trong MAT, pha được giữa hai vẻ mặt
    TIN = nap(ten); V = NV[ten]; X0, Y0, W, H, GX, GY = (TIN[k] for k in ('X0', 'Y0', 'W', 'H', 'GX', 'GY')); q, a = TIN['ANH'][dang]; q = q.copy(); A = a; da = TIN['da'][dang]
    li, xe, low, nh, cong, nr, sn, ct = mat; sm = V['mat']; ct = ct * V['trong']; rr = int(95 * sm); r = 95; y, x = np.mgrid[-rr:rr, -rr:rr].astype(np.float32) / sm; d = np.hypot(x, y); vong = np.clip((91 - d) / 2.5, 0, 1)
    for i, (ex, ey) in enumerate(TIN['mat']):
        cx, cy = ex - X0, ey - Y0; fx, fy = cx + nh[i][0] * sm, cy + nh[i][1] * sm; px, py = int(fx), int(fy); r0 = 38; T = TIN['trong']; ct_ = ct * sm; k = 64 * ct_ / T.shape[1]; lx, ly = r0 + fx - px, r0 + fy - py  # đặt tròng lệch được từng phần điểm ảnh, liếc không bị khựng
        t = cv2.warpAffine(T, np.float32([[k, 0, lx - 32 * ct_ + k / 2 - .5], [0, k, ly - 32 * ct_ + k / 2 - .5]]), (2 * r0, 2 * r0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); v, u = np.mgrid[0:2 * r0, 0:2 * r0] + .5; u, v = u - lx, v - ly
        m = np.clip((27.5 * ct_ - np.hypot(u, v)) / 2, 0, 1)[..., None]; z = q[py - r0:py + r0, px - r0:px + r0]; z[:] = z * (1 - m) + t * m; L = max(li[i], chop[i]); trong = (1 if i == 0 else -1) * x / r
        def mi(up, e, sg):
            nz = np.sqrt(np.clip(1 - (d / (r + 14)) ** 2, 0, 1)); p = np.float32(da[i]) * TIN['van'] * (.80 + .22 * nz - .07 * y / r)[..., None]; dv = sg * (e - y); p = p * (1 - .30 * np.exp(-((dv - 2) / 3.2) ** 2) + .10 * np.exp(-((dv - 11) / 6) ** 2))[..., None]
            z = q[cy - rr:cy + rr, cx - rr:cx + rr]; z *= 1 - (np.exp(-np.clip(-dv, 0, 99) / 8) * vong * (dv < 0) * .42)[..., None]; z[:] = z * (1 - up[..., None]) + p * up[..., None]
        if L > .002: e = -88 - 22 * (1 - ss(0, .06, L)) + L * 176 + (1 - (x / r) ** 2) * 9 * (1 - L) + xe * trong * 26 * (1 - chop[i]); mi(np.clip((e - y) / 2.5 + .5, 0, 1) * vong, e, 1)
        lo = low * (1 - chop[i])
        if lo > .01: e = 102 - lo * 176 - (1 - (x / r) ** 2) * 10; mi(np.clip((y - e) / 2.5 + .5, 0, 1) * vong, e, -1)
    # miệng
    mx, y0, dy, sc = V['mieng']; my = y0 - dy * float(ss(-4, 4, cong)) - cong * .55 * sc; cong, nr = cong * sc, nr * sc; ha_ = min(1, sn / 54); op = sc * ( sn * (.75 + .25 * mo) + (1 - ha_) * mo * 66); n2 = nr * (1 + (1 - ha_) * (rong - .5) * .22 * min(1, mo * 3)); k0 = int(my) - 120 - Y0; k1 = V['cam'][1] + 25 - Y0; bd = slice(k0, k1); gy = GY[bd]; gx = GX[bd]
    if op > 1:  # cằm hạ theo
        ha = V['cam'][2] * op * np.exp(-((gx - mx) / 260) ** 2) * ss(my - 10, my + 90 * sc, gy) * (1 - ss(*V['cam'][:2], gy)); mapy = (gy - Y0 - ha).astype(np.float32); mapx = (gx - X0).astype(np.float32); q[bd] = cv2.remap(q, mapx, mapy, cv2.INTER_LINEAR); A = a.copy(); A[bd] = cv2.remap(a, mapx, mapy, cv2.INTER_LINEAR)
    s = slice(int(my - 130 - Y0), int(my + 230 - Y0)), slice(int(mx - n2 - 60 - X0), int(mx + n2 + 60 - X0)); gx, gy = GX[s], GY[s]; u = (gx - mx) / n2; U = np.clip(1 - u * u, 0, 1); md = my + cong * (1 - u * u); dl = op * U ** .55
    sl = np.sqrt(1 + (2 * cong * u / n2) ** 2); tr = md - dl * .28; du = md + dl * .72; ng = np.maximum(np.abs(u) - 1, 0) * n2; day = 4.2 * np.clip(1 - np.abs(u), 0, 1) ** .4 + .8; tren = gy < (tr + du) / 2
    dd = np.where(gy < tr, np.hypot((tr - gy) / sl, ng), np.where(gy > du, np.hypot((gy - du) / sl, ng), 0)); tg = (np.clip((day - dd) / 2 + .5, 0, 1) * (np.abs(u) < 1.02))[..., None]
    f = 1 - .40 * np.exp(-(dd / 9) ** 2) * np.where(tren, 1, .55) - .13 * np.exp(-(dd / 28) ** 2) + np.where(tren, 0, .15 * np.exp(-((dd - 15) / 8) ** 2))
    for g in (-1, 1): f = f * (1 - .34 * np.exp(-(((gx - mx - g * (n2 + 3)) / 13) ** 2 + ((gy - my) / 19) ** 2)))
    z = q[s] * cv2.GaussianBlur(np.where(ng > 45, 1, f).astype(np.float32), (0, 0), 1.2)[..., None]; v = np.clip((gy - tr) / np.maximum(du - tr, 1), 0, 1)[..., None]
    trong = np.float32([34, 20, 58]) * (.55 + .55 * v) if op > 5 else np.full(z.shape, (20, 34, 26), np.float32)
    if op > 9: ly = (gy - (my + cong + op * .72)) / (op * .42); l = np.clip((1 - ((gx - mx) / (n2 * .52)) ** 2 - ly * ly) * 5, 0, 1)[..., None]; trong = trong * (1 - l) + np.float32([112, 104, 212]) * (.74 + .26 * np.clip(-ly, 0, 1)[..., None]) * l
    q[s] = z * (1 - tg) + trong * tg; R = np.dstack([q * A[..., None], A]).astype(np.float32)
    if dang == 'vay':  # cẳng tay là lớp riêng, quay quanh khuỷu
        x0, y1, no, c1, c2, kx, ky, g, them = V['tay']; trai = GX < x0 + np.maximum(GY - y1, 0) * no; k = (1 - ss(*c2, GY)) * trai; lop = R * k[..., None]; R = R * (1 - (1 - ss(*c1, GY)) * trai)[..., None]; lop = cv2.warpAffine(lop, cv2.getRotationMatrix2D((kx - X0, ky - Y0), vay * g + them, 1), (W, H)); R = R * (1 - lop[..., 3:]) + lop
    if dang == 'goi':  # điện thoại nằm sau bàn tay
        ox, oy = V['dt']; t = slice(oy - Y0 - 202, oy - Y0 + 258), slice(ox - X0 - 132, ox - X0 + 168); x, y = GX[t] - ox, GY[t] - oy; c, i = np.cos(.13), np.sin(.13); x, y = c * x - i * y, i * x + c * y; qx, qy = np.abs(x) - 40, np.abs(y) - 114; d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - 26
        m = np.clip(.5 - d / 2, 0, 1); lg = .92 - .45 * np.clip(1 + d / 20, 0, 1) * np.clip(x / 66 * .6 + y / 140 * .7, -1, 1); c = np.clip((17 - np.hypot(x + 30, y + 100)) / 2, 0, 1)[..., None]; ph = np.float32([48, 52, 205]) * lg[..., None] * (1 - c) + np.float32([40, 34, 34]) * c; R[t] += np.dstack([ph * m[..., None], m]).astype(np.float32) * (1 - R[t][..., 3:])
    if ngh or bep:
        tc, k0, k1, k2, k3 = V['co']; ch = V['chan']; w = 1 - (ss(k2, k3, GY) if dang in ('goi', 'om') else ss(k0, k1, GY)); th = np.deg2rad(ngh) * w; c, i = np.cos(th), np.sin(th); dx, dy = GX - 862, GY - tc; y2 = tc - dx * i + dy * c; x2 = dx * c + dy * i
        R = cv2.remap(R, (862 + x2 / (1 + bep * .7) - X0).astype(np.float32), (ch - (ch - y2) / (1 - bep) - Y0).astype(np.float32), cv2.INTER_LINEAR)
    return R
