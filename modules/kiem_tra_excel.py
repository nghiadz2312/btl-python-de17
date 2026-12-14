# =====================================================================
# PHÂN TÍCH, KIỂM TRA DỮ LIỆU NỘI BỘ TỪ FILE EXCEL
# ---------------------------------------------------------------------
# Đọc 1 file Excel (ví dụ bảng lương nhân viên) và tìm các lỗi hay gặp:
#   1. Ô bị bỏ trống
#   2. Dòng bị trùng lặp hoàn toàn
#   3. Mã (cột khoá) bị trùng
#   4. Số âm ở các cột số (lương, số ngày công... không được âm),
#      và ô gõ chữ trong cột số (ví dụ cột ngày công có ô ghi "nghỉ phép")
#   5. Email sai định dạng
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


def hien_thi(gia_tri):
    """Đổi giá trị thành chữ để ghi vào thông báo lỗi.
    Số thực có phần thập phân bằng 0 (ví dụ -5000000.0) thì bỏ ".0" cho dễ đọc."""
    if isinstance(gia_tri, float) and gia_tri.is_integer():
        return str(int(gia_tri))
    return str(gia_tri)


def la_cot_so(cot_goc, cot_da_doi):
    """Coi là cột số nếu quá nửa số ô có dữ liệu là số.
    cot_goc: cột ban đầu; cot_da_doi: cột sau khi đổi sang số (ô chữ thành NaN)."""
    so_o_co_du_lieu = cot_goc.notna().sum()
    so_o_la_so = cot_da_doi.notna().sum()
    if so_o_co_du_lieu == 0:
        return False
    if so_o_la_so * 2 > so_o_co_du_lieu:
        return True
    return False


def email_hop_le(email):
    """Email hợp lệ khi:
    - không có khoảng trắng
    - có đúng 1 dấu @
    - phần trước @ không rỗng
    - phần sau @ có dấu chấm, dấu chấm không nằm ở đầu, ở cuối, không có 2 dấu chấm liền nhau
    Ví dụ sai: an@@example.com, an@example, a b@x.com, an@.com"""
    if " " in email:
        return False
    if email.count("@") != 1:
        return False
    cac_phan = email.split("@")
    phan_ten = cac_phan[0]
    phan_mien = cac_phan[1]
    if phan_ten == "":
        return False
    if "." not in phan_mien:
        return False
    if phan_mien.startswith(".") or phan_mien.endswith("."):
        return False
    if ".." in phan_mien:
        return False
    return True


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
                                "Lỗi": "Mã bị trùng: " + hien_thi(bang.loc[chi_so, cot_khoa])})

    # 4. Số âm ở các cột số.
    #    Cột có lẫn ô chữ (ví dụ "nghỉ phép") thì pandas coi cả cột là cột chữ,
    #    nên phải tự đổi từng ô sang số: ô nào không đổi được thì là ô chữ.
    for ten_cot in bang.columns:
        if ten_cot == cot_khoa:
            continue
        cot_da_doi = pd.to_numeric(bang[ten_cot], errors="coerce")   # ô không phải số -> NaN
        if la_cot_so(bang[ten_cot], cot_da_doi) == False:
            continue
        for chi_so in bang.index:
            gia_tri_goc = bang.loc[chi_so, ten_cot]
            gia_tri_so = cot_da_doi[chi_so]
            if pd.isna(gia_tri_goc):
                continue                      # ô trống đã báo ở bước 1
            if pd.isna(gia_tri_so):
                cac_loi.append({"Dòng Excel": chi_so + 2, "Cột": ten_cot,
                                "Lỗi": "Không phải số: " + hien_thi(gia_tri_goc)})
            elif gia_tri_so < 0:
                cac_loi.append({"Dòng Excel": chi_so + 2, "Cột": ten_cot,
                                "Lỗi": "Giá trị âm: " + hien_thi(gia_tri_goc)})

    # 5. Email sai định dạng (cột nào có chữ "email" trong tên)
    for ten_cot in bang.columns:
        if "email" in str(ten_cot).lower():
            for chi_so in bang.index:
                email = bang.loc[chi_so, ten_cot]
                if pd.isna(email):
                    continue                  # ô trống đã báo ở bước 1
                email = str(email)
                if email_hop_le(email) == False:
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
    """Ví dụ: tổng lương và lương trung bình theo phòng ban.
    Số người đếm cả người bị trống ô lương (dùng size, không dùng count vì count bỏ qua ô trống).
    Người bị trống ô nhóm (ví dụ chưa ghi phòng ban) được gom vào nhóm "(Trống)" chứ không bị bỏ mất."""
    bang = bang.copy()
    bang[cot_nhom] = bang[cot_nhom].fillna("(Trống)")
    nhom = bang.groupby(cot_nhom)

    so_nguoi = nhom.size()                       # đếm mọi dòng của nhóm
    so_o_co_so = nhom[cot_so].count()            # chỉ đếm ô có số
    so_o_trong = so_nguoi - so_o_co_so

    ket_qua = pd.DataFrame({
        "Số người": so_nguoi,
        "Số ô trống": so_o_trong,
        "Tổng": nhom[cot_so].sum().round(0),
        "Trung bình": nhom[cot_so].mean().round(0),   # trung bình của các ô có số
    })
    ket_qua = ket_qua.reset_index()
    return ket_qua
