"""Đạo diễn: xếp giờ từng nhịp, chọn góc máy và ánh sáng, cho biết ở giây t nhân vật và máy quay ra sao."""
import numpy as np
import noi as noi_
from kich_ban import chia
from nhan_vat import MAT, ss, tron
FPS = 24; V3 = lambda *a: np.array(a, float); lp = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k; em = lambda t, a, b: float(ss(a, b, t))
# mỗi dáng cần bề ngang bao nhiêu (tâm, nửa rộng) để tay không bị cắt
RONG = dict(dung=(0, .55), vay=(-.15, .70), goi=(-.05, .60), om=(0, .69), chi=(-.20, .76), ngoi=(0, .58))
LUI = 1.6  # máy lùi ra bao nhiêu: 1 = Ếch cao 70% khung hình, 1.3 = 55%, 1.6 = 45%
def xep(kb, dai):
    """dai: độ dài từng câu nói (giây) theo thứ tự. Trả về phim: T, noi, cu (cú máy), sub, am."""
    N = kb['nhip']; t = 1.35; j = 0; S = []; P = dict(noi=[], cu=S, am=[], sub=[]); toi = 0; dem = 0; truoc = None; coi = [n for n in N if n['k'] != 'canh']; o = (0, 'sang'); moi_noi = False
    if not coi: raise RuntimeError('Kịch bản chưa có câu nào để diễn. Hãy xem kịch bản mẫu.')
    if coi[0]['k'] == 'chuong': t = .3
    for i, n in enumerate(N):
        if n['k'] == 'canh':
            toi = 0; truoc = None; cu_ = o; o = (n['canh'], n['buoi']); moi_noi = moi_noi or bool(S) and o != cu_; t += .3 if S else 0; continue
        sau = next((x for x in N[i + 1:] if x['k'] != 'canh'), None); dau = not S; cuoi = sau is None; t += .9 if moi_noi else 0; m = n.get('mat'); d = n['dang']; moi = None
        if n['k'] == 'noi':
            x = dai[j]; j += 1; a = t; b = a + x; hoi = sau and sau['k'] == 'noi' and n['ai'] == sau['ai'] == 'ech' and n['dang'] == sau['dang'] == 'goi'  # chờ đầu dây bên kia nói
            P['noi'].append((a, j - 1, n['ai'], d == 'goi' and n['ai'] == 'khac')); P['sub'].append((a, b, n['loi'], j - 1, n['ai'])); t = b + (.95 if hoi else .32); d0 = a - (.12 if not hoi else .25)
            if n['ai'] != 'ech' and S: m = S[-1]['mat'] if S[-1]['mat'] in ('buon', 'do') else 'ngo'
            m = m or 'thuong'
        else: a = t; b = a + n['dai']; t = b + .05; d0 = a
        if moi_noi: d0 = a - 1.05  # sang nơi khác: cho xem phòng một nhịp rồi mới nói
        if m not in ('votri', 'buon', 'do', 'canloi') or n['k'] == 'chuong': toi = 0
        # chọn cú máy
        k = n['k']
        if k == 'chuong': c = 'dt'; toi = 0; P['am'].append(('chuong', a))
        elif dau: c = 'mo'
        elif moi_noi and k == 'noi' and not (cuoi and m == 'votri'): c = 'rong'
        elif k == 'lang' and not n.get('nhe') and (m == 'votri' or (sau and sau.get('mat') == 'votri')): c = 'roi'
        elif cuoi and k == 'noi' and (m in ('votri', 'buon', 'canloi') or toi): c = 'cau'
        elif k == 'lang': c = 'can' if d in ('dung', 'goi', 'ngoi') and m in ('do', 'votri', 'canloi') else 'cham'
        elif m == 'ngac' and sum(q['c'] in ('gian', 'dap') for q in S) < 2: c = 'gian' if truoc != 'gian' and b - a > 1.2 and not any(q['c'] == 'gian' for q in S[-5:]) else 'dap'
        elif m == 'nghi': c = 'vong'
        elif m in ('nghiem', 'gian', 'tutin') and truoc != 'thap': c = 'thap'
        elif m == 'buon': c = 'cao' if truoc != 'cao' else 'cham'
        elif m == 'votri': c = 'can' if d in ('dung', 'goi', 'ngoi') else 'cham'
        elif d in ('vay', 'chi', 'om'): c = next(x for x in ('rong', 'truot', 'cham') if x != truoc)
        else: L = ('truot', 'tay', 'cham', 'can', 'vong2'); dem += 1; c = next(x for x in L[dem % 5:] + L if x != truoc)
        bat = toi; toi = 1 if c == 'roi' else toi
        lia = bool(S) and k == 'noi' and not toi and c in ('tay', 'truot', 'cham', 'rong') and (S[-1]['mat'] == 'nghi' or (len(S) % 5 == 4 and S[-1]['c'] not in ('dt', 'mo'))) and d0 - S[-1]['t0'] > 1
        if moi_noi: lia = True
        if S: S[-1]['t1'] = d0; S[-1]['lia_ra'] = lia
        if lia: P['am'].append(('gio', d0 - .32))
        if c == 'gian': P['am'].append(('rung', a + .1, b - a + .4))
        if c == 'dap': P['am'].append(('dap', a + (b - a) * .45))
        if c == 'roi': P['am'] += [('tat', a + .55)] + [('de', a + q) for q in (1.0, 1.65, 2.3) if a + q < b]
        moi_noi = False; S.append(dict(canh=o[0], buoi=o[1], bien=kb['bien'] or noi_.BIEN[o[0]], c=c, t0=d0 if S else 0., t1=None, a=a, b=b, dang=d, mat=m, k=k, ai=n.get('ai'), toi=2 if c == 'roi' and not bat else toi, lia_vao=lia, lia_ra=False, dau=1 if len(S) % 2 else -1, lech=c == 'roi' and (sau or {}).get('mat') == 'votri' or m == 'votri' and c == 'roi')); truoc = c
    K0 = t + .15; P['T'] = K0 + (2.3 if kb['ket'] else .9); S[-1]['t1'] = P['T']
    if kb['ket']: P['ket'] = (K0, P['T'] - .15, kb['ket'])
    P['am'].append(('dan_mo', .15)) if S[0]['c'] == 'mo' else 0; P['am'].append(('dan_ket', K0 - .1)); P['kieu_ket'] = S[-1]['mat']; P['tong'] = noi_.tong(kb['ten']); return P
