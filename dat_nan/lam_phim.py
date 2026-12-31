"""Kịch bản chữ -> phim đất nặn kiểu điện ảnh.
python dat_nan/lam_phim.py job.json|kich_ban.txt out     làm trọn trên một máy
python dat_nan/lam_phim.py --giong job.json tam          đọc lời, xếp cảnh -> tam/du_lieu.json, tieng.m4a, viec.json
python dat_nan/lam_phim.py --phan tam k                  dựng khúc hình thứ k -> tam/hinh_kkk.mp4
python dat_nan/lam_phim.py --ghep tam out                ghép hình + tiếng -> out/<tên>.mp4, bia_doc.jpg, info.json
python dat_nan/lam_phim.py --thu kich_ban.txt anh.jpg    bảng hình mỗi cú máy một khung, không cần giọng
FAKE_TTS=1: thử nhanh không cần giọng."""
import cv2, glob, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading, time, traceback, unicodedata, urllib.parse
import numpy as np
from multiprocessing import Pool
O = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(O); sys.path[:0] = [O, os.path.join(GOC, 'ke_chuyen')]
import dao_dien as dd, kich_ban, nhan_vat, noi
from dao_dien import FPS, V3
from PIL import Image, ImageDraw, ImageFont
FF = os.environ.get('FFMPEG', 'ffmpeg'); PHONG = f'{GOC}/engine/assets/fonts/Montserrat.ttf'; KHUC = float(os.environ.get('GIAY_KHUC', '2')); W, H = 1080, 1920; log = lambda *a: print(*a, flush=True)
# ---------------- vẽ phòng (WebGL trong Chrome) ----------------
def tim_chrome():
    for c in [os.environ.get('CHROME'), shutil.which('google-chrome'), shutil.which('google-chrome-stable'), shutil.which('chromium'), 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']:
        if c and os.path.exists(c): return c
    raise RuntimeError('Máy dựng không có trình duyệt Chrome')
def bo_ve():
    mt = dict(os.environ); mesa = glob.glob('/usr/share/vulkan/icd.d/lvp_icd*.json'); v = os.environ.get('BO_VE')
    if v == 'egl': mt['LIBGL_ALWAYS_SOFTWARE'] = '1'; return ['--use-angle=gl-egl', '--disable-accelerated-2d-canvas'], mt
    if v == 'cpu': return ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'], mt
    if mesa: mt.update(VK_ICD_FILENAMES=mesa[0], VK_DRIVER_FILES=mesa[0]); return ['--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--disable-accelerated-2d-canvas'], mt
    return ['--use-angle=d3d11' if os.name == 'nt' else '--enable-unsafe-swiftshader'], mt
def ve_phong(P, ds, thu):
    """Vẽ nền cho các khung trong ds -> thu/iiiii.png (BGR + độ sâu). Đứt giữa chừng thì vẽ tiếp phần thiếu."""
    os.makedirs(thu, exist_ok=True); t0 = time.time()
    for lan in range(4):
        con = [i for i in ds if not os.path.exists(f'{thu}/{i:05d}.png')]
        if not con: break
        K = []
        for i in con: m = dd.may(P, i / FPS); s = dd.cu_luc(P, i / FPS); K.append(dict(i=i, canh=s['canh'], bien=s['bien'], mau=noi.mau(s['canh'], s['buoi'], P['tong']), C=m['C'].tolist(), M=[*m['r'], *m['u'], *(-m['f'])], tn=m['tn'], ph=m['ph'], sk=m['sk'], toi=m['toi'], sx=m['fx'], vx=[v for x in (list(s['vi']) + [None])[:2] for v in ((s['vi'][x][0], 1) if x else (0, 0))], ng=[int(dd.vai(s, x)['dang'] == 'ngoi') if x else 0 for x in (list(s['vi']) + [None])[:2]], w=1080 if m['sac'] else 720))
        xong = threading.Event(); nhip = [time.time() + 180]; loi = []
        class X(http.server.BaseHTTPRequestHandler):
            def log_message(s, *a): pass
            def gui(s, b, t='text/html; charset=utf-8'): s.send_response(200); s.send_header('Content-Type', t); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
            def do_GET(s):
                if s.path == '/': s.gui(open(f'{O}/phong.html', 'rb').read())
                elif s.path == '/khung': s.gui(json.dumps({'ds': K}).encode(), 'application/json')
                elif s.path == '/font': s.gui(open(PHONG, 'rb').read(), 'font/ttf')
                else:
                    if s.path.startswith('/loi'): loi.append(urllib.parse.unquote(s.path[5:])[:600])
                    s.gui(b'ok')
                    if s.path.startswith(('/xong', '/loi')): xong.set()
            def do_POST(s):
                q = urllib.parse.parse_qs(urllib.parse.urlparse(s.path).query); w, h, i = (int(q[k][0]) for k in ('w', 'h', 'i')); b = s.rfile.read(int(s.headers['Content-Length']))
                if len(b) == w * h * 4: a = np.frombuffer(b, np.uint8).reshape(h, w, 4)[::-1]; p = f'{thu}/{i:05d}'; cv2.imwrite(p + '.t.png', a[..., [2, 1, 0, 3]], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(p + '.t.png', p + '.png')
                nhip[0] = time.time(); s.gui(b'ok')
        sv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), X); threading.Thread(target=sv.serve_forever, daemon=True).start(); hs = tempfile.mkdtemp(prefix='datnan_'); co, mt = bo_ve()
        p = subprocess.Popen([tim_chrome(), '--headless=new', f'--user-data-dir={hs}', '--no-first-run', '--no-sandbox', '--ignore-gpu-blocklist', '--disable-extensions', '--window-size=400,400', *co, f'http://127.0.0.1:{sv.server_address[1]}/'], env=mt, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while not xong.wait(1):
            if time.time() - nhip[0] > 150 or p.poll() is not None: loi.append('trình duyệt đứng im hoặc tự tắt'); break
        p.terminate()
        try: p.wait(10)
        except Exception: p.kill()
        sv.shutdown(); sv.server_close(); shutil.rmtree(hs, ignore_errors=True)
        if loi: log('Vẽ phòng lần', lan + 1, ':', loi[0])
    con = [i for i in ds if not os.path.exists(f'{thu}/{i:05d}.png')]
    if con: raise RuntimeError(f'Không vẽ được {len(con)} khung nền')
    log(f'Vẽ phòng {len(ds)} khung: {time.time() - t0:.0f}s')
# ---------------- ghép khung ----------------
B = {}
def nhoe(F, s):
    if s < .4: return F
    if s < 2.5: return cv2.GaussianBlur(F, (0, 0), s)
    k = max(2, int(s / 1.6)); h, w = F.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(F, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA), (0, 0), s / k), (w, h), interpolation=cv2.INTER_LINEAR)
