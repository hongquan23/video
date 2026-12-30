"""Kịch bản chữ -> danh sách nhịp phim (câu nói, chuông, im lặng, hành động) + lời cảnh báo cho người viết."""
import re, unicodedata
bo = lambda s: ' '.join(re.sub(r'[^\w\s]', ' ', unicodedata.normalize('NFC', s).lower()).split())
co = lambda t, L: any(f' {x} ' in f' {t} ' for x in L)
MAT = [('votri', ['vô tri', 'ngố', 'ngáo', 'lú', 'mắt lệch', 'lệch', 'ngây ngô']), ('canloi', ['cạn lời', 'chán', 'chịu thua', 'ngán', 'liếc']), ('do', ['đơ', 'đứng hình', 'ngẩn', 'não trống', 'tỉnh bơ', 'lạnh', 'vô cảm']),
       ('tutin', ['tự tin', 'vênh', 'đắc ý', 'tự hào', 'kiêu', 'đắc thắng', 'nham hiểm']), ('ngac', ['ngạc nhiên', 'sốc', 'hoảng', 'hốt hoảng', 'sợ', 'há hốc', 'giật mình', 'bất ngờ', 'chợt hiểu']), ('nghi', ['suy nghĩ', 'nghĩ', 'ngẫm', 'đắn đo', 'tính toán']),
       ('gian', ['giận', 'tức', 'cáu', 'quát', 'bực', 'gắt']), ('buon', ['buồn', 'khóc', 'lo', 'lo lắng', 'thất vọng', 'tủi', 'mếu', 'xin lỗi', 'mệt']), ('nghiem', ['nghiêm túc', 'nghiêm', 'quyết tâm', 'trịnh trọng']),
       ('ngo', ['ngơ', 'ngơ ngác', 'tò mò', 'thắc mắc', 'khó hiểu', 'bối rối', 'nghi ngờ', 'hỏi']), ('vui', ['vui', 'cười', 'hớn hở', 'mừng', 'phấn khởi', 'hào hứng', 'tươi', 'hạnh phúc', 'hiền']), ('thuong', ['bình thường', 'thường', 'tự nhiên'])]
DANG = [('goi', ['gọi điện', 'nghe điện thoại', 'nghe máy', 'nhấc máy', 'cầm điện thoại', 'gọi']), ('vay', ['vẫy tay', 'vẫy', 'chào', 'giơ tay']), ('om', ['ôm đầu', 'ôm mặt', 'vò đầu']), ('chi', ['chỉ tay', 'chỉ', 'trỏ']), ('ngoi', ['ngồi', 'ngồi xuống']), ('dung', ['đứng', 'đứng dậy', 'cúp máy', 'buông tay', 'tắt máy'])]
ECH = ['ếch', 'cóc', 'nhái']; CHUONG = ['chuông', 'reo', 'điện thoại rung', 'đổ chuông']; LANG = ['im lặng', 'lặng', 'nín thở', 'dừng lại', 'khựng']
SO = {'một': 1, 'hai': 2, 'ba': 3, 'bốn': 4, 'năm': 5}
GHEP = set('hôm nay|hôm qua|hôm kia|ngày mai|bây giờ|công ty|khách hàng|nhân viên|giám đốc|điện thoại|báo cáo|văn phòng|tại sao|vì sao|làm sao|thế nào|như thế|bao giờ|bao nhiêu|không phải|có thể|tăng lương|nghỉ việc|đi làm|đi ngủ|đầu tiên|cuối cùng|luôn luôn|bắt đầu|cảm ơn|xin lỗi|đồng nghiệp|cà phê|máy tính|cuộc họp|hạn cuối'.split('|'))
def tim(t, B): return next((k for k, L in B if co(t, L)), None)
def doc_ngoac(chu, bao, noi):
    t = bo(chu); m, d = tim(t, MAT), tim(t, DANG)
    for x in re.split(r'[,;]', chu):
        if x.strip() and not tim(bo(x), MAT) and not tim(bo(x), DANG): bao.append(f'"{x.strip()}" ở câu "{noi[:30]}": máy chưa diễn được, bỏ qua')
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
        elif G and len(G[-1].split()) <= 2 and G[-1][-1] in ',;:' and len((G[-1] + ' ' + x).split()) <= n + 1: G[-1] += ' ' + x  # "À," không đứng một mình
        else: G.append(x)
    return G or [chu]
