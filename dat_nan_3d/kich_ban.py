"""Kịch bản chữ -> danh sách nhịp phim (câu nói, chuông, im lặng, hành động) + lời cảnh báo cho người viết."""
import re, unicodedata
import noi as noi_
bo = lambda s: ' '.join(re.sub(r'[^\w\s]', ' ', unicodedata.normalize('NFC', s).lower()).split())
co = lambda t, L: any(f' {x} ' in f' {t} ' for x in L)
MAT = [('votri', ['vô tri', 'ngố', 'ngáo', 'lú', 'mắt lệch', 'lệch', 'ngây ngô']), ('canloi', ['cạn lời', 'chán', 'chịu thua', 'ngán', 'liếc']), ('do', ['đơ', 'đứng hình', 'ngẩn', 'não trống', 'tỉnh bơ', 'lạnh', 'vô cảm']),
       ('tutin', ['tự tin', 'vênh', 'đắc ý', 'tự hào', 'kiêu', 'đắc thắng', 'nham hiểm']), ('ngac', ['ngạc nhiên', 'sốc', 'hoảng', 'hốt hoảng', 'sợ', 'há hốc', 'giật mình', 'bất ngờ', 'chợt hiểu']), ('nghi', ['suy nghĩ', 'nghĩ', 'ngẫm', 'đắn đo', 'tính toán']),
       ('gian', ['giận', 'tức', 'cáu', 'quát', 'bực', 'gắt']), ('buon', ['buồn', 'khóc', 'lo', 'lo lắng', 'thất vọng', 'tủi', 'mếu', 'xin lỗi', 'mệt']), ('nghiem', ['nghiêm túc', 'nghiêm', 'quyết tâm', 'trịnh trọng']),
       ('ngo', ['ngơ', 'ngơ ngác', 'tò mò', 'thắc mắc', 'khó hiểu', 'bối rối', 'nghi ngờ', 'hỏi']), ('vui', ['vui', 'cười', 'hớn hở', 'mừng', 'phấn khởi', 'hào hứng', 'tươi', 'hạnh phúc', 'hiền']), ('thuong', ['bình thường', 'thường', 'tự nhiên'])]
DANG = [('mua', ['nhảy múa', 'múa', 'lắc mông', 'nhảy nhót', 'quẩy']), ('nhay', ['nhảy lên', 'nhảy cẫng', 'bật nhảy', 'nhảy cóc', 'nhảy']), ('ra', ['đi ra', 'chạy ra', 'bỏ đi', 'bước ra', 'rời đi', 'đi về', 'quay lưng đi', 'bỏ chạy']), ('chay', ['chạy vào', 'chạy tới', 'chạy lại', 'chạy']), ('vao', ['đi vào', 'bước vào', 'vào phòng', 'đi tới', 'xuất hiện']),
        ('nga', ['ngã ngửa', 'ngã', 'té', 'lăn ra', 'đổ rầm', 'ngất', 'xỉu']), ('ngu', ['ngủ gật', 'ngủ', 'buồn ngủ']), ('vai', ['nhún vai']), ('nanh', ['chống nạnh', 'chống hông']), ('giam', ['giậm chân', 'dậm chân', 'giãy nảy']), ('goi', ['gọi điện', 'nghe điện thoại', 'nghe máy', 'nhấc máy', 'cầm điện thoại', 'gọi']), ('vay', ['vẫy tay', 'vẫy', 'chào', 'giơ tay']), ('om', ['ôm đầu', 'ôm mặt', 'vò đầu']), ('chi', ['chỉ tay', 'chỉ', 'trỏ']), ('ngoi', ['ngồi', 'ngồi xuống']), ('dung', ['đứng', 'đứng dậy', 'cúp máy', 'buông tay', 'tắt máy'])]