def chuan_bi(du_lieu, thu):
    cv2.setNumThreads(1); TIN = nhan_vat.nap(); X0, Y0, w, h = (TIN[k] for k in ('X0', 'Y0', 'W', 'H')); B.update(P=du_lieu['P'], mieng=du_lieu['mieng'], sub=du_lieu['sub'], thu=thu, w=w, h=h, kho={}, X0=(X0, 1725 - X0 - w))  # X0[1]: khi lật ngang
    x = np.arange(256) / 255; L = []
    for lo, hi in ((.030, -.045), (.008, 0), (-.016, .022)): v = np.clip(x + (1 - x) ** 2 * lo + x ** 2 * hi, 0, 1); L.append(v * .62 + v * v * (3 - 2 * v) * .38)
    B['lut'] = (np.dstack(L) * 255).round().astype(np.uint8); yy, xx = np.mgrid[-1:1:1920j, -1:1:1080j].astype(np.float32); B['vien'] = (1 - .34 * np.clip(xx * xx * .55 + yy * yy * .75 - .18, 0, 1))[..., None]
    rg = np.random.default_rng(7); B['hat'] = [cv2.resize(rg.normal(0, 3.0, (960, 540)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR).round().astype(np.int16)[..., None] for _ in range(6)]
    r = np.arange(h) + Y0; B['nang'] = [(np.interp(c, [380, 700, 1000, 1340], [1.10, 1.06, .90, .66])[None, :, None] * np.array([.93, .97, 1.03])).astype(np.float32) for c in (np.arange(w) + x for x in B['X0'])]
    B['den'] = [(np.interp(r, [460, 760, 1000, 1500, 2150], [1.02, .90, .70, .60, .50])[:, None, None] * np.interp(c, [360, 620, 862, 1100, 1360], [.62, .95, 1.05, .95, .62])[None, :, None] * np.array([.90, .98, 1.04])).astype(np.float32) for c in (np.arange(w) + x for x in B['X0'])]; B['doc'] = np.linspace(1, .8, H, dtype=np.float32)[:, None, None]
def chieu(m, p): d = np.asarray(p, float) - m['C']; z = d @ m['f']; return W / 2 + H / 2 * (d @ m['r']) / (z * m['tn']), H / 2 - H / 2 * (d @ m['u']) / (z * m['tn'])
def nguoi(j, toi, ai, lat, chinh):  # nhân vật đã phủ ánh sáng
    M = B['mieng'][ai]; ts, rung = dd.dien(B['P'], j, lambda t: M[min(len(M) - 1, int(t * 24))], ai); khoa = json.dumps(ts, sort_keys=True); buoi = dd.cu_luc(B['P'], j / FPS)['buoi']; khoa += f'{toi}{buoi}{lat}{chinh}'
    if B['kho'].get(ai, [0])[0] != khoa:
        r = nhan_vat.ve(**ts); r = r[:, ::-1].copy() if lat else r; r[..., :3] *= np.float32(nhan_vat.NV[ai]['mau']); a = r[..., 3]; w, h = B['w'], B['h']
        if toi and not chinh: r[..., :3] *= B['den'][lat] * .34  # đứng ngoài vùng đèn rọi
        elif toi: r[..., :3] *= B['den'][lat]; v = np.clip(a - cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, 15]]), (w, h)), 0, 1); r[..., :3] += (nhoe(v, 4) * a)[..., None] * np.float32([95, 120, 130])
        else: r[..., :3] *= B['nang'][lat] * np.float32(noi.ECH[buoi]); v = np.clip(a - cv2.warpAffine(a, np.float32([[1, 0, 13], [0, 1, 10]]), (w, h)), 0, 1); r[..., :3] += (nhoe(v, 5) * a)[..., None] * np.float32([48, 78, 98])
        B['kho'][ai] = khoa, r
    return B['kho'][ai][1], rung
