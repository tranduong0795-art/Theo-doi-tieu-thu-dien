"""
Mapping from Khu_Vuc code (3-letter abbreviation from EVN Excel) to province name.
Derived from address data analysis of the actual Excel report.
"""

KHU_VUC_TO_PROVINCE: dict[str, str] = {
    "BGG": "Bắc Giang",
    "BNH": "Bắc Ninh",
    "CBG": "Cao Bằng",
    "DBN": "Điện Biên",
    "HBH": "Hòa Bình",
    "HDG": "Hải Dương",
    "HNM": "Hà Nam",
    "HPG": "Hải Phòng",
    "HT1": "Hà Nội",
    "HT2": "Hà Nội",
    "HT3": "Hà Nội",
    "HT4": "Hà Nội",
    "HTH": "Hà Tĩnh",
    "HYN": "Hưng Yên",
    "LCI": "Lào Cai",
    "LSN": "Lạng Sơn",
    "NBH": "Ninh Bình",
    "NDH": "Nam Định",
    "PTO": "Phú Thọ",
    "QNH": "Quảng Ninh",
    "SLA": "Sơn La",
    "TBH": "Thái Bình",
    "THA": "Thanh Hóa",
    "TNN": "Thái Nguyên",
    "TQG": "Tuyên Quang",
    "VPC": "Vĩnh Phúc",
    "YBI": "Yên Bái",
}

# Normalize Loai POP values from Excel to canonical form
POP_TYPE_NORMALIZE: dict[str, str] = {
    "Indoor": "Indoor",
    "Outdoor": "Outdoor",
    "Metro": "Metro",
    "POP+": "POP+",
    "Văn Phòng": "Văn Phòng",
    "Văn phòng": "Văn Phòng",  # normalize case
    "Nhà Công": "Nhà Công",
}


def resolve_province(khu_vuc: str | None) -> str | None:
    """Resolve a Khu_Vuc code to its province name. Returns None if unknown."""
    if not khu_vuc:
        return None
    return KHU_VUC_TO_PROVINCE.get(khu_vuc.strip().upper())


def normalize_pop_type(raw: str | None) -> str | None:
    """Normalize Loai POP to canonical form (handles case variants)."""
    if not raw:
        return None
    return POP_TYPE_NORMALIZE.get(raw.strip(), raw.strip())