NGOI = ['ngồi', 'ngồi xuống']; NGOI_DUOC = ('ngoi', 'goi', 'vay', 'om', 'chi', 'vai', 'ngu')  # các dáng làm được khi đang ngồi
GIU = dict(vao=2.8, chay=2.0, ra=2.4, nga=4.0, ngu=3.2, mua=3.6, nhay=2.4, giam=2.2, vai=2.2); NHAN = ('nhấn', 'nhấn mạnh', 'điểm nhấn'); co_nhan = lambda s: any(bo(x) in NHAN for x in re.split(r'[,;:]', s or ''))  # người viết tự chọn điểm nhấn  # hành động không lời kéo dài bao lâu (giây)
# ai có hình: từ nhận ra trong VAI hoặc tên. Khớp với DN.hinh ở web/src/anime.html
HINH = {'ech': ['ếch', 'cóc', 'nhái'], 'capy': ['capybara', 'capypara', 'capy', 'chuột lang'], 'meo': ['mèo', 'miu'], 'luoi': ['lười']}; CHAC = {**HINH, 'luoi': ['con lười', 'chú lười', 'bạn lười', 'bác lười', 'cô lười']}; SEP = ['sếp', 'giám đốc', 'tổng giám đốc', 'ông chủ', 'trưởng phòng', 'quản lý', 'chủ tịch']; GIAU = ['giấu mặt', 'chỉ có tiếng', 'không hình']; GIONG = {'ech': 'Quốc Tuấn', 'capy': 'Phạm Tuyên', 'meo': 'Ngọc Huyền', 'luoi': 'Thiền Tâm Đức', 'khac': 'Trúc Ly', 'ke': 'Thanh Bình'}
CHUONG = ['chuông', 'reo', 'điện thoại rung', 'đổ chuông']; LANG = ['im lặng', 'lặng', 'nín thở', 'dừng lại', 'khựng']
SO = {'một': 1, 'hai': 2, 'ba': 3, 'bốn': 4, 'năm': 5}
GHEP = set('ờ ha|hôm nay|hôm qua|hôm kia|ngày mai|bây giờ|công ty|khách hàng|nhân viên|giám đốc|điện thoại|báo cáo|văn phòng|tại sao|vì sao|làm sao|thế nào|như thế|bao giờ|bao nhiêu|không phải|có thể|tăng lương|nghỉ việc|đi làm|đi ngủ|đầu tiên|cuối cùng|luôn luôn|bắt đầu|cảm ơn|xin lỗi|đồng nghiệp|cà phê|máy tính|cuộc họp|hạn cuối'.split('|'))
def tim(t, B): return next((k for k, L in B if co(t, L)), None)
def doc_ngoac(chu, bao, noi):
    t = bo(chu); m, d = tim(t, MAT), tim(t, DANG)
    for x in re.split(r'[,;]', chu):
        if x.strip() and bo(x) not in NHAN and not tim(bo(x), MAT) and not tim(bo(x), DANG): bao.append(f'"{x.strip()}" ở câu "{noi[:30]}": máy chưa diễn được, bỏ qua')
    return m, d