def chu(F, cau, y, co=60, mau=(255, 255, 255), mo=1., day=5, net=700):
    while True:
        ft = ImageFont.truetype(PHONG, co); ft.set_variation_by_axes([net])
        if max(map(ft.getlength, cau.split('\n'))) < 940 or co < 24: break
        co -= 2
    n = cau.count('\n') + 1; t = max(0, int(y - co * n)); b = min(F.shape[0], int(y + co * n)); I = Image.fromarray(F[t:b, :, ::-1].copy()).convert('RGBA'); v = Image.new('RGBA', I.size, (0, 0, 0, 0))
    ImageDraw.Draw(v).text((W / 2, y - t), cau, font=ft, fill=(*mau, int(255 * mo)), stroke_width=day, stroke_fill=(12, 10, 16, int(255 * mo * .85)), anchor='mm', align='center', spacing=12); F[t:b] = np.asarray(Image.alpha_composite(I, v).convert('RGB'))[..., ::-1]
def dat_nguoi(Q, i, ai, s, m, z, nh):  # đặt một nhân vật vào khung hình, đúng phối cảnh và độ nét
    vx, lat = s['vi'][ai]; r, rung = nguoi(i, m['toi'], ai, lat, ai == s['chinh']); rx = np.cross((0, 1, 0), m['C'] - V3(vx, m['C'][1], 2.85)); rx /= np.linalg.norm(rx); mp = .001148 * nhan_vat.NV[ai]['cao']; w, h = B['w'], B['h']
    goc = [V3(vx + rung * .0014, 0, 2.85) + rx * (x + B['X0'][lat] - 862) * mp + V3(0, 1, 0) * (nhan_vat.NV[ai]['chan'] + 2 - y - nhan_vat.nap(ai)['Y0']) * mp for x, y in ((0, 0), (w, 0), (w, h), (0, h))]; ds = np.float32([chieu(m, p) for p in goc]); x0, y0 = np.floor(np.maximum(ds.min(0) - 30, 0)).astype(int); x1, y1 = np.ceil(np.minimum(ds.max(0) + 30, (W, H))).astype(int)
    if x1 > x0 + 2 and y1 > y0 + 2:
        si = float(np.linalg.norm(ds[1] - ds[0])) / w; R = cv2.GaussianBlur(r, (0, 0), .5 / si) if si < .7 else r; f = cv2.warpPerspective(R, cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), ds - np.float32([x0, y0])), (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR); f = nhoe(f, float(min(nh(np.float32(m['de'])), 12)))
        if m['ph']: f *= (1 - nhoe(cv2.resize((z < m['de'] - .6).astype(np.float32), (W, H)), max(.8, float(min(nh(np.float32(1.05)), 12)) * .8)))[y0:y1, x0:x1, None]
        v = Q[y0:y1, x0:x1]; v *= 1 - f[..., 3:]; v += f[..., :3]
    return Q
