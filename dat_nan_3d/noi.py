"""Các nơi và buổi trong phim: tên gọi trong kịch bản, chữ biển mặc định, màu tường sàn, ánh sáng. Hình khối từng nơi nằm ở web/phong.js (NOI, cùng thứ tự).
Đổi TEN hay GAN thì sửa cả danh sách DN.noi ở web/src/anime.html cho khớp."""
import hashlib
TEN = ['văn phòng', 'phòng sếp', 'quán cà phê', 'phòng trọ', 'lớp học']; BIEN = ['CÔNG TY VÔ TRI', 'PHÒNG GIÁM ĐỐC', 'CÀ PHÊ VÔ TRI', 'PHÒNG TRỌ', 'LỚP HỌC VÔ TRI']
# từ khoá -> nơi. DUNG: đúng nơi đó; GAN: chưa có, dùng tạm nơi gần giống (có báo). Xét theo thứ tự.
DUNG = [(1, ['phòng sếp', 'phòng giám đốc', 'văn phòng giám đốc', 'văn phòng sếp', 'phòng tổng giám đốc']), (2, ['cà phê', 'cafe', 'coffee', 'quán nước']), (3, ['phòng trọ', 'nhà trọ', 'phòng ngủ', 'khu trọ']), (4, ['lớp học', 'lớp', 'phòng học', 'giảng đường']), (0, ['văn phòng', 'công ty', 'cơ quan', 'chỗ làm'])]
GAN = [(1, ['phòng họp', 'phòng khách', 'ngân hàng', 'toà án', 'tòa án']), (2, ['quán', 'nhà hàng', 'tiệm', 'trà sữa', 'căng tin', 'cửa hàng', 'siêu thị', 'bếp']), (3, ['nhà', 'ký túc xá', 'giường', 'phòng tắm', 'bệnh viện']), (4, ['trường', 'thư viện'])]
BUOI = [('dem', ['đêm', 'tối', 'khuya', 'nửa đêm']), ('chieu', ['chiều', 'hoàng hôn', 'xế chiều', 'tan làm']), ('sang', ['sáng', 'trưa', 'ban ngày', 'ngày'])]
def tim(t, co):
    """t: chữ thường không dấu câu. Trả (nơi, buổi, 0 đúng | 1 gần giống | 2 không có)."""
    b = next((k for k, L in BUOI if co(t, L)), 'sang')
    for muc, B in enumerate((DUNG, GAN)):
        for k, L in B:
            if co(t, L): return k, b, muc
    return 0, b, 2
# mỗi nơi 4 tông: tường, sàn 1, sàn 2, ốp gỗ hay quầy
TONG = [[((.93, .74, .55), (.80, .52, .36), (.90, .72, .53), (.5, .3, .2)), ((.95, .82, .52), (.62, .50, .42), (.88, .79, .66), (.5, .3, .2)), ((.62, .76, .88), (.50, .58, .68), (.87, .87, .84), (.5, .3, .2)), ((.95, .70, .66), (.72, .46, .46), (.93, .80, .74), (.5, .3, .2))],
        [((.70, .38, .35), (.50, .32, .22), (.58, .38, .26), (.50, .30, .20)), ((.40, .50, .68), (.50, .32, .22), (.58, .38, .26), (.52, .32, .21)), ((.84, .69, .52), (.46, .30, .21), (.54, .36, .25), (.46, .27, .18)), ((.60, .46, .64), (.50, .33, .24), (.58, .39, .28), (.48, .29, .20))],
        [((.90, .66, .46), (.60, .40, .27), (.70, .48, .33), (.32, .52, .52)), ((.58, .74, .78), (.60, .40, .27), (.70, .48, .33), (.93, .84, .70)), ((.93, .82, .66), (.56, .37, .25), (.66, .45, .31), (.74, .36, .28)), ((.86, .54, .46), (.62, .43, .30), (.72, .51, .36), (.94, .86, .72))],
        [((.74, .85, .90), (.80, .74, .66), (.91, .87, .79), (.5, .3, .2)), ((.96, .85, .62), (.74, .60, .50), (.88, .78, .66), (.5, .3, .2)), ((.90, .75, .82), (.76, .70, .70), (.91, .86, .84), (.5, .3, .2)), ((.93, .78, .64), (.66, .70, .70), (.86, .87, .83), (.5, .3, .2))],
        [((.97, .87, .60), (.72, .60, .50), (.86, .77, .66), (.5, .3, .2)), ((.70, .84, .92), (.72, .62, .52), (.86, .78, .68), (.5, .3, .2)), ((.95, .78, .66), (.66, .58, .52), (.84, .77, .69), (.5, .3, .2)), ((.88, .84, .92), (.70, .62, .56), (.86, .80, .74), (.5, .3, .2))]]
# nắng: màu và hướng; nền: ánh sáng toả; đèn: độ sáng đèn vàng trong phòng; ech: nhân màu nhân vật (xanh dương, xanh lá, đỏ)
SANG = dict(sang=dict(TROI=(.42, .69, .86), NG=(2.05, 1.93, 1.76), NT=(.50, .55, .64), HG=(-.55, .95, .95), DEN=0.), chieu=dict(TROI=(.98, .62, .36), NG=(2.35, 1.45, .80), NT=(.46, .42, .52), HG=(-.85, .62, .90), DEN=0.), dem=dict(TROI=(.12, .17, .36), NG=(.24, .32, .62), NT=(.13, .17, .33), HG=(-.55, .95, .95), DEN=1.))
ECH = dict(sang=(1, 1, 1), chieu=(.74, .88, 1.05), dem=(.62, .64, .76))
def tong(ten): return hashlib.md5(ten.encode()).digest()[0] % 4  # cùng tên phim thì cùng tông
def mau(canh, buoi, tong): w, a, b, o = TONG[canh][tong]; return dict(TUONG=w, S1=a, S2=b, OP=o, **SANG[buoi])
