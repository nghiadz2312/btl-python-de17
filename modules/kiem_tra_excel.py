# =====================================================================
# PHÂN TÍCH, KIỂM TRA DỮ LIỆU NỘI BỘ TỪ FILE EXCEL
# ---------------------------------------------------------------------
# Đọc 1 file Excel (ví dụ bảng lương nhân viên) và tìm các lỗi hay gặp:
#   1. Ô bị bỏ trống
#   2. Dòng bị trùng lặp hoàn toàn
#   3. Mã (cột khoá) bị trùng
#   4. Số âm ở các cột số (lương, số ngày công... không được âm)
#   5. Email sai định dạng (không có @ hoặc không có dấu chấm)
# Sau đó thống kê mô tả các cột số (trung bình, min, max...).
# =====================================================================
import pandas as pd


def doc_excel(duong_dan_hoac_file):
    """Đọc sheet đầu tiên của file Excel thành DataFrame."""
    bang = pd.read_excel(duong_dan_hoac_file)
    return bang


def thieu_dong_tieu_de(bang):
    """Kiểm tra dòng đầu tiên của file có phải là tên cột không.
    Nếu phía trên bảng có dòng tiêu đề, dòng trống... thì pandas không tìm thấy tên cột
    và tự đặt tên "Unnamed: 0", "Unnamed: 1"... Từ một nửa số cột trở lên như vậy thì coi là sai định dạng."""
    so_cot_khong_ten = 0
    for ten_cot in bang.columns:
        if str(ten_cot).startswith("Unnamed"):
            so_cot_khong_ten = so_cot_khong_ten + 1
    if so_cot_khong_ten * 2 >= len(bang.columns):
        return True
    return False


def thong_tin_chung(bang):
    """Số dòng, số cột, kiểu dữ liệu và số ô trống của từng cột."""
    danh_sach = []
    for ten_cot in bang.columns:
        mot_cot = {
            "Cột": ten_cot,
            "Kiểu dữ liệu": str(bang[ten_cot].dtype),
            "Số ô trống": int(bang[ten_cot].isna().sum()),
            "Số giá trị khác nhau": int(bang[ten_cot].nunique()),
        }
        danh_sach.append(mot_cot)
    return pd.DataFrame(danh_sach)


def kiem_tra_loi(bang, cot_khoa):
    """Trả về bảng liệt kê từng lỗi: dòng nào (theo số dòng trong Excel), cột nào, lỗi gì.
    Số dòng Excel = chỉ số pandas + 2 (vì dòng 1 là tiêu đề, pandas đếm từ 0)."""
    cac_loi = []

    # 1. Ô trống
    for chi_so, dong in bang.iterrows():
        for ten_cot in bang.columns:
            if pd.isna(dong[ten_cot]):
                cac_loi.append({"Dòng Excel": chi_so + 2, "Cột": ten_cot, "Lỗi": "Bỏ trống"})

    # 2. Dòng trùng lặp hoàn toàn (giống hệt 1 dòng phía trên)
    bi_trung = bang.duplicated()
    for chi_so in bang.index:
        if bi_trung[chi_so] == True:
            cac_loi.append({"Dòng Excel": chi_so + 2, "Cột": "(cả dòng)", "Lỗi": "Dòng trùng lặp"})

    # 3. Mã bị trùng: bỏ các dòng trùng lặp hoàn toàn ra trước (đã báo ở bước 2),
    #    phần còn lại mà vẫn trùng mã thì mới là 2 người khác nhau dùng chung 1 mã
    if cot_khoa in bang.columns:
        bang_bo_dong_trung = bang[bi_trung == False]
        ma_trung = bang_bo_dong_trung[cot_khoa].duplicated(keep=False)
        for chi_so in bang_bo_dong_trung.index:
            if ma_trung[chi_so] == True:
                cac_loi.append({"Dòng Excel": chi_so + 2, "Cột": cot_khoa,
                                "Lỗi": "Mã bị trùng: " + str(bang.loc[chi_so, cot_khoa])})

    # 4. Số âm ở các cột số
    for ten_cot in bang.select_dtypes(include="number").columns:
        for chi_so in bang.index:
            gia_tri = bang.loc[chi_so, ten_cot]
            if pd.notna(gia_tri) and gia_tri < 0:
                cac_loi.append({"Dòng Excel": chi_so + 2, "Cột": ten_cot,
                                "Lỗi": "Giá trị âm: " + str(gia_tri)})

    # 5. Email sai định dạng (cột nào có chữ "email" trong tên)
    for ten_cot in bang.columns:
        if "email" in str(ten_cot).lower():
            for chi_so in bang.index:
                email = bang.loc[chi_so, ten_cot]
                if pd.isna(email):
                    continue                  # ô trống đã báo ở bước 1
                email = str(email)
                if "@" not in email or "." not in email:
                    cac_loi.append({"Dòng Excel": chi_so + 2, "Cột": ten_cot,
                                    "Lỗi": "Email sai định dạng: " + email})

    bang_loi = pd.DataFrame(cac_loi, columns=["Dòng Excel", "Cột", "Lỗi"])
    bang_loi = bang_loi.sort_values("Dòng Excel").reset_index(drop=True)
    return bang_loi


def thong_ke_cot_so(bang):
    """Thống kê mô tả các cột số: số lượng, trung bình, nhỏ nhất, lớn nhất..."""
    bang_so = bang.select_dtypes(include="number")
    if len(bang_so.columns) == 0:
        return pd.DataFrame()
    mo_ta = bang_so.describe().round(2)
    mo_ta = mo_ta.rename(index={
        "count": "Số lượng", "mean": "Trung bình", "std": "Độ lệch chuẩn",
        "min": "Nhỏ nhất", "25%": "25%", "50%": "Trung vị", "75%": "75%", "max": "Lớn nhất",
    })
    return mo_ta


def thong_ke_theo_nhom(bang, cot_nhom, cot_so):
    """Ví dụ: tổng lương và lương trung bình theo phòng ban."""
    nhom = bang.groupby(cot_nhom)
    ket_qua = nhom[cot_so].agg(["count", "sum", "mean"]).round(0)
    ket_qua = ket_qua.rename(columns={"count": "Số người", "sum": "Tổng", "mean": "Trung bình"})
    ket_qua = ket_qua.reset_index()
    return ket_qua