def phu_de(P, song, sr):  # chia phụ đề, mốc dời về chỗ giọng nghỉ
    R = []
    for a, b, loi, i, ai in P['sub']:
        C = chia(loi); n = np.array([len(x.split()) + .3 for x in C]); n = np.concatenate([[0], np.cumsum(n) / n.sum()]) * (b - a); x = song[i]; h = sr // 100; e = np.convolve(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)), np.ones(6) / 6, 'same')
        for k in range(1, len(C)):
            p, q = int(max(0, n[k] - .28) * 100), int((n[k] + .28) * 100); v = (p + int(np.argmin(e[p:q]))) / 100 if q <= len(e) and q > p else n[k]
            if v - n[k - 1] > .35 and n[k + 1] - v > .35: n[k] = v
        for k, c in enumerate(C): R.append([a + float(n[k]), a + float(n[k + 1]) + (.2 if k == len(C) - 1 else 0), c, ai])
    for u, v in zip(R, R[1:]): u[1] = min(u[1], v[0])
    if P.get('ket'): R.append([*P['ket'], 'ket'])
    return R
def cu_luc(P, t): return next((s for s in P['cu'] if t < s['t1']), P['cu'][-1])
def rung_tay(t, k): return k * .012 * V3(np.sin(t * 1.7) + .5 * np.sin(t * 3.1 + 1), np.sin(t * 2.1 + 2) + .4 * np.sin(t * 3.7), 0)
def may(P, t):
    s = cu_luc(P, t); c, t0, t1, a, b, g = (s[k] for k in ('c', 't0', 't1', 'a', 'b', 'dau')); L = t1 - t0; k = em(t, t0 - .25 * L, t1 + .25 * L); ro = 0; yaw = 0; fc = None; ph = sk = 0; sac = 0; cx, hw = RONG[s['dang']]; hh = hw / .5625 * 1.03; ty = min(1.42, 2.42 - hh); Z = 2.85
    def dat(d, h, x=0, y=1.5, tx=None, tY=None): return V3(cx + x, y, Z + d), V3(cx if tx is None else tx, ty if tY is None else tY, Z), h / d
    if c == 'mo': q = em(t, .55, 2.35); C = lp((-.55, 2.62, 3.75), (.12, 1.35, 6.45), q); C[1] += .25 * np.sin(np.pi * q); C[2] -= .12 * max(0, t - 2.2); G = lp((0, 2.64, 0), (cx * .8, 1.08, Z), q); tn = .47 - (.05 if hw < .74 else .01) * q; fc = 4 - .4 * em(t, .9, 1.9); sac = t < 1.9
    elif c == 'dt': C = lp((.02, 1.30, 5.92), (-.05, 1.33, 5.80), k); G = V3(0, 1.30, Z); tn = .42; ph = 1; sac = 1; sk = .006 * np.sin(int(t * 24) * 2.6) * (((t - a) % .5) < .38 and t < a + 1.45); fc = lp(1.0, 2.9, em(t, a + .55, a + .95))
    elif c == 'truot': C, G, tn = dat(2.4, hh * 1.03, g * (-.95 + 1.15 * k), 1.62 - .12 * k)
    elif c == 'tay': C, G, tn = dat(2.45 - .25 * k, hh * (1.06 - .1 * k), g * -.45, 1.18)
    elif c == 'cham': C, G, tn = dat(2.9 - .5 * k, hh * (1.18 - .2 * k), g * .15, 1.5)
    elif c == 'can': C, G, tn = dat(2.2 - .25 * k, .98 - .10 * k, g * .12, 1.5, 0, 1.50)
    elif c == 'thap': C, G, tn = dat(2.95 - .3 * k, hh * 1.06, g * (.75 - .35 * k), .32 + .1 * k, cx, ty + .06); ro = -3.5 * g
    elif c == 'cao': C, G, tn = dat(2.6 - .3 * k, hh * (1.14 - .06 * k), g * .4, 2.45, cx, ty - .02)
    elif c == 'rong': C, G, tn = dat(3.5 - .3 * k, max(hh, 1.22) * 1.12, g * (-.5 + .4 * k), 1.9 - .6 * k, cx, 1.12)
    elif c in ('vong', 'vong2'): n = .93 if s['dang'] != 'om' else hh; n = n if c == 'vong' else hh; C, G, tn = dat(2.15 - .2 * k, n, g * (1.15 - .55 * k), 1.30, cx * .5, 1.52 if c == 'vong' else ty); ro = g * (8 - 2 * k) if c == 'vong' else 0
    elif c == 'gian': q = em(t, a + .25, max(a + .9, b + .1)); d = 3.6 - 2.48 * q; C, G, tn = dat(d, hh * (1.0 - .07 * q), 0, 1.48)
    elif c == 'dap': q = em(t, a + (b - a) * .4, a + (b - a) * .4 + .33); C, G, tn = dat(2.3, lp(hh, .74, q), 0, 1.55, lp(cx, 0, q), lp(ty, 1.63, q)); C = C + rung_tay(t, .5)
    elif c == 'roi': q = min(1, (t - t0) / L); C = lp((0, 1.42, 6.3), (0, 1.50, 5.05), q * q * (3 - 2 * q)); G = lp((0, 1.12, Z), (0, 1.38, Z), q); tn = .42
    else: q = em(t, t0, t1 + .6); C = lp((g * .25, 1.75, 5.7), (g * .95, 2.95, 6.75), q); G = lp((cx * .5, 1.05, Z), (0, 1.10, 2.75), q); tn = .42 * max(1, hh / 1.28)
    tn = tn * (1 if c == 'dt' else 1 + (LUI - 1) * (.6 if c in ('can', 'dap', 'gian', 'vong') else .75 if c in ('roi', 'cau') else em(t, .55, 2.35) if c == 'mo' else 1))  # cảnh sát mặt lùi ít hơn
    mb = 0
    if c in ('truot', 'tay', 'vong2'): C = C + rung_tay(t, .6)
    if s['lia_ra'] and t > t1 - .26: w = em(t, t1 - .26, t1); yaw = -1.25 * w * w; mb = w
    if s['lia_vao'] and t < t0 + .28: w = 1 - em(t, t0, t0 + .28); yaw = 1.25 * w * w; mb = w
    f = G - C; f /= np.linalg.norm(f); c_, s_ = np.cos(yaw), np.sin(yaw); f = V3(c_ * f[0] + s_ * f[2], f[1], -s_ * f[0] + c_ * f[2]); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); q = np.deg2rad(ro); r, u = r * np.cos(q) + u * np.sin(q), u * np.cos(q) - r * np.sin(q); de = float((V3(0, 1.4, Z) - C) @ f)
    toi = (1. if t > a + .55 else 0.) if s['toi'] == 2 else float(s['toi']); return dict(C=C, r=r, u=u, f=f, tn=float(tn), ph=ph, sk=float(sk), toi=toi, sac=int(sac), ngoi=int(s['dang'] == 'ngoi'), fc=float(fc) if fc else de, mb=mb, de=de)
