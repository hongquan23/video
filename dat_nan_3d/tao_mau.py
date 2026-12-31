"""Tệp .glb tải từ Meshy (dáng đứng, tay dang chéo) -> nhân vật có xương cho phim. Chỉ chạy khi thêm hay sửa nhân vật, máy dựng không cần.
python dat_nan_3d/tao_mau.py ech duong_dan.glb      -> nv/ech.bin, nv/ech.json
Thêm nhân vật: thêm một mục vào NV (toạ độ đo trên mô hình: x phải, y lên, z ra trước; đỉnh đầu khoảng .95, bàn chân -.95) và một mục mặt, màu ở web/nv.js."""
import json, os, struct, sys
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
norm = np.linalg.norm; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# mat: tâm mắt ước lượng, bán kính, hướng mắt lồi ra. khop: khớp bên phải người xem (x dương), bên kia lấy đối xứng. tay/chan: bề dày để tách khỏi thân.
# duoi: đường giữa đuôi từ gốc ra ngọn. mong: rút ngắn móng tay (x từ đâu ra, dưới y nào, còn mấy phần). vung: viền các mảng màu (lưu kèm từng đỉnh, web/nv.js tô)
# phang: vùng miệng có sẵn cần san phẳng (x, y thấp, y cao, z thấp). min: độ làm mịn mặt vuông cạnh. giu: vùng giữ nguyên khi làm mịn
NV = dict(
    ech=dict(mat=(.236, .85, .19, .088), huong=(0, 0, 1), khop=dict(hong=(0, -.25, 0), nguc=(0, 0, 0), dau=(0, .40, -.02), vai=(.31, .315, -.025), khuyu=(.505, .085, -.035), tay=(.655, -.11, .075), dui=(.205, -.31, .045), goi=(.215, -.60, .10), chan=(.195, -.875, .045)),
        co=(.35, .47), eo=(-.22, .12), nach=(.40, .17, .35), day=(.055, .10), dui=(.30, .41, .45), beday=(.085, .13), phang=(.42, .535, .692, .02), min=250., giu=lambda P: 1 - ss(.10, .20, abs(P[:, 0])) * (1 - ss(.44, .50, abs(P[:, 0]))) * ss(.47, .54, P[:, 1]) * (1 - ss(.68, .74, P[:, 1])) * ss(0, .1, P[:, 2])),
    capy=dict(mat=(.250, .682, .200, .080), cung=1, huong=(.72, .08, .69), khop=dict(hong=(0, -.45, -.08), nguc=(0, -.18, -.10), dau=(0, .17, -.05), vai=(.36, .06, .0), khuyu=(.51, -.10, .02), tay=(.64, -.245, .08), dui=(.235, -.64, -.13), goi=(.235, -.765, -.115), chan=(.23, -.885, -.12)),
        co=(.12, .22), eo=(-.42, -.05), nach=(.47, -.06, .30), day=(.085, .14), dui=(.60, .71, .73), beday=(.12, .17), phang=(.17, .19, .272, .33), min=60.,
        giu=lambda P: np.max([1 - ss(.10, .16, norm(np.c_[abs(P[:, 0]) - .265, P[:, 1] - .69, P[:, 2] - .27], axis=1)), ss(.40, .46, P[:, 2]) * ss(.26, .30, P[:, 1]) * (abs(P[:, 0]) < .22), ss(.80, .84, P[:, 1]) * ss(.20, .25, abs(P[:, 0])), ss(.52, .58, abs(P[:, 0])), ss(.86, .90, -P[:, 1]), ss(.50, .56, -P[:, 2]) * (P[:, 1] < -.4)], 0)),
    meo=dict(mat=(.183, .567, .384, .073), cung=1, huong=(.20, .05, .98), khop=dict(hong=(0, -.45, .02), nguc=(0, -.18, .02), dau=(0, .15, .03), vai=(.37, .07, .045), khuyu=(.54, -.08, .04), tay=(.685, -.225, .035), dui=(.235, -.63, .04), goi=(.235, -.765, .05), chan=(.235, -.885, .04)),
        co=(.10, .20), eo=(-.42, -.05), nach=(.42, -.06, .60), day=(.10, .15), dui=(.60, .70, .72), beday=(.13, .18), phang=(.075, .415, .482, .38), min=9.,
        giu=lambda P: np.max([1 - ss(.10, .15, norm(np.c_[abs(P[:, 0]) - .183, P[:, 1] - .567, P[:, 2] - .42], axis=1)), 1 - ss(.05, .09, norm(np.c_[P[:, 0], P[:, 1] - .51, P[:, 2] - .5], axis=1)), ss(.70, .74, P[:, 1]) * ss(.17, .22, abs(P[:, 0])), ss(.62, .67, abs(P[:, 0])) * (P[:, 1] > -.5), ss(.85, .89, -P[:, 1]) * (P[:, 2] > -.25)], 0), duoi=[(-.17, -.45, -.35), (-.34, -.65, -.40), (-.50, -.79, -.405), (-.70, -.815, -.39)],
        vung=lambda P, N: [np.minimum(trong(P, [(.372, .905), (.25, .803), (.30, .79), (.335, .765), (.37, .725), (.392, .75), (.398, .83)]), N[:, 2] * .08), np.minimum(trong(P, [(0, .53), (.034, .53), (.040, .518), (.022, .498), (0, .488)]), P[:, 2] - .40)]),
    luoi=dict(mat=(.208, .535, .374, .077), cung=1, huong=(.15, .05, .98), khop=dict(hong=(0, -.45, -.09), nguc=(0, -.18, -.08), dau=(0, .14, -.04), vai=(.32, .07, -.07), khuyu=(.53, -.14, -.07), tay=(.735, -.355, -.075), dui=(.235, -.63, -.05), goi=(.235, -.765, -.035), chan=(.235, -.885, -.06)),
        co=(.09, .18), eo=(-.42, -.05), nach=(.345, -.07, .60), day=(.10, .15), dui=(.60, .70, .72), beday=(.13, .18), phang=(.17, .315, .368, .30), min=0, giu=None, mong=(.60, -.385, .55),
        vung=lambda P, N: (lambda mat_, x: [mat_, np.minimum(mat_, trong(P, [(.088, .565), (.105, .62), (.145, .652), (.20, .66), (.27, .645), (.33, .60), (.385, .54), (.45, .49), (.45, .33), (.375, .335), (.345, .39), (.285, .425), (.20, .44), (.14, .465), (.10, .51)])), np.minimum(mat_, trong(P, [(0, .60), (.045, .59), (.075, .50), (.125, .43), (.18, .385), (.192, .34), (.165, .285), (.10, .25), (0, .24)])),
            np.maximum(np.where(x > .6, np.where(x < .695, -.365, -.412) - P[:, 1], -.1), np.minimum(P[:, 2] - .07, -.87 - P[:, 1]))])(np.minimum(trong(P, [(0, .735), (.05, .768), (.12, .792), (.18, .795), (.25, .775), (.31, .73), (.36, .66), (.39, .57), (.40, .50), (.40, .42), (.385, .35), (.35, .30), (.28, .25), (.20, .212), (.10, .188), (0, .18)]), P[:, 2] - .10), abs(P[:, 0]))))