def khung(i):
    P = B['P']; t = i / FPS; m = dd.may(P, t); A = cv2.imread(f"{B['thu']}/{i:05d}.png", -1); q = A.shape[1] / W; z = A[..., 3].astype(np.float32) / 25.5; N = A[..., :3].astype(np.float32); nh = lambda z: np.abs(1 / np.maximum(z, .3) - 1 / m['fc']) * 22 * (.42 / m['tn'])
    c = np.minimum(nh(z), 16); c = nhoe(cv2.dilate(c, np.ones((5, 5))) if m['ph'] else c, 3 * q); L = (0, 2, 5, 10, 16); Q = N; lon = float(c.max()); truoc = N; nho = float(c.min())
    for k in range(4):  # xoá phông theo độ sâu
        if lon <= L[k]: break
        G = nhoe(N, L[k + 1] * q); w = np.clip((c - L[k]) / (L[k + 1] - L[k]), 0, 1)[..., None]; Q = Q * (1 - w) + G * w
    if q != 1: Q = cv2.resize(Q, (W, H), interpolation=cv2.INTER_LINEAR)
    else: Q = Q.copy()
    s = dd.cu_luc(P, t)
    for ai in sorted(s['vi'], key=lambda x: x == s['chinh']): Q = dat_nguoi(Q, i, ai, s, m, z, nh)
    if m['toi']:
        T4 = [chieu(m, V3(m['fx'], 3.6, 2.85) + m['r'] * x) for x in (-.13, .13)] + [chieu(m, V3(m['fx'], 0, 2.85) + m['r'] * x) for x in (.95, -.95)]; v = np.zeros((480, 270), np.float32); cv2.fillPoly(v, [np.int32(np.array(T4) / 4)], 1.); Q += cv2.resize(cv2.GaussianBlur(v, (0, 0), 7), (W, H))[..., None] * B['doc'] * np.float32([20, 27, 31])
    if m['mb'] > .03: Q = cv2.blur(Q, (int(4 + 230 * min(1, m['mb'] * 1.5 * (1 - m['mb'] * .3))) | 1, 1))
    sg = cv2.GaussianBlur(np.clip(cv2.resize(Q, (270, 480), interpolation=cv2.INTER_AREA) - 168, 0, 99), (0, 0), 4); Q += cv2.resize(sg, (W, H)) * .55; Q *= B['vien']; F = cv2.LUT(np.clip(Q, 0, 255).astype(np.uint8), B['lut']); F = np.clip(F.astype(np.int16) + B['hat'][i % 6], 0, 255).astype(np.uint8); T = P['T']; mo = min(1, t / .35, max(0, (T - t) / .5))
    if mo < 1: F = (F * mo).astype(np.uint8)
    F[:96] = 0; F[-96:] = 0
    for a, b, cau, ai in B['sub']:
        if a <= t < b: chu(F, cau, 1700, mau=(255, 214, 102) if ai == 'ket' else (255, 255, 255) if ai == 'ech' else (255, 222, 184) if ai in nhan_vat.NV else (190, 226, 255), mo=min(1, (t - a) / .12 + .15) * mo); break
    return F
