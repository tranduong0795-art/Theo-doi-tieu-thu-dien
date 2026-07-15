# ⚡ Hệ Thống Giám Sát Tiêu Thụ Điện Năng POP

Hệ thống theo dõi và phân tích dữ liệu điện tiêu thụ tại các trạm POP (Point of Presence) trên nhiều tỉnh/thành.

---

## 📁 Cấu Trúc Thư Mục

```
Bao cao tieu thu dien/
├── backend/                # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── core/           # Cấu hình (config.py)
│   │   ├── db/             # Kết nối database
│   │   ├── models/         # ORM models
│   │   ├── services/       # Business logic dùng chung
│   │   └── api/v1/         # API endpoints
│   ├── alembic/            # Database migrations
│   ├── scripts/            # Script tiện ích
│   ├── .env                # Biến môi trường (không commit)
│   └── requirements.txt
├── frontend/               # React + Vite + TypeScript
│   └── src/
│       ├── api/            # API client
│       ├── components/     # UI components
│       ├── constants/      # Màu sắc, hằng số
│       └── pages/          # Dashboard
├── tests/                  # pytest
└── README.md
```

---

## 🚀 Hướng Dẫn Cài Đặt & Khởi Động

### Yêu Cầu Hệ Thống
- Python 3.13+ ✅
- Node.js 18+ ✅ (v24.18.0)
- PostgreSQL 16 (đang cài)

### Bước 1: Cài Python Dependencies
```powershell
pip install -r backend/requirements.txt python-dateutil
```

### Bước 2: Cấu Hình Database
Sửa file `backend/.env`:
```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/pop_electricity
```

Tạo database:
```powershell
$env:PATH += ";C:\Program Files\PostgreSQL\16\bin"
psql -U postgres -c "CREATE DATABASE pop_electricity;"
```

### Bước 3: Chạy Database Migration
```powershell
cd backend
python -m alembic upgrade head
```

### Bước 4: Seed Dữ Liệu Demo
```powershell
cd backend
python scripts/seed_demo_data.py
```

### Bước 5: Khởi Động Backend
```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```
→ API docs: http://localhost:8000/docs

### Bước 6: Khởi Động Frontend
```powershell
cd frontend
npm run dev
```
→ Dashboard: http://localhost:5173

---

## 🧪 Chạy Tests
```powershell
python -m pytest tests/test_period_comparison.py -v
```

---

## 📊 Ý Nghĩa Các Chỉ Số Dashboard

### Bộ Lọc
| Bộ lọc | Mô tả |
|--------|-------|
| Khu Vực | 27 vùng: BGG (Bắc Giang), HPG (Hải Phòng), HT1-4 (Hà Nội)... |
| Loại POP | Indoor, Outdoor, Metro, POP+, Văn Phòng, Nhà Công |
| Tháng tham chiếu | Tháng cần xem báo cáo |
| Kỳ so sánh | Tháng trước / 3 tháng / 6 tháng / Cùng kỳ năm trước |

### Quy Ước Màu
> Tăng tiêu thụ = ĐỎ (cần chú ý), Giảm = XANH (tiết kiệm)

### Mapping Khu Vực → Tỉnh
BGG=Bắc Giang, BNH=Bắc Ninh, CBG=Cao Bằng, DBN=Điện Biên,
HBH=Hòa Bình, HDG=Hải Dương, HNM=Hà Nam, HPG=Hải Phòng,
HT1/2/3/4=Hà Nội, HTH=Hà Tĩnh, HYN=Hưng Yên, LCI=Lào Cai,
LSN=Lạng Sơn, NBH=Ninh Bình, NDH=Nam Định, PTO=Phú Thọ,
QNH=Quảng Ninh, SLA=Sơn La, TBH=Thái Bình, THA=Thanh Hóa,
TNN=Thái Nguyên, TQG=Tuyên Quang, VPC=Vĩnh Phúc, YBI=Yên Bái

---

## 🔒 Bảo Mật
- Không commit file `.env`
- Mật khẩu EVN Bot KHÔNG được lưu vào database hay log
- API keys AccuWeather/Gemini chỉ đặt trong biến môi trường

---

## 📋 Trạng Thái Giai Đoạn
| Giai đoạn | Mô tả | Trạng thái |
|-----------|-------|-----------|
| 1 | Dashboard giám sát điện năng | ✅ Hoàn thành |
| 2 | Database thời tiết AccuWeather | ⏳ Sắp triển khai |
| 3 | Import Excel → Database | ⏳ Sắp triển khai |
| 4 | Tự động hóa EVN Bot | ⏳ Sắp triển khai |
| 5 | Báo cáo KPI + tương quan thời tiết | ⏳ Sắp triển khai |
| 6 | Database thiết bị + tích hợp cuối | ⏳ Sắp triển khai |