def doc(s, chon=''):  # chon: giọng của Ếch chọn trên web, thắng giọng ghi trong kịch bản
    kb = {'ten': 'Phim đất nặn', 'nhip': [], 'ket': '', 'bao': [], 'bien': 'CÔNG TY VÔ TRI', 'bai': ''}; N, bao = kb['nhip'], kb['bao']; ech = set(); giong = {}; dang = None; tiep = 0
    D = [x.strip() for x in unicodedata.normalize('NFC', s).replace('\r', '').split('\n')]; coten = any(re.match(r'^[^:\[\]]{1,30}(\([^)]*\))?\s*:\s*\S', x) and not re.match(r'^(TÊN|VAI|CẢNH|KẾT|BIỂN|NHẠC|BÀI ĐĂNG)\b', x, re.I) for x in D)
    def la_ech(t): return bo(t) in ech or co(bo(t), ECH)
    def them(chu, ngoac, ten, nguoi):
        nonlocal dang
        chu = chu.strip().strip('"“”'); m, d = doc_ngoac(ngoac or '', bao, chu) if nguoi == 'ech' else (None, None); t = bo(chu)
        if not re.search(r'\w', chu): N.append(dict(k='lang', dai=1.8, mat=m or 'do', dang=d or dang or 'dung')); return
        if nguoi == 'ech':
            dang = d or (dang if dang in ('goi', 'ngoi') else 'goi' if re.search(r'xin nghe|^a ?lô|^alo', t) else 'vay' if re.match(r'(xin )?chào', t) else 'dung')
            m = m or ('ngo' if chu.rstrip().endswith('?') else 'thuong')
        N.append(dict(k='noi', loi=chu, ai=nguoi, ten=ten, giong=nguoi == 'ech' and chon or giong.get(bo(ten or ''), 'Quốc Tuấn' if nguoi == 'ech' else 'Trúc Ly' if nguoi == 'khac' else 'Thanh Bình'), mat=m, dang=dang or 'dung'))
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
                    if co(bo(a + ' ' + b), ECH): ech.add(bo(a))
                    if g: giong[bo(a)] = g[1].strip()
            elif k == 'CẢNH':
                noi, _, ng = v.partition('|'); dang = None
                if not co(bo(noi), ['văn phòng', 'công ty', 'cơ quan']): bao.append(f'Chưa có cảnh "{noi.strip()}", tạm dùng văn phòng')
                for x in ng.split(','):
                    if x.strip() and not la_ech(x): bao.append(f'Chưa có hình nhân vật "{x.strip()}", chỉ nghe tiếng')
                if N: N.append(dict(k='canh'))
            continue
        m = re.match(r'^\[(.+?)\]?$', l)
        if m:
            t = bo(m[1]); ma, da = tim(t, MAT), tim(t, DANG); s_ = re.search(r'(\d+|một|hai|ba|bốn|năm) giây', t); gi = min(5., float(SO.get(s_[1]) or s_[1])) if s_ else None
            if co(t, CHUONG): N.append(dict(k='chuong', dai=1.75, dang='dung', mat='ngo')); dang = None
            elif co(t, LANG): N.append(dict(k='lang', dai=(gi or 2.2) + .6, mat=ma or 'do', dang=da or ('ngoi' if dang == 'ngoi' else 'dung'))); dang = None if dang == 'goi' else dang
            elif ma or da: dang = da or dang; N.append(dict(k='lang', dai=gi or 1.5, mat=ma or 'thuong', dang=dang or 'dung', nhe=1))
            else: bao.append(f'Hành động "{m[1][:40]}" máy chưa diễn được, bỏ qua')
            continue
        m = re.match(r'^([^:()\[\]]{1,30}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$', l) if coten else None
        if m and bo(m[1]) in ('kể', 'người kể', 'lời kể'): them(m[3], None, m[1], 'ke')
        elif m and (la_ech(m[1])): them(m[3], m[2], m[1], 'ech')
        elif m: them(m[3], None, m[1], 'khac'); bao.append(f'"{m[1]}" chưa có hình, chỉ nghe tiếng') if f'"{m[1]}" chưa có hình, chỉ nghe tiếng' not in bao else 0
        elif coten: bao.append(f'Dòng "{l[:40]}" không rõ ai nói, bỏ qua')
        else:
            for x in re.findall(r'[^.!?…]+[.!?…]*', l):
                if re.search(r'\w', x): them(x, None, None, 'ech')
    while N and N[0]['k'] == 'canh': N.pop(0)
    return kb