PHA = np.array([1, 3, 4, 3, 1]) / 12  # đổi vẻ mặt trong khoảng 0,2 giây
def y_dinh(P, t, noi):
    """Vẻ mặt và độ nghiêng muốn có ở giây t (chưa pha): 12 số của MAT rồi tới độ nghiêng."""
    s = cu_luc(P, t); m = s['mat']; b = None; ngh = 0
    if s['c'] == 'dt': m, ngh = ('giat', 0) if t < s['a'] + .42 else ('ngo', -3)
    elif s['c'] == 'roi' and s['lech']: b = tron(float(ss(s['a'] + 1.0, max(s['a'] + 1.6, s['b'] - .35), t))); ngh = 3.5 * float(ss(s['b'] - 1, s['b'] - .4, t))
    else: ngh = {'nghi': -3, 'ngo': -2.5, 'votri': 2, 'canloi': 2.5, 'ngac': 1}.get(m, 0) + (2.4 if m == 'vui' else 1.8) * np.sin(t * (7.5 if m == 'vui' else 5)) * noi
    li, xe, low, nh, cong, nr, sn, ct = b or MAT[m]; q = int(t / 1.1); lx, ly = ((0, 0), (9, 0), (0, 0), (-8, 2), (0, 0), (5, -5))[(q * 5 + q // 6) % 6] if b is None and m not in ('votri', 'do', 'giat', 'ngac') else (0, 0)  # thỉnh thoảng liếc nhẹ
    return np.array([*li, xe, low, nh[0][0] + lx, nh[0][1] + ly, nh[1][0] + lx, nh[1][1] + ly, cong, nr, sn, ct, ngh], float)
def dien(P, i, mieng):
    """Nhân vật ở khung thứ i (24 hình/giây): tham số cho nhan_vat.ve + độ rung ngang (điểm ảnh)."""
    t = i / FPS; s = cu_luc(P, t); d, m = s['dang'], s['mat']; vay = rung = 0; u = t - s['t0']; h = 1 / FPS
    mo, ro = (sum(w * mieng(max(0, t + q * h))[k] for q, w in ((-1, .22), (0, .56), (1, .22))) for k in (0, 1)); noi = lambda x: min(1, 5 * sum(mieng(max(0, x + q * h))[0] for q in range(-3, 4)) / 7)
    v = sum(w * y_dinh(P, max(0, t - q * h), noi(max(0, t - q * h))) for q, w in enumerate(PHA)); ngh = v[12] + .7 * np.sin(t * 1.35 + .6)
    def nhay(q): return float(ss(0, .08, q) * (1 - ss(.12, .24, q)))  # chớp mắt: khép nhanh, mở chậm hơn
    k = int(t / 2.7); z = (k * 7919 % 13) / 13; q = t - (k * 2.7 + .4 + 1.5 * z); chop = (nhay(q),) * 2
    if m == 'votri': chop = (chop[0], nhay(q - .26))
    if s['c'] == 'roi' and s['lech']: chop = (nhay(t - s['a'] - .5),) * 2
    if s['c'] == 'dt' and t < s['a'] + .42: rung = 6 * np.sin(2 * np.pi * 6 * (t - s['a']))
    if d == 'om' and (m == 'ngac' or noi(t) > .05): rung = 3 * np.sin(2 * np.pi * 6 * t) * (1 if m == 'ngac' else noi(t))
    if d == 'vay': vay = -8.5 * (1 - np.cos(2 * np.pi * (1.3 if m == 'votri' else 2.1) * u)) * (1 - float(ss(s['b'] + .1, s['b'] + .7, t)))
    # đổi dáng: nhún xuống trước, bật lên sau rồi tắt dần, để mắt không thấy ảnh bị thay
    j = P['cu'].index(s); doi = lambda a, b: .055 if 0 <= a and b < len(P['cu']) and P['cu'][a]['dang'] != P['cu'][b]['dang'] else 0.
    bep = doi(j - 1, j) * np.exp(-u * 8) * np.cos(u * 20) + doi(j, j + 1) * float(ss(s['t1'] - .15, s['t1'], t)) + .008 * np.sin(t * 2.5) + .012 * mo; f = lambda x, n: round(float(x), n)
    v = [f(x, 3) for x in v]; mat = ((v[0], v[1]), v[2], v[3], ((v[4], v[5]), (v[6], v[7])), v[8], v[9], v[10], v[11])
    return dict(dang=d, mat=mat, mo=f(mo, 3), rong=f(ro, 2), chop=[f(x, 3) for x in chop], ngh=f(ngh, 2), bep=f(bep, 4), vay=f(vay, 2)), rung