# ---------------- tiếng ----------------
def cao_giong(x, sr, k=1.2): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', f'asetrate={int(sr * k)},aresample={sr},atempo={1 / k:.4f}', '-f', 'f32le', '-ac', '1', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
def got(x, sr):  # bỏ lặng đầu cuối, cân độ to
    h = sr // 100; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); q = np.nonzero(e > .012)[0]
    if len(q): x = x[max(0, q[0] * h - sr // 25):min(len(x), (q[-1] + 1) * h + sr // 12)]
    return x * (.62 / max(.05, np.abs(x).max()))
def mieng(P, V, sr):  # độ mở và bề rộng miệng cho từng khung 1/24 giây, riêng từng nhân vật
    n = int(P['T'] * 24) + 2; MM = {x: [[0., .5] for _ in range(n)] for x in nhan_vat.NV}; fr = np.fft.rfftfreq(4096, 1 / sr); t0, t1 = (fr >= 250) & (fr < 1000), (fr >= 1500) & (fr < 3200)
    for a, j, ai, dt in P['noi']:
        if ai not in MM or dt: continue
        M = MM[ai]
        for k in range(int(a * 24), min(n, int((a + len(V[j]) / sr) * 24) + 1)):
            p = int((k / 24 - a) * sr)
            if not 0 <= p < len(V[j]): continue
            z = V[j][max(0, p - 700):p + 900]; f = np.abs(np.fft.rfft(z * np.hanning(len(z)), 4096)); u, v = f[t0].sum() + 1e-6, f[t1].sum() + 1e-6; M[k] = [round(float(min(1, np.sqrt((z * z).mean()) / .15) ** .8), 3), round(float(min(1, v / (u + v) * 1.7)), 2)]
    return MM
def tieng(P, V, sr, ra):
    n = int(P['T'] * sr); A = np.zeros(n, np.float32); rg = np.random.default_rng(3); tt = lambda d: np.arange(int(d * sr)) / sr
    def dat(x, t0, g=1.):
        k = max(0, int(t0 * sr)); x = np.asarray(x, np.float32)[:max(0, n - k)]; A[k:k + len(x)] += x * g
    for a, j, ai, dt in P['noi']:
        x = V[j]
        if dt: f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); x = np.fft.irfft(f * ((fr > 420) & (fr < 3100)), len(x)); x = np.tanh(x / max(1e-3, np.abs(x).max()) * 2.2) * .42
        dat(x, a)
    k = int(.35 * sr); ir = rg.normal(0, 1, k) * np.exp(-np.arange(k) / sr * 13); ir /= np.sqrt((ir ** 2).sum()); L = 1 << int(np.ceil(np.log2(n + k))); A += (np.fft.irfft(np.fft.rfft(A, L) * np.fft.rfft(ir, L), L)[:n] * .10).astype(np.float32)
    def gio(d, f0, f1): t = tt(d); x = rg.normal(0, 1, len(t)); fr = np.fft.rfftfreq(len(x), 1 / sr); x = np.fft.irfft(np.fft.rfft(x) * np.exp(-((fr - f0) / f1) ** 2), len(x)); return x / np.abs(x).max() * np.exp(-((t - d / 2) / (d * .17)) ** 2)
    def dan(f, d=2.8): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.5 + k * .9)) / k ** 1.6 for k in (1, 2, 3, 4)) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .1)
    for k, a, *o in P['am']:
        if k == 'chuong': t = tt(.36); x = (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1108 * t)) * (np.sin(2 * np.pi * 22 * t) > 0) * np.minimum(1, (.36 - t) / .03); [dat(x, a + q, .08) for q in (0, .5, 1.)]
        elif k == 'gio': dat(gio(.6, 900, 700), a, .20)
        elif k == 'rung': t = tt(o[0]); dat(np.sin(2 * np.pi * np.cumsum(55 + 30 * (t / t[-1]) ** 2) / sr) * np.sin(np.pi * t / t[-1]) ** .7, a, .13)
        elif k == 'dap': t = tt(.35); dat(np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14), a, .40)
        elif k == 'tat': t = tt(.10); dat(rg.normal(0, 1, len(t)) * np.exp(-t * 90) + np.sin(2 * np.pi * 140 * t) * np.exp(-t * 35), a, .30)
        elif k == 'de': t = tt(.32); dat(np.sin(2 * np.pi * 4300 * t) * np.clip(np.sin(2 * np.pi * 28 * t), 0, 1) * np.sin(np.pi * t / .32), a, .06)
        elif k == 'dan_mo': dat(gio(1.9, 260, 220), a + .3, .07); [dat(dan(f), a + q, .055) for q, f in ((0, 261.6), (0, 392), (.6, 329.6))]
        elif k == 'dan_ket': [dat(dan(f), a + q, .07) for q, f in (((0, 220), (0, 329.6), (.55, 261.6), (1.1, 220)) if P['kieu_ket'] in ('votri', 'buon', 'canloi', 'do') else ((0, 261.6), (.3, 329.6), (.6, 392), (.9, 523.3)))]
    x = np.tanh(A * 1.05); f = subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', ra], input=x.astype(np.float32).tobytes()); assert f.returncode == 0