def chia(chu, n=5):  # phụ đề: ngắt theo dấu câu rồi theo số chữ
    R = []
    for v in re.findall(r'[^,.!?…;:]+[,.!?…;:]*', chu):
        w = v.split(); k = -(-len(w) // (n + 1)) or 1; moc = [len(w) * i // k for i in range(k + 1)]
        for i in range(1, k):  # không cắt đôi từ ghép hay gặp
            if ' '.join(w[moc[i] - 1:moc[i] + 1]).lower() in GHEP: moc[i] -= 1
        for i in range(k):
            x = w[moc[i]:moc[i + 1]]
            if x: R.append(' '.join(x))
    G = []
    for x in R:  # mẩu một, hai chữ thì dồn vào mẩu trước, trừ câu cảm như "Dạ?"
        if G and len(x.split()) <= 2 and G[-1][-1] not in '.!?…' and len((G[-1] + x).split()) <= n + 1: G[-1] += ' ' + x
        elif G and len(G[-1].split()) <= 2 and G[-1][-1] in ',;:' and len((G[-1] + ' ' + x).split()) <= n + 1 + (len(G[-1].split()) == 1): G[-1] += ' ' + x  # "À," không đứng một mình
        else: G.append(x)
    return G or [chu]
def doc(s, chon=''):  # chon: giọng của Ếch chọn trên web, thắng giọng ghi trong kịch bản
    kb = {'ten': 'Phim đất nặn', 'nhip': [], 'ket': '', 'bao': [], 'bien': '', 'bai': ''}; N, bao = kb['nhip'], kb['bao']; ai_ = {}; giong = {}; DA = {k: None for k in HINH}; NG = {k: False for k in HINH}; tiep = 0; o_day = []; chinh = lambda: 'ech' if 'ech' in o_day or not o_day else o_day[0]  # người diễn khi kịch bản không ghi tên
    D = [x.strip() for x in unicodedata.normalize('NFC', s).replace('\r', '').split('\n')]; coten = any(re.match(r'^[^:\[\]]{1,30}(\([^)]*\))?\s*:\s*\S', x) and not re.match(r'^(TÊN|VAI|CẢNH|KẾT|BIỂN|NHẠC|BÀI ĐĂNG)\b', x, re.I) for x in D)
    def la(ten, ta=''):  # tên trong kịch bản -> nhân vật có hình, hoặc 'khac' (chỉ có tiếng). Mỗi hình chỉ một người dùng.
        t = bo(ten); u = bo(ta)
        if t in ai_: return ai_[t]
        k = 'khac' if co(u, GIAU) else next((k for k, L in HINH.items() if t in L), None) or next((k for k, L in CHAC.items() if co(u, L) or bo(re.split('[,;]', ta)[0]) in HINH[k]), None) or next((k for k, L in HINH.items() if co(t, L)), None) or ('capy' if t in SEP or any(u == x or u.startswith(x + ' ') for x in SEP) else 'khac')
        if k != 'ech' and k in ai_.values() and k != 'khac': bao.append(f'"{ten.strip()}" trùng hình với người khác, chỉ nghe tiếng'); k = 'khac'
        ai_[t] = k; return k
    def the(ai, t, d):  # đang ngồi hay đứng
        if d and d not in NGOI_DUOC: NG[ai] = False
        if co(t, NGOI): NG[ai] = True
        return NG[ai]
    def them(chu, ngoac, ten, nguoi):
        chu = chu.strip().strip('"“”'); m, d = doc_ngoac(ngoac or '', bao, chu) if nguoi in HINH else (None, None); t = bo(chu); dang = DA.get(nguoi if nguoi in HINH else 'ech')
        if not re.search(r'\w', chu): N.append(dict(k='lang', dai=1.8, mat=m or 'do', dang=d or dang or 'dung', ai=nguoi if nguoi in HINH else None, ngoi=NG.get(nguoi, False), nhan=co_nhan(ngoac))); return
        if nguoi in HINH:
            ng = the(nguoi, bo(ngoac or ''), d); dang = d or (dang if dang == 'goi' else 'goi' if re.search(r'xin nghe|^a ?lô|^alo', t) else 'vay' if re.match(r'(xin )?chào', t) else 'ngoi' if ng else 'dung')
            m = m or ('ngo' if chu.rstrip().endswith('?') else 'thuong' if nguoi != 'capy' else 'gian' if chu.rstrip().endswith('!') else 'nghiem'); DA[nguoi] = dang
        N.append(dict(k='noi', loi=chu, ai=nguoi, ten=ten, giong=nguoi == 'ech' and chon or giong.get(bo(ten or ''), GIONG[nguoi]), mat=m, dang=dang or 'dung', ngoi=NG.get(nguoi, False), nhan=co_nhan(ngoac)))
    for l in D:
        if not l or l.startswith(('#', '//', '```')): continue
        l = re.sub(r'\*\*|^[-•]\s+', '', l); m = re.match(r'^(TÊN(?: PHIM)?|VAI|CẢNH|KẾT|BIỂN|NHẠC|BÀI ĐĂNG|KIỂU|KHUNG)\s*\d*\s*[:.]\s*(.*)', l, re.I)
        if tiep: kb['bai'] += l + '\n'; continue
        if m:
            k, v = m[1].upper(), m[2].strip()
            if k.startswith('TÊN'): kb['ten'] = v or kb['ten']
            elif k == 'KẾT': kb['ket'] = ' '.join(x.strip() for x in v.split('|'))
            elif k == 'BIỂN': kb['bien'] = v[:22].upper()
            elif k == 'BÀI ĐĂNG': tiep = 1; kb['bai'] += v + '\n' if v else ''
            elif k == 'VAI':
                for p in v.split(';'):
                    a, _, b = p.partition('='); g = re.search(r'giọng\s+([^,;]+)', b, re.I)
                    if bo(a): la(a, re.sub(r'giọng\s+[^,;]+', '', b, flags=re.I))
                    if g: giong[bo(a)] = g[1].strip()
            elif k == 'CẢNH':
                noi, _, ng = v.partition('|'); DA.update({k: None for k in DA}); NG.update({k: False for k in NG}); ca, bu, muc = noi_.tim(bo(noi), co)
                if muc: bao.append(f'Chưa có cảnh "{noi.strip()}", tạm dùng {noi_.TEN[ca]}')
                for x in ng.split(','):
                    if x.strip() and la(x) == 'khac' and bo(x) not in giong: bao.append(f'Chưa có hình nhân vật "{x.strip()}", chỉ nghe tiếng')
                o_day = list(dict.fromkeys(la(x) for x in ng.split(',') if x.strip() and la(x) in HINH)); N.append(dict(k='canh', canh=ca, buoi=bu, co=list(o_day)))
            continue
        m = re.match(r'^\[(.+?)\]?$', l)
        if m:
            q = re.match(r'^([^:]{1,30}):', m[1]); ai = la(q[1]) if q else next((k for x, k in ai_.items() if f'{bo(m[1])} '.startswith(x + ' ')), None); ai = ai if ai in HINH else None; ai_0 = ai or chinh(); dang = DA[ai_0]; t = bo(m[1]); ma, da = tim(t, MAT), tim(t, DANG); s_ = re.search(r'(\d+|một|hai|ba|bốn|năm) giây', t); gi = min(5., float(SO.get(s_[1]) or s_[1])) if s_ else None
            if co(t, CHUONG): N.append(dict(k='chuong', dai=1.75, dang='ngoi' if NG[ai_0] else 'dung', mat='ngo', ai=ai_0, ngoi=NG[ai_0])); DA[ai_0] = None
            elif co(t, LANG): N.append(dict(k='lang', dai=(gi or 2.2) + .6, mat=ma or 'do', dang=da or ('ngoi' if NG[ai_0] else 'dung'), ai=ai, ngoi=NG[ai_0], nhan=co_nhan(m[1]))); DA[ai_0] = None if dang == 'goi' else da or dang
            elif ma or da: ng = the(ai_0, t, da); dang = da or ('goi' if dang == 'goi' else 'ngoi' if ng else 'dung'); DA[ai_0] = dang; N.append(dict(k='lang', dai=gi or GIU.get(dang, 1.5), mat=ma or ('ngac' if da == 'nga' else 'vui' if da in ('nhay', 'mua') else 'gian' if da == 'giam' else 'thuong'), dang=dang or 'dung', nhe=1, ai=ai_0, ngoi=ng, nhan=co_nhan(m[1])))
            else: bao.append(f'Hành động "{m[1][:40]}" máy chưa diễn được, bỏ qua')
            continue
        m = re.match(r'^([^:()\[\]]{1,30}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$', l) if coten else None
        if m and bo(m[1]) in ('kể', 'người kể', 'lời kể'): them(m[3], None, m[1], 'ke')
        elif m and la(m[1]) in HINH: them(m[3], m[2], m[1], la(m[1]))
        elif m: them(m[3], None, m[1], 'khac'); bao.append(f'"{m[1]}" chưa có hình, chỉ nghe tiếng') if f'"{m[1]}" chưa có hình, chỉ nghe tiếng' not in bao else 0
        elif coten: bao.append(f'Dòng "{l[:40]}" không rõ ai nói, bỏ qua')
        else:
            for x in re.findall(r'[^.!?…]+[.!?…]*', l):
                if re.search(r'\w', x): them(x, None, None, 'ech')
    ten_ = {v: k.capitalize() for k, v in reversed(ai_.items())}; co_ = []; goi_ = None  # mỗi cảnh chỉ hiện hai con
    for n in N + [dict(k='canh', co=[])]:
        if n['k'] == 'canh':
            if len(co_) > 2: bao.append(f'Mỗi cảnh chỉ hiện hai nhân vật, nên {", ".join(ten_.get(x, x) for x in co_[2:])} ở cảnh có {ten_.get(co_[0], co_[0])} và {ten_.get(co_[1], co_[1])} chỉ nghe tiếng')
            co_ = list(n['co']); goi_ = None
        elif n.get('ai') in HINH:
            goi_ = n['ai'] if n['dang'] == 'goi' and goi_ in (None, n['ai']) else None if goi_ == n['ai'] else goi_
            if n['ai'] not in co_ and goi_ in (None, n['ai']): co_.append(n['ai'])
    return kb
