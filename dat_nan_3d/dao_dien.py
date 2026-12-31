"""Đạo diễn: xếp giờ từng nhịp, chọn góc máy và ánh sáng, cho biết ở giây t máy quay ở đâu và từng người đang diễn gì (web/dien.js vẽ theo)."""
import numpy as np
import noi as noi_
from kich_ban import chia
NV = ('ech', 'capy', 'meo', 'luoi'); ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
FPS = 24; V3 = lambda *a: np.array(a, float); lp = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k; em = lambda t, a, b: float(ss(a, b, t))
# mỗi dáng cần bề ngang bao nhiêu (tâm, nửa rộng) để tay không bị cắt
RONG = dict(dung=(0, .55), vay=(-.15, .70), goi=(-.05, .60), om=(0, .69), chi=(-.20, .76), ngoi=(0, .58)); RONG_CAPY = dict(dung=(0, .57), vay=(-.10, .68), goi=(-.03, .60), om=(0, .72), chi=(-.18, .80), ngoi=(0, .56))
RONG3 = dict(vao=.80, chay=.80, ra=.80, nga=1.0, mua=.80, nhay=.70, vai=.72, nanh=.68, giam=.62, ngu=.58); DI = ('vao', 'chay', 'ra', 'nga', 'mua')  # dáng cần nhiều chỗ thì lấy cảnh rộng
LECH = .62  # hai người đứng cách giữa phòng bao xa (mét): Ếch bên phải, người kia bên trái
NGHE = dict(ech=dict(gian='buon', ngac='ngo'), capy=dict(votri='canloi', do='canloi', canloi='canloi', tutin='nghi', vui='thuong', buon='nghiem'), meo=dict(gian='do', ngac='ngo', votri='canloi', vui='thuong'), luoi=dict(gian='thuong', ngac='thuong', canloi='thuong', vui='vui'))  # người nghe tỏ vẻ gì
NEN = dict(ech='ngo', capy='nghiem', meo='do', luoi='thuong')  # lúc nghe thường thì mặt thế nào
LUI = 1.6  # máy lùi ra bao nhiêu: 1 = Ếch cao 70% khung hình, 1.3 = 55%, 1.6 = 45%
NGHI = .75; NGA = (1.60, 2.05)  # nghỉ giữa hai câu (giây); cú ngã: mông rồi lưng chạm sàn lúc nào. Khớp với nga() ở web/dien.js
def chon_nhan(N):  # điểm nhấn: người viết đánh dấu thì theo, không thì tự chọn 1-3 chỗ, ưu tiên câu chốt, cú ngã, chỗ cạn lời, ngạc nhiên
    C = [n for n in N if n['k'] not in ('canh', 'chuong')]
    if any(n.get('nhan') for n in C): return
    D = [(6 * (n['dang'] == 'nga') or 5 * (i == len(C) - 1) or 4 * (n['k'] == 'lang' and n['mat'] in ('canloi', 'do', 'votri')) or 3 * (n.get('mat') == 'ngac'), i) for i, n in enumerate(C)]; L = []
    for d, i in sorted(D, key=lambda x: (-x[0], -x[1])):
        if d and len(L) < max(1, min(3, round(len(C) / 3))) and all(abs(i - j) > 1 for j in L): L.append(i); C[i]['nhan'] = True
def dan_vai(N):  # mỗi cảnh có những ai đứng trong phòng; gọi điện thì người kia chỉ có tiếng
    hien = None; goi = False
    for n in N:
        if n['k'] == 'canh' or hien is None: hien = list(dict.fromkeys(n.get('co', []) if n['k'] == 'canh' else [])); goi = False
        if n['k'] != 'canh':
            if n.get('ai') in NV: goi = n['ai'] if n['dang'] == 'goi' and goi in (False, n['ai']) else False if goi == n['ai'] else goi
            if n.get('ai') in NV and n['ai'] not in hien and not (goi and n['ai'] != goi): hien.append(n['ai'])
        n['co'] = hien
    for n in N:
        if not n['co']: n['co'].append('ech')
        del n['co'][2:]
def be_rong(s):  # tâm và nửa bề ngang cần thấy, tính từ chỗ đứng
    d = s['dang']; h = -np.sign(s['vi'][s['chinh']]); cx, hw = (0, RONG3[d]) if d in RONG3 else (RONG if s['chinh'] == 'ech' else RONG_CAPY)[d]; return (abs(cx) * h if d == 'chi' else -abs(cx) * h if d == 'vay' else 0) if h and d in ('chi', 'vay') else cx, hw