# ---------------- các bước ----------------
def giong(job, tam, mot=False):
    import dung_phim as D
    t0 = time.time(); os.makedirs(tam, exist_ok=True); kb = kich_ban.doc(job['script'], job.get('giong_ke') or ''); N = [n for n in kb['nhip'] if n['k'] == 'noi']; log('Phim:', kb['ten'], len(N), 'câu. Lưu ý:', kb['bao'])
    if not N: raise RuntimeError('Kịch bản chưa có câu nào để đọc. Hãy xem kịch bản mẫu.')
    cao = [bool(re.search(r'\bcao\b', n['giong'], re.I)) for n in N]; G, kt = D.doc_giong([{'loi': n['loi'], 'giong': re.sub(r'\bcao\b', '', n['giong'], flags=re.I).strip()} for n in N], tam); V = [got(cao_giong(x, D.SR) if c else np.asarray(x, np.float32), D.SR) for x, c in zip(G, cao)]
    P = dd.xep(kb, [len(x) / D.SR for x in V]); sub = dd.phu_de(P, V, D.SR); tieng(P, V, D.SR, f'{tam}/tieng.m4a'); so = int(round(P['T'] * FPS)); n = 1 if mot else max(1, min(20, -(-so // int(KHUC * FPS))))
    json.dump({'job': job, 'P': P, 'sub': sub, 'mieng': mieng(P, V, D.SR), 'moc': [so * i // n for i in range(n + 1)], 'T': P['T'], 'kb': {k: kb[k] for k in ('ten', 'bao', 'bai')}, 't0': t0, 'doc_chua_ro': [k['cau'] for k in kt if k['diem'] < .8][:20], 'cau_mat_tieng': [k['cau'] for k in kt if k.get('mat_tieng')][:20], 'chua_kiem_giong': any(k.get('chua_kiem') for k in kt)}, open(f'{tam}/du_lieu.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(list(range(n)), open(f'{tam}/viec.json', 'w')); log(f"Tiếng xong sau {time.time() - t0:.0f}s, phim {P['T']:.1f}s, chia {n} khúc"); return n
def phan(tam, k):
    d = json.load(open(f'{tam}/du_lieu.json', encoding='utf-8')); a, b = d['moc'][k], d['moc'][k + 1]; ra = f'{tam}/hinh_{k:03d}.mp4'; thu = f'{tam}/nen_{k:03d}'; ve_phong(d['P'], list(range(a, b)), thu); t0 = time.time()
    f = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '21', '-maxrate', '10M', '-bufsize', '20M', '-preset', 'veryfast', ra + '.t.mp4'], stdin=subprocess.PIPE)
    with Pool(max(1, min(int(os.environ.get('SO_LUONG', '0')) or (os.cpu_count() or 2) - 1, b - a)), chuan_bi, (d, thu)) as p:
        for i, F in enumerate(p.imap(khung, range(a, b), chunksize=4)):
            f.stdin.write(F.tobytes())
            if i % 72 == 0: log(f'khúc {k}: {i}/{b - a} ({time.time() - t0:.0f}s)')
    f.stdin.close(); assert f.wait() == 0; os.replace(ra + '.t.mp4', ra); shutil.rmtree(thu, ignore_errors=True); log(f'Ghép khúc {k}: {time.time() - t0:.0f}s')
def ghep(tam, out):
    d = json.load(open(f'{tam}/du_lieu.json', encoding='utf-8')); os.makedirs(out, exist_ok=True); n = len(d['moc']) - 1; thieu = [k for k in range(n) if not os.path.exists(f'{tam}/hinh_{k:03d}.mp4')]
    if thieu: raise RuntimeError(f'Thiếu {len(thieu)} khúc hình, hãy bấm dựng lại.')
    ten = re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFD', d['kb']['ten'].lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('_')[:50] or 'phim'; open(f'{tam}/ds.txt', 'w').write(''.join(f"file 'hinh_{k:03d}.mp4'\n" for k in range(n))); vd = f'{out}/{ten}.mp4'
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tam}/ds.txt', '-i', f'{tam}/tieng.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-shortest', '-movflags', '+faststart', vd], check=True)
    def trong_(s):  # giây đẹp nhất của cú máy: không dính phụ đề, không lúc màn hình đang sáng dần hay tối dần
        lo, hi = max(s['t0'] + .3, 2.2), min(s['t1'] - .06, d['T'] - .7); g = s['t0'] + (s['t1'] - s['t0']) * .72; L = [x for x in np.arange(lo, hi, .04) if not any(a - .04 <= x < b + .04 for a, b, *_ in d['sub'])]; return min(L, key=lambda x: abs(x - g)) if L else None
    S = d['P']['cu']; uu = ['votri', 'ngac', 'gian', 'buon', 'tutin', 'canloi', 'nghi', 'vui']; C = sorted([s for s in S if s['c'] != 'dt' and s['t1'] - s['t0'] > .7] or S, key=lambda s: (uu.index(s['mat']) if s['mat'] in uu else 9, s['toi'] > 0)); s = next((s for s in C if trong_(s) is not None), None); dinh = s is None; s = s or C[0]; t = min(s['t0'] + (s['t1'] - s['t0']) * .72, d['T'] - .8) if dinh else trong_(s)
    b = subprocess.run([FF, '-v', 'error', '-ss', f'{t:.2f}', '-i', vd, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout; F = cv2.imdecode(np.frombuffer(b, np.uint8), 1); w = d['kb']['ten'].split(); k = -(-len(w) // 2) if len(d['kb']['ten']) > 14 else len(w)
    if dinh: F[1640:1760] = cv2.GaussianBlur(F[1500:1824], (0, 0), 45)[140:260]  # xoá phụ đề dưới tên phim
    F[1540:1824] = (F[1540:1824] * np.linspace(1, .35, 284)[:, None, None]).astype(np.uint8); chu(F, (' '.join(w[:k]) + ('\n' + ' '.join(w[k:]) if w[k:] else '')).upper(), 1600, 118, (255, 226, 92), 1, 11, 900); cv2.imencode('.jpg', F, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(f'{out}/bia_doc.jpg')
    return {'ok': True, 'loai': 'anime', 'che': 'datnan', 'kieu': 'datnan', 'title': d['kb']['ten'], 'seconds': round(d['T'], 1), 'file': ten + '.mp4', 'co_doc': True, 'canh_bao': d['kb']['bao'][:30], 'bai': d['kb']['bai'][:3000], 'doc_chua_ro': d['doc_chua_ro'], 'cau_mat_tieng': d['cau_mat_tieng'], 'chua_kiem_giong': d['chua_kiem_giong'], 'phut_dung': round((time.time() - d['t0']) / 60, 1), 'script': d['job']['script']}
def thu(s, ra):
    kb = kich_ban.doc(s); N = [n for n in kb['nhip'] if n['k'] == 'noi']; sr = 8000; V = [np.sin(np.arange(int(sr * max(.8, len(n['loi'].split()) / 4.4))) * .13).astype(np.float32) * .3 for n in N]; P = dd.xep(kb, [len(x) / sr for x in V]); ds = sorted({int((c['t0'] + (c['t1'] - c['t0']) * .62) * FPS) for c in P['cu']})[:24]; print('Lưu ý:', kb['bao'])
    with tempfile.TemporaryDirectory() as tam:
        ve_phong(P, ds, tam); chuan_bi({'P': P, 'mieng': mieng(P, V, sr), 'sub': dd.phu_de(P, V, sr)}, tam); t0 = time.time(); K = [cv2.resize(khung(i), (324, 576), interpolation=cv2.INTER_AREA) for i in ds]; log(f'{(time.time() - t0) / len(ds):.2f}s mỗi khung ghép')
    K += [np.zeros_like(K[0])] * (-len(K) % 6); cv2.imencode('.jpg', np.vstack([np.hstack(K[i:i + 6]) for i in range(0, len(K), 6)]))[1].tofile(ra)
def ghi(out, info): os.makedirs(out, exist_ok=True); json.dump(info, open(f'{out}/info.json', 'w', encoding='utf-8'), ensure_ascii=False)
def loi_(e): traceback.print_exc(); return {'ok': False, 'loai': 'anime', 'che': 'datnan', 'error': ('' if isinstance(e, RuntimeError) else 'Máy dựng gặp lỗi, hãy gửi dòng này cho Claude: ') + str(e)[:400]}
if __name__ == '__main__':
    try: sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
    except Exception: pass
    A = sys.argv[1:]
    if A[0] == '--thu': thu(open(A[1], encoding='utf-8').read(), A[2]); sys.exit()
    if A[0] == '--phan': phan(A[1], int(A[2])); sys.exit()
    try:
        if A[0] == '--giong': giong(json.load(open(A[1], encoding='utf-8')), A[2]); sys.exit()
        if A[0] == '--ghep': ghi(A[2], ghep(A[1], A[2])); sys.exit()
        job = json.load(open(A[0], encoding='utf-8')) if A[0].endswith('.json') else {'script': open(A[0], encoding='utf-8').read()}; out = A[1]; tam = f'{out}/_tam'
        for k in range(giong(job, tam, True)): phan(tam, k)
        ghi(out, ghep(tam, out))
    except Exception as e: ghi(A[2] if A[0].startswith('--') else A[1], loi_(e)); sys.exit(1)
