"""Ảnh nhân vật nền hồng cánh sen (#FF00FF, không miệng, mắt nhìn thẳng) -> hình cắt nền, bỏ tròng mắt để máy tự vẽ mắt, miệng.
python dat_nan/tach_nen.py thư_mục_ảnh dat_nan/nhan_vat/ech dung=dung.png vay=... goi=... om=... chi=... ngoi=...
Con khác Ếch: thêm mat=x1,y1,x2,y2 (tâm hai lòng trắng), r=bán kính lòng trắng, xoa=x0,y0,x1,y1 (vùng còn sót nét miệng, nếu có), khung=x0,y0,x1,y1 (vùng cắt, luôn rộng 1420 cao 1800); rồi thêm một mục vào NV ở nhan_vat.py.
Mọi dáng phải cùng cỡ, cùng vị trí. Chỉ chạy một lần khi có ảnh mới."""
import cv2, json, os, sys
import numpy as np
KHUNG = (60, 400, 1480, 2200); MAT = [(627, 582), (1097, 581)]; R = 95; XOA = None
def tach(p):
    X0, Y0, X1, Y1 = KHUNG; I = cv2.imdecode(np.fromfile(p, np.uint8), 1)[Y0:Y1, X0:X1].astype(np.float32); bg = np.median(I[:40, :40].reshape(-1, 3), 0); H, W = I.shape[:2]
    if min(bg[0], bg[2]) - bg[1] < 120: raise SystemExit(f'{p}: nền không phải màu hồng cánh sen')
    key = np.minimum(I[..., 0], I[..., 2]) - I[..., 1]; a = np.clip(1.06 - key / (min(bg[0], bg[2]) - bg[1]) * 1.2, 0, 1)
    _, l, st, _ = cv2.connectedComponentsWithStats((a > .3).astype(np.uint8)); a *= cv2.dilate((l == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((3, 3)))
    c = np.clip((I - (1 - a[..., None]) * bg) / np.maximum(a[..., None], .12), 0, 255); sp = np.maximum(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] * 1.02, 0)
    sp *= np.where(c[..., 0] > c[..., 2] * 1.25, .3, 1) * (1 - cv2.erode((a > .98).astype(np.float32), np.ones((9, 9)))); c[..., 0] -= sp; c[..., 2] -= sp; a = np.clip((cv2.GaussianBlur(a, (0, 0), 1.1) - .35) / .6, 0, 1)
    if XOA:  # nét miệng còn sót: chỗ tối dưới mũi
        x0, y0, x1, y1 = XOA; s = slice(y0 - Y0, y1 - Y0), slice(x0 - X0, x1 - X0); z = c[s].astype(np.uint8); g = z.max(2).astype(np.float32); m = ((g < 62) | (g < cv2.GaussianBlur(cv2.dilate(g, np.ones((25, 25))), (0, 0), 9) * .50)).astype(np.uint8); m = cv2.dilate(m, np.ones((9, 9))); c[s] = cv2.inpaint(z, m, 9, cv2.INPAINT_TELEA)
    da, tr = [], None; gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    for ex, ey in MAT:
        lon = R > 80; z = I[ey - 70 - Y0:ey + 70 - Y0, ex - 70 - X0:ex + 70 - X0].max(2); yy, xx = np.where((z < 90) & (np.hypot(*np.mgrid[-70:70, -70:70]) < (62 if lon else R * .72))); x, y = int(round(xx.mean())) + ex - 70 - X0, int(round(yy.mean())) + ey - 70 - Y0
        if tr is None: tr = c[y - 32:y + 32, x - 32:x + 32].copy()
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (x, y), 37 if lon else 33, 255, -1); s = slice(y - 60, y + 60), slice(x - 60, x + 60)
        v = cv2.inpaint(c[s].astype(np.uint8), m[s], 7, cv2.INPAINT_TELEA).astype(np.float32); e = cv2.GaussianBlur((m[s] > 0).astype(np.float32), (0, 0), 4 if lon else 2)[..., None]; c[s] = c[s] * (1 - e) + cv2.GaussianBlur(v, (0, 0), 5) * e if not lon else v * (1 - e) + cv2.GaussianBlur(v, (0, 0), 13) * e
        r = np.hypot(gx - ex, gy - ey); da.append([float(q) for q in np.median(c[(r > R + (0 if lon else 22)) & (r < R + (12 if lon else 40)) & (gy < ey - (45 if lon else 30)) & (a > .95)], 0)])
    return np.dstack([c, a * 255]).round().astype(np.uint8), da, tr.round().astype(np.uint8)
if __name__ == '__main__':
    vao, ra = sys.argv[1:3]; os.makedirs(ra, exist_ok=True); O_ = dict(x.split('=', 1) for x in sys.argv[3:]); so = lambda k: [int(v) for v in O_.pop(k).split(',')]
    if 'mat' in O_: a = so('mat'); MAT = [tuple(a[:2]), tuple(a[2:])]
    if 'khung' in O_: KHUNG = tuple(so('khung'))
    if 'r' in O_: R = so('r')[0]
    if 'xoa' in O_: XOA = so('xoa')
    tin = {'khung': KHUNG, 'mat': MAT, 'da': {}}
    for k, f in O_.items():
        im, tin['da'][k], tr = tach(os.path.join(vao, f)); cv2.imencode('.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 95])[1].tofile(f'{ra}/{k}.webp'); print(k, im.shape, os.path.getsize(f'{ra}/{k}.webp') // 1024, 'KB')
        if k == 'dung': cv2.imencode('.png', tr)[1].tofile(f'{ra}/trong.png')
    json.dump(tin, open(f'{ra}/tin.json', 'w'))
