import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import openpyxl

wb = openpyxl.load_workbook(
    r'c:\Users\ABC\Desktop\Bao cao tieu thu dien\BaoCao_TongHop_20260713_191433.xlsx',
    read_only=True, data_only=True
)
ws = wb['Tổng hợp']

# Collect: KhuVuc -> sample data
khu_vuc_samples = {}
loai_pop_count = {}

for row in ws.iter_rows(min_row=2, values_only=True):
    if row[8] != 'Tổng cộng':
        continue
    kv = str(row[2]) if row[2] else 'NONE'
    loai = str(row[3]) if row[3] else 'NONE'
    ten = str(row[1]) if row[1] else ''
    dia_chi = str(row[7]) if row[7] else ''

    # khu_vuc samples
    if kv not in khu_vuc_samples:
        khu_vuc_samples[kv] = []
    if len(khu_vuc_samples[kv]) < 3:
        khu_vuc_samples[kv].append((ten, loai, dia_chi[:80]))

    # loai pop count
    loai_pop_count[loai] = loai_pop_count.get(loai, 0) + 1

print('=== KHU VUC -> sample (TenPOP, LoaiPOP, DiaChi) ===')
for kv in sorted(khu_vuc_samples.keys()):
    print(f'\nKHU_VUC={kv!r}')
    for ten, loai, dc in khu_vuc_samples[kv]:
        print(f'  TenPOP={ten!r} LoaiPOP={loai!r}')
        print(f'  DiaChi={dc!r}')

print('\n=== LOAI POP counts ===')
for k, v in sorted(loai_pop_count.items()):
    print(f'  {k!r}: {v}')

# Check Ten POP prefix pattern vs KhuVuc
print('\n=== Checking if TenPOP prefix matches KhuVuc ===')
match_count = 0
total = 0
wb2 = openpyxl.load_workbook(
    r'c:\Users\ABC\Desktop\Bao cao tieu thu dien\BaoCao_TongHop_20260713_191433.xlsx',
    read_only=True, data_only=True
)
ws2 = wb2['Tổng hợp']
for row in ws2.iter_rows(min_row=2, values_only=True):
    if row[8] != 'Tổng congng' and row[8] != 'Tổng cộng':
        continue
    if not row[1] or not row[2]:
        continue
    total += 1
    ten = str(row[1])
    kv = str(row[2])
    if ten.startswith(kv):
        match_count += 1

print(f'TenPOP starts with KhuVuc: {match_count}/{total}')