def xep(kb, dai):
    """dai: độ dài từng câu nói (giây) theo thứ tự. Trả về phim: T, noi, cu (cú máy), sub, am."""
    N = kb['nhip']; t = 1.35; j = 0; S = []; P = dict(noi=[], cu=S, am=[], sub=[]); toi = 0; dem = 0; truoc = None; coi = [n for n in N if n['k'] != 'canh']; o = (0, 'sang'); moi_noi = False; T_ = {}; cach = 0; moi_canh = 0; dan_vai(N); chon_nhan(N); an = set(); P.update(rung=[], khe=[]); giu = 0
    def cho(i):  # ai còn ở ngoài lúc mở cảnh: người mà việc đầu tiên trong cảnh là đi vào
        V = {}
        for x in N[i:]:
            if x['k'] == 'canh': break
            if x.get('ai') in NV: V.setdefault(x['ai'], x['dang'])
        return {a for a, d in V.items() if d in ('vao', 'chay')}
    if N and N[0]['k'] != 'canh': an = cho(0)
    if not coi: raise RuntimeError('Kịch bản chưa có câu nào để diễn. Hãy xem kịch bản mẫu.')
    if coi[0]['k'] == 'chuong': t = .3
    for i, n in enumerate(N):
        if n['k'] == 'canh':
            moi_canh += 1; toi = 0; truoc = None; T_ = {}; an = cho(i + 1); cu_ = o; o = (n['canh'], n['buoi']); moi_noi = moi_noi or bool(S) and o != cu_; t += .3 if S else 0; continue
        sau = next((x for x in N[i + 1:] if x['k'] != 'canh'), None); dau = not S; cuoi = sau is None; t += .9 if moi_noi else 0; m = n.get('mat'); d = n['dang']; hien = n['co']; hai = len(hien) == 2
        ai = n.get('ai') or (sau or {}).get('ai'); trong = ai in hien; ai = ai if trong else S[-1]['chinh'] if S and S[-1]['chinh'] in hien else 'ech' if 'ech' in hien else hien[0]
        if n.get('ai') != ai and (ai != 'ech' or n.get('ai') in NV): d = T_.get(ai, 'dung')
        if ai in an and trong and d not in ('vao', 'chay'): d = 'vao'  # đã đi ra mà nói tiếp thì đi vào lại
        vao = d in ('vao', 'chay') and trong; an_ = set(an) - ({ai} if vao else set()); doi = hai and not an_
        if n['k'] == 'noi':
            nh = bool(n.get('nhan')) and trong; som = nh and d not in ('vao', 'chay', 'nga') and not dau; t += (.9 if dau else 1.35) * vao + .8 * som + .3 * (nh and d == 'nga'); x = dai[j]; j += 1; a = t; b = a + x; hoi = sau and sau['k'] == 'noi' and n['ai'] == sau['ai'] in NV and n['dang'] == sau['dang'] == 'goi'  # chờ đầu dây bên kia nói
            P['noi'].append((a, j - 1, n['ai'], d == 'goi' and n['ai'] not in hien and n['ai'] != 'ke')); P['sub'].append((a, b, n['loi'], j - 1, n['ai'])); t = b + (1.2 if hoi else NGHI) + .7 * nh; d0 = a - (1.6 if vao else 1.2 if som else .25 if hoi else .35); t += {'ra': 1.9, 'nga': NGA[1] + 1.0}.get(d, 0) if trong else 0; P['khe'] += [j - 1] if som and m == 'ngac' else []
            if not trong and S: m = S[-1]['mat'] if S[-1]['mat'] in ('buon', 'do') else 'ngo'
            m = m or 'thuong'
        else: nh = bool(n.get('nhan')); a = t; b = a + max(n['dai'], 2.6 * nh); t = b + (.45 if n['k'] == 'lang' else .05); d0 = a
        if vao and dau: P['vao'] = max(0., a - 1.6)
        if moi_noi: d0 = a - 1.05  # sang nơi khác: cho xem phòng một nhịp rồi mới nói
        if m not in ('votri', 'buon', 'do', 'canloi') or n['k'] == 'chuong' or d in ('vao', 'chay', 'ra', 'mua'): toi = 0
        # chọn cú máy
        k = n['k']
        if k == 'chuong': c = 'dt'; toi = 0; P['am'].append(('chuong', a))
        elif dau: c = 'mo'
        elif trong and d in DI and (doi or not (cuoi and d == 'nga')): c = 'doi' if hai else 'rong'
        elif moi_noi and k == 'noi' and not (cuoi and m == 'votri'): c = 'doi' if doi else 'rong'
        elif k == 'lang' and not n.get('nhe') and (m == 'votri' or (sau and sau.get('mat') == 'votri')): c = 'roi'
        elif nh and trong and d not in ('nhay', 'giam', 'mua'): c = 'nhan'
        elif cuoi and k == 'noi' and (m in ('votri', 'buon', 'canloi') or toi): c = 'cau'
        elif doi and not toi and m != 'votri' and (truoc != 'doi' or giu < 3): c = 'doi'  # hai người: đứng máy nhìn cả hai qua vài câu
        elif k == 'lang': c = 'can' if d in ('dung', 'goi', 'ngoi') and m in ('do', 'votri', 'canloi') else 'cham'
        elif S and not toi and giu < 2 and truoc in ('truot', 'tay', 'cham', 'thap', 'cao', 'rong', 'vong2') and S[-1]['chinh'] == ai and S[-1]['canh_so'] == moi_canh and m not in ('ngac', 'votri') and d not in RONG3: c = truoc  # một người: giữ góc máy qua hai câu
        elif m == 'ngac' and sum(q['c'] in ('gian', 'dap') for q in S) < 1: c = 'gian' if b - a > 1.2 else 'dap'
        elif m == 'nghi': c = 'vong'
        elif m in ('nghiem', 'gian', 'tutin') and truoc != 'thap': c = 'thap'
        elif m == 'buon': c = 'cao' if truoc != 'cao' else 'cham'
        elif m == 'votri': c = 'can' if d in ('dung', 'goi', 'ngoi') else 'cham'
        elif d in ('vay', 'chi', 'om'): c = next(x for x in ('rong', 'truot', 'cham') if x != truoc)
        else: L = ('truot', 'tay', 'cham', 'can', 'vong2'); dem += 1; c = next(x for x in L[dem % 5:] + L if x != truoc)
        bat = toi; toi = 1 if c == 'roi' else toi
        lia = moi_noi; tiep = bool(S) and c == truoc and not moi_noi and S[-1]['canh_so'] == moi_canh and (c == 'doi' or S[-1]['chinh'] == ai and c in ('truot', 'tay', 'cham', 'thap', 'cao', 'rong', 'vong2')); giu = giu + 1 if tiep else 1
        if S: S[-1]['t1'] = d0; S[-1]['lia_ra'] = lia
        if lia: P['am'].append(('gio', d0 - .32))
        if c == 'gian': P['am'].append(('rung', a + .1, b - a + .4))
        if c == 'dap': P['am'].append(('dap', a + (b - a) * .45))
        if c == 'roi': P['am'] += [('tat', a + .55)] + [('de', a + q) for q in (1.0, 1.65, 2.3) if a + q < b]
        moi_noi = False; cach = 0 if c in ('doi', 'mo') else cach + 1; T_[ai] = d if d in ('goi', 'ngu') else 'ngoi' if trong and n.get('ngoi') else 'dung'; G_ = P.setdefault('_g', {}); G_[ai] = bool(n.get('ngoi')) if trong and n.get('ai') == ai else G_.get(ai, False) and d == 'ngoi'; kia = next((x for x in hien if x != ai), None)
        phu = None if kia is None else dict(ai=kia, dang=T_.get(kia, 'dung'), ngoi=G_.get(kia, False), mat=NGHE[kia].get(m, NEN[kia]) if n.get('ai') == ai and k == 'noi' else NEN[kia])
        S.append(dict(chinh=ai, phu=phu, vi={x: (LECH if x == 'ech' or 'ech' not in hien and q else -LECH) if hai else 0. for q, x in enumerate(hien)}, vang=sorted(an_), ngoi=G_[ai], moi=not S or (S[-1]['canh'], S[-1]['buoi']) != o or moi_canh != S[-1]['canh_so'], canh_so=moi_canh, canh=o[0], buoi=o[1], bien=kb['bien'] or noi_.BIEN[o[0]], c=c, t0=d0 if S else 0., t1=None, a=a, b=b, dang=d, mat=m, k=k, ai=n.get('ai'), toi=2 if c == 'roi' and not bat else toi, lia_vao=lia, lia_ra=False, nhan=nh, tiep=tiep, dau=S[-1]['dau'] if tiep else 1 if len(S) % 2 else -1, lech=c == 'roi' and (sau or {}).get('mat') == 'votri' or m == 'votri' and c == 'roi')); truoc = c
        an = an_ | ({ai} if d == 'ra' and trong else set()); moc = (b + (.05 if d == 'nga' else .1) if k == 'noi' else a) if d in ('ra', 'nga') else d0
        if trong and d in ('vao', 'chay', 'ra'): u_ = {'ech': (.27, .17), 'luoi': (.22, .13)}.get(ai, (.17, .11))[d == 'chay']; P['am'] += [('buoc', (P.get('vao', 0) if dau else moc) + q * u_, .05 if ai in ('ech', 'meo') else .08) for q in range(1, int((1.7 if d == 'ra' else 2.1 if d == 'vao' else 1.0) / u_))]
        if trong and d == 'nga': S[-1]['nga_t'] = moc + NGA[1]; P['am'] += [('dap', moc + NGA[0]), ('bich', moc + NGA[1])]; P['rung'].append(moc + NGA[1])
        if trong and d == 'giam': P['am'] += [('buoc', d0 + .12 + .34 * (q + .8), .22) for q in range(max(3, int((max(b - d0, 1.1)) / .34)))]
    K0 = t + .15; P['T'] = K0 + (2.3 if kb['ket'] else .9); S[-1]['t1'] = P['T']
    for i, s in enumerate(S):  # các câu quay chung một góc máy: máy trôi một mạch, khung đủ rộng cho dáng rộng nhất
        if s['tiep']: continue
        q = [s]
        for x in S[i + 1:]:
            if not x['tiep']: break
            q.append(x)
        r = max((be_rong(x) for x in q), key=lambda z: z[1])
        for x in q: x.update(g0=s['t0'], g1=q[-1]['t1'], cx=float(r[0]), hw=float(r[1]))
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
    s = cu_luc(P, t); c, t0, t1, a, b, g = (s[k] for k in ('c', 't0', 't1', 'a', 'b', 'dau')); L = t1 - t0; k = em(t, t0 - .25 * L, t1 + .25 * L); t0, t1 = s['g0'], s['g1']; L = t1 - t0; k = em(t, t0 - .25 * L, t1 + .25 * L); ro = 0; yaw = 0; fc = None; ph = sk = 0; sac = 0; cx, hw = s['cx'], s['hw']; fx = s['vi'][s['chinh']]; g = (1 if fx < 0 else -1) if fx and c in ('truot', 'tay', 'vong', 'vong2', 'thap') else g; hh = hw / .5625 * 1.03; ty = min(1.42, 2.42 - hh); Z = 2.85
    def dat(d, h, x=0, y=1.5, tx=None, tY=None): return V3(cx + x, y, Z + d), V3(cx if tx is None else tx, ty if tY is None else tY, Z), h / d
    if c == 'mo': q = em(t, .55, 2.35); C = lp((-.55, 2.62, 3.75), (.12, 1.35, 6.45), q); C[1] += .25 * np.sin(np.pi * q); C[2] -= .12 * max(0, t - 2.2); G = lp((0, 2.64, 0), (cx * .8, 1.08, Z), q); tn = .47 - (.05 if hw < .74 else .01) * q; fc = 4 - .4 * em(t, .9, 1.9); sac = t < 1.9
    elif c == 'dt': C = lp((.02, 1.30, 5.92), (-.05, 1.33, 5.80), k); G = V3(0, 1.30, Z); tn = .42; ph = 1; sac = 1; sk = .006 * np.sin(int(t * 24) * 2.6) * (((t - a) % .5) < .38 and t < a + 1.45); fc = lp(1.0, 2.9, em(t, a + .55, a + .95))
    elif c == 'doi': fx = 0; C = V3(g * (-.35 + .2 * k), 1.6, Z + 3.75 - .15 * k); G = V3(0, 1.10, Z); tn = 2.2 / (3.75 - .15 * k)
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
    elif c == 'nhan': q = em(t, t0, t1 + .3); C, G, tn = dat(2.55 - .5 * q, lp(hh * 1.06, .80 if s['dang'] in ('dung', 'goi', 'ngoi') else hh * .92, q), g * .12, 1.5, lp(cx, cx * .4, q), lp(ty, 1.50 if hw < .6 else ty, q))  # điểm nhấn: tiến thật chậm vào mặt
    elif c == 'roi': q = min(1, (t - t0) / L); C = lp((0, 1.42, 6.3), (0, 1.50, 5.05), q * q * (3 - 2 * q)); G = lp((0, 1.12, Z), (0, 1.38, Z), q); tn = .42
    else: q = em(t, t0, t1 + .6); C = lp((g * .25, 1.75, 5.7), (g * .95, 2.95, 6.75), q); G = lp((cx * .5, 1.05, Z), (0, 1.10, 2.75), q); tn = .42 * max(1, hh / 1.28)
    tn = tn * (1 if c in ('dt', 'doi') else 1 + (LUI - 1) * (.6 if c in ('can', 'dap', 'gian', 'vong', 'nhan') else .75 if c in ('roi', 'cau') else em(t, .55, 2.35) if c == 'mo' else 1))  # cảnh sát mặt lùi ít hơn
    if fx:  # đứng lệch thì dời cả máy; mở phim nhìn cả hai, cú cuối kéo dần ra giữa
        e = 0 if c == 'mo' else 1 - .5 * em(t, t0, t1) if c == 'cau' else 1; C = C + V3(fx * e, 0, 0); G = G + V3(fx * e, 0, 0); C[0] = np.clip(C[0], -1.9, 1.9)
    mb = 0
    if c in ('truot', 'tay', 'vong2'): C = C + rung_tay(t, .6)
    for x in P['rung']:  # ngã "bịch" thì máy nảy nhẹ
        if 0 <= t - x < .6: C = C + V3(0, .030 * np.exp(-8 * (t - x)) * np.cos((t - x) * 42), 0); G = G + V3(0, .055 * np.exp(-8 * (t - x)) * np.cos((t - x) * 42), 0)
    if s['lia_ra'] and t > t1 - .26: w = em(t, t1 - .26, t1); yaw = -1.25 * w * w; mb = w
    if s['lia_vao'] and t < t0 + .28: w = 1 - em(t, t0, t0 + .28); yaw = 1.25 * w * w; mb = w
    f = G - C; f /= np.linalg.norm(f); c_, s_ = np.cos(yaw), np.sin(yaw); f = V3(c_ * f[0] + s_ * f[2], f[1], -s_ * f[0] + c_ * f[2]); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); q = np.deg2rad(ro); r, u = r * np.cos(q) + u * np.sin(q), u * np.cos(q) - r * np.sin(q); de = float((V3(s['vi'][s['chinh']], 1.4, Z) - C) @ f)
    toi = (1. if t > a + .55 else 0.) if s['toi'] == 2 else float(s['toi']); return dict(C=C, r=r, u=u, f=f, tn=float(tn), ph=ph, sk=float(sk), toi=toi, sac=int(sac), fx=s['vi'][s['chinh']], fc=float(fc) if fc else de, mb=mb, de=de)
