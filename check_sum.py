import pandas as pd

df = pd.read_excel('BaoCao_TongHop_20260713_191433.xlsx', sheet_name='Tổng hợp')
df['Sản lượng 1/2025'] = pd.to_numeric(df['Sản lượng 1/2025'], errors='coerce').fillna(0)

print('Total raw sum:', df['Sản lượng 1/2025'].sum())
print('Total Tổng cộng sum:', df[df['Phân loại'] == 'Tổng cộng']['Sản lượng 1/2025'].sum())

df['Mã PD'] = df['Mã PD'].astype(str).str.strip()
df['Mã KH'] = df['Mã KH'].astype(str).str.strip().replace('nan', '')
df['Mã điểm đo đếm'] = df['Mã điểm đo đếm'].astype(str).str.strip().replace('nan', '')

def get_meter_key(row):
    pd_val = row['Mã PD']
    pop_val = str(row.get('Tên POP', '')).strip()
    md_val = row['Mã điểm đo đếm']
    kh_val = row['Mã KH']
    if not md_val:
        md_val = kh_val if kh_val else pd_val
    return f"{pd_val}_{pop_val}_{md_val}"

df['meter_key'] = df.apply(get_meter_key, axis=1)

# Find duplicates
df_tc = df[df['Phân loại'] == 'Tổng cộng']
dup = df_tc.groupby(['Mã PD', 'Tên POP']).size()
print("Duplicates in Tổng cộng:", dup[dup > 1])

tong_cong_keys = set(df[df['Phân loại'] == 'Tổng cộng']['meter_key'])
df_tong = df[(df['Phân loại'] == 'Tổng cộng') | (~df['meter_key'].isin(tong_cong_keys))].copy()

print('Sum after my filter logic:', df_tong['Sản lượng 1/2025'].sum())

# Find which rows from "Tổng cộng" were lost!
# Are there any "Tổng cộng" rows that were LOST? No, df_tong explicitly keeps all "Tổng cộng" rows!
# But wait, my database sum is 728,444! My df_tong sum is probably 737,344!
df_lost = df[(df['meter_key'].isin(tong_cong_keys)) & (df['Phân loại'] != 'Tổng cộng')]
df_lost_gt0 = df_lost[df_lost['Sản lượng 1/2025'] > 0]
print('Sum of lost rows > 0:', pd.to_numeric(df_lost_gt0['Sản lượng 1/2025'], errors='coerce').sum())
print(df_lost_gt0[['Mã PD', 'Tên POP', 'Phân loại', 'Sản lượng 1/2025']])