def trong(P, H):  # khoảng cách tới viền một hình vẽ trên nửa mặt phải (nửa kia đối xứng), dương là ở trong
    p = np.c_[abs(P[:, 0]), P[:, 1]]; H = np.array(H, float); d = np.full(len(p), 9.); t = np.zeros(len(p), bool)
    for a, b in zip(H, np.roll(H, -1, 0)):
        e = b - a; k = np.clip(((p - a) @ e) / (e @ e), 0, 1); q = norm(p - a - k[:, None] * e, axis=1); d = np.minimum(d, 9. if a[0] == b[0] == 0 else q); c = (a[1] > p[:, 1]) != (b[1] > p[:, 1]); t ^= c & (p[:, 0] < e[0] * (p[:, 1] - a[1]) / (e[1] if e[1] else 1e-9) + a[0])
    return np.where(t, d, -d)
def doc(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); D = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; k = {'VEC3': 3, 'SCALAR': 1}[a['type']]
        assert v.get('byteStride', k * np.dtype(t).itemsize) == k * np.dtype(t).itemsize; return np.frombuffer(D, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    p = j['meshes'][0]['primitives'][0]; V = acc(p['attributes']['POSITION']).astype(float); F = acc(p['indices']).reshape(-1, 3).astype(int); _, d, inv = np.unique(np.round(V, 5), axis=0, return_index=True, return_inverse=True); return V[d], inv.ravel()[F]
def lam(ten, f):
    c = NV[ten]; P, F = doc(f); n = len(P); A = sp.coo_matrix((np.ones(3 * len(F)), (F.ravel(), np.roll(F, -1, 1).ravel())), (n, n)); A = ((A + A.T) > 0).astype(float).tocsr()
    k, lab = sp.csgraph.connected_components(A); lon = np.bincount(lab).argmax(); giu = lab == lon; doi = np.cumsum(giu) - 1; P, F = P[giu], doi[F[giu[F[:, 0]]]]; A = A[giu][:, giu]; n = len(P)  # bỏ khoang miệng rời bên trong, miệng do mã vẽ
    d = np.asarray(A.sum(1)).ravel(); TB = sp.diags(1 / d) @ A; L = sp.eye(n) - TB; Q = (L.T @ L).tocsc()
    def phap(P):
        f_ = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros((n, 3))
        for i in range(3): np.add.at(N, F[:, i], f_)
        return N / (norm(N, axis=1, keepdims=True) + 1e-12)
    if c['min']:  # mặt vuông cạnh -> tròn, giữ mắt mũi tai tay chân
        g = c['giu'](P)
        for _ in range(8): g = np.maximum(g, .5 * g + .5 * (TB @ g))
        w = 1 / (c['min'] * 40) + g ** 2 * 3; P = splu((sp.diags(w) + Q * 1.0).tocsc()).solve(w[:, None] * P)
    N = phap(P); vung = c['vung'](P, N) if c.get('vung') else []
    if c.get('mong'): x, y, k = c['mong']; o = (abs(P[:, 0]) > x) & (P[:, 1] < y); P[o, 1] = y + (P[o, 1] - y) * k; N = phap(P)
    mat = []; hu = np.array(c['huong'], float); hu /= norm(hu); mm = np.zeros(n)
    for s in (-1, 1):
        x, y, z, R = c['mat']; o_ = np.array([s * x, y, z]); h = hu * (s, 1, 1); R0 = R; o0 = o_.copy()
        for it in range(0 if c.get('cung') else 40):
            v = P - o_; d_ = norm(v, axis=1); o = (abs(d_ - R) < max(.004, .02 - it * .001)) & (v @ h > .2 * R) & ((N * v).sum(1) / np.maximum(d_, 1e-6) > .93)
            if o.sum() < 40: print('  không khớp được cầu, dùng số ước lượng'); o_, R = o0, R0; break
            q = P[o]; g = np.linalg.lstsq(np.c_[2 * q, np.ones(len(q))], (q ** 2).sum(1), rcond=None)[0]; o_ = g[:3]; R = float(np.sqrt(g[3] + o_ @ o_))
        if norm(o_ - o0) > .05 or abs(R / R0 - 1) > .3: print('  lệch xa số ước lượng', o_.round(3), round(R, 3)); o_, R = o0, R0
        v = P - o_; d_ = norm(v, axis=1); cos = v @ h / np.maximum(d_, 1e-6); w = (d_ > R * .8) & (d_ < R * 1.55) & (cos > .45); w = w * ss(.45, .62, cos) if c.get('cung') else (d_ < R + .04) & (d_ > R * .97) & (v[:, 2] > .6 * R) & (norm(v[:, :2], axis=1) < .05) | (abs(d_ - R) < .010) & ((phap(P) * v).sum(1) / np.maximum(d_, 1e-6) > .75)
        P = P + (v / np.maximum(d_, 1e-6)[:, None] * R * .94 - v) * np.asarray(w, float)[:, None]; mat.append([*o_.round(4).tolist(), round(R, 4)]); print('  mắt', mat[-1], int(np.sum(w > 0)))
    x, y0, y1, z0 = c['phang']; v = (abs(P[:, 0]) < x) & (P[:, 1] > y0) & (P[:, 1] < y1) & (P[:, 2] > z0); i, k = np.nonzero(v)[0], np.nonzero(~v)[0]; P[i] = splu(Q[i][:, i].tocsc()).solve(-(Q[i][:, k] @ P[k])); N = phap(P)
    lom = ((TB @ P - P) * N).sum(1)
    for _ in range(2): lom = .5 * lom + .5 * (TB @ lom)
    lom = np.clip(lom / .0016, -1, 1) * (1 - v)
    J = {}; [J.update({k: q} if k in ('hong', 'nguc', 'dau') else {k + 'P': (-q[0], *q[1:]), k + 'T': q}) for k, q in c['khop'].items()]; dd = c.get('duoi', []); J.update({f'duoi{i + 1}': q for i, q in enumerate(dd[:3])}); B = list(J); W = np.zeros((n, len(B))); I = B.index; x, y = P[:, 0], P[:, 1]
    def doan(a, b): a, b = np.array(a), np.array(b); t = ((P - a) @ (b - a)) / ((b - a) @ (b - a)); return t, norm(P - a - np.clip(t, 0, 1)[:, None] * (b - a), axis=1)
    for s, k in ((-1, 'P'), (1, 'T')):
        nx, ny, nk = c['nach']; t, d_ = doan(J['vai' + k], J['khuyu' + k]); t2, _ = doan(J['khuyu' + k], J['tay' + k]); ngoai = (y < ny) & (s * x > nx + (ny - y) * nk)
        a = np.where(ngoai, 1, ss(-.05, .42, t) * (1 - ss(*c['day'], d_)) * (s * x > abs(J['vai' + k][0]) - .06)); f_ = a * ss(-.12, .12, t2); h = f_ * ss(.88, 1.10, t2); f_ = f_ - h; a = a - f_ - h
        W[:, I('vai' + k)], W[:, I('khuyu' + k)], W[:, I('tay' + k)] = a, f_, h
        u0, u1, u2 = c['dui']; g0, c0 = J['goi' + k][1], J['chan' + k][1]; m = (J['dui' + k][1] - c0) / .57; l = ss(u0, u1, -y) * (1 - ss(*c['beday'], abs(x - s * abs(J['dui' + k][0])))) * (y > -u2) + (y <= -u2) * (s * x > 0); g = l * ss(-.05 * m, .05 * m, g0 - y); q = g * ss(-.03 * m, .02 * m, c0 - y); g = g - q; l = l - g - q
        W[:, I('dui' + k)], W[:, I('goi' + k)], W[:, I('chan' + k)] = l, g, q
    if dd:  # đuôi tách khỏi thân, tay, chân
        D = [doan(a, b) for a, b in zip(dd, dd[1:])]; d_ = np.min([q[1] for q in D], 0); la = (1 - ss(.10, .14, d_)) * ss(.05, .55, np.where(D[0][1] <= np.minimum(D[1][1], D[2][1]) + 1e-9, D[0][0], 1)); W *= (1 - la)[:, None]; k2, k3 = ss(-.25, .25, D[1][0]), ss(-.25, .25, D[2][0]); W[:, I('duoi1')], W[:, I('duoi2')], W[:, I('duoi3')] = la * (1 - k2), la * k2 * (1 - k3), la * k2 * k3
    con = 1 - W.sum(1); hd = ss(*c['co'], y); ng = ss(*c['eo'], y) * (1 - hd); W[:, I('dau')] = con * hd; W[:, I('nguc')] = con * ng; W[:, I('hong')] = con * (1 - hd - ng)
    for _ in range(14): W = .5 * W + .5 * (TB @ W)
    idx = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, idx, 1); w4 = np.round(w4 / w4.sum(1, keepdims=True) * 255); w4[:, 0] += 255 - w4.sum(1)
    b = P.astype('<f4').tobytes() + F.astype('<u4').tobytes() + np.round(N * 127).astype('i1').tobytes() + idx.astype('u1').tobytes() + w4.astype('u1').tobytes() + np.round(lom * 127).astype('i1').tobytes()
    if vung: b += np.round(np.clip(np.stack((vung + [np.full(n, -1.)] * 4)[:4], 1) / .125, -1, 1) * 32767).astype('<i2').tobytes()
    ra = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nv', ten); open(ra + '.bin', 'wb').write(b); json.dump(dict(n=n, f=len(F), xuong=B, vung=len(vung), khop={k: list(map(float, v)) for k, v in J.items()}, mat=mat, thap=float(P[:, 1].min()), cao=float(P[:, 1].max())), open(ra + '.json', 'w')); print(ten, n, 'đỉnh', len(F), 'mặt', len(b) // 1024, 'KB')
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); lam(sys.argv[1], sys.argv[2])
