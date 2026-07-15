import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import openpyxl

# Based on analysis:
# BGG = Bac Giang, BNH = Bac Ninh, CBG = Cao Bang, DBN = Dien Bien,
# HBH = Hoa Binh, HDG = Hai Duong, HNM = Ha Nam, HPG = Hai Phong,
# HT1/HT2/HT3/HT4 = Ha Noi (Trung tam), HTH = Ha Nam Tinh (?)
# HYN = Hung Yen, LCI = Lao Cai, LSN = Lang Son, NBH = Ninh Binh,
# NDH = Nam Dinh, PTO = Phu Tho, QNH = Quang Ninh, SLA = Son La,
# TBH = Thai Binh, THA = Thanh Hoa, TNN = Thai Nguyen, TQG = Tuyen Quang,
# VPC = Vinh Phuc, YBI = Yen Bai

# Let's cross-check from dia_chi text
wb = openpyxl.load_workbook(
    r'c:\Users\ABC\Desktop\Bao cao tieu thu dien\BaoCao_TongHop_20260713_191433.xlsx',
    read_only=True, data_only=True
)
ws = wb['Tổng hợp']

# Collect all dia chi per khu vuc
kv_diachi = {}
for row in ws.iter_rows(min_row=2, values_only=True):
    if row[8] != 'Tổng cộng':
        continue
    kv = str(row[2]) if row[2] else 'NONE'
    dc = str(row[7]) if row[7] else ''
    if kv not in kv_diachi:
        kv_diachi[kv] = []
    if dc:
        kv_diachi[kv].append(dc)

# Show all dia chi for each khu vuc to help decode province
print('=== KHU VUC -> ALL DIA CHI (to map province) ===')
for kv in sorted(kv_diachi.keys()):
    addrs = kv_diachi[kv]
    # try to find province keywords
    tinh_words = set()
    for a in addrs:
        a_lower = a.lower()
        keywords = ['hà nội', 'hải phòng', 'bắc giang', 'bắc ninh', 'cao bằng',
                    'điện biên', 'hòa bình', 'hải dương', 'hà nam', 'hưng yên',
                    'lào cai', 'lạng sơn', 'ninh bình', 'nam định', 'phú thọ',
                    'quảng ninh', 'sơn la', 'thái bình', 'thanh hóa', 'thái nguyên',
                    'tuyên quang', 'vĩnh phúc', 'yên bái']
        for kw in keywords:
            if kw in a_lower:
                tinh_words.add(kw)
    print(f'  {kv!r}: {sorted(tinh_words)} ({len(addrs)} meters)')

# Count total unique Tong cong rows = stations
print('\n=== SUMMARY ===')
wb2 = openpyxl.load_workbook(
    r'c:\Users\ABC\Desktop\Bao cao tieu thu dien\BaoCao_TongHop_20260713_191433.xlsx',
    read_only=True, data_only=True
)
ws2 = wb2['Tổng hợp']
tong_cong = 0
unique_ten_pop = set()
unique_ma_diem_do = set()
has_no_data = 0
for row in ws2.iter_rows(min_row=2, values_only=True):
    if row[8] != 'Tổng cộng':
        continue
    tong_cong += 1
    if row[1]: unique_ten_pop.add(str(row[1]))
    if row[6]: unique_ma_diem_do.add(str(row[6]))
    # check if all months are 'Không có dữ liệu'
    month_vals = row[9:67:3]  # every 3rd col starting from col 9 = kwh columns
    if all(v == 'Không có dữ liệu' or v is None for v in month_vals):
        has_no_data += 1

print(f'Total Tong cong rows (meter readings): {tong_cong}')
print(f'Unique Ten POP codes: {len(unique_ten_pop)}')
print(f'Unique Ma diem do: {len(unique_ma_diem_do)}')
print(f'Rows with ALL months = no data: {has_no_data}')