def vai(P):
    """Từng người diễn gì theo thời gian -> {người: [đoạn]}, web/dien.js đọc."""
    R = {x: [] for x in NV}
    for s in P['cu']:
        for x, cho in s['vi'].items():
            la = x == s['chinh']; r = s if la else s['phu']; kia = next((y for y in s['vi'] if y != x and y not in s['vang']), None); di = r['dang'] in ('vao', 'chay')
            R[x].append(dict(t0=P['vao'] if s is P['cu'][0] and di else s['t0'], t1=s['t1'], a=s['a'], b=s['b'], dang=r['dang'], mat=r['mat'], ngoi=bool(r['ngoi']), x=cho, kx=None if kia is None else s['vi'][kia], noi=la and s['k'] == 'noi' and s['ai'] == x, vang=x in s['vang'], ben=(1 if cho > 0 else -1) if cho else (-1 if di else 1), moi=s['moi'] or not R[x] or R[x][-1]['cs'] != s['canh_so'], cs=s['canh_so'], reo=la and s['c'] == 'dt', nhan=la and s['nhan'], ngt=None if la else s.get('nga_t')))
        for x in NV:
            if x not in s['vi']: R[x].append(dict(t0=s['t0'], t1=s['t1'], a=0, b=0, dang='dung', mat='thuong', ngoi=False, x=0, kx=None, noi=False, vang=True, ben=1, moi=True, cs=s['canh_so'], reo=False))
    return R
