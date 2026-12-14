# =====================================================================
# SO KHỚP DỮ LIỆU GIỮA NHIỀU BÁO CÁO
# ---------------------------------------------------------------------
# Ví dụ: cùng một danh sách đơn hàng nhưng có 3 bộ phận làm 3 báo cáo
#   (Bán hàng, Kế toán, Kho). Chương trình ghép các báo cáo theo MÃ ĐƠN
#   rồi kiểm tra từng đơn:
#     - Khớp          : có ở tất cả báo cáo và số tiền bằng nhau
#     - Lệch số liệu  : có ở tất cả báo cáo nhưng số tiền khác nhau
#     - Thiếu dữ liệu : đơn bị thiếu ở ít nhất 1 báo cáo
# =====================================================================
import pandas as pd


def dinh_dang_so(so):
    """Đổi số thành chuỗi có dấu chấm ngăn cách hàng nghìn: 1500000 -> "1.500.000"."""
    chuoi = format(int(round(so)), ",")      # format(..., ",") -> "1,500,000"
    chuoi = chuoi.replace(",", ".")          # đổi dấu phẩy thành dấu chấm kiểu Việt Nam
    return chuoi


def tim_ma_trung(bang, cot_khoa):
    """Tìm các mã bị lặp trong 1 báo cáo (mã lặp làm kết quả so khớp sai)."""
    bi_trung = bang[bang[cot_khoa].duplicated(keep=False)]
    return bi_trung


def tim_cot_chung(cac_bang):
    """Trả về danh sách tên cột mà báo cáo nào cũng có."""
    cot_chung = []
    for ten_cot in cac_bang[0].columns:
        co_o_tat_ca = True
        for bang in cac_bang:
            if ten_cot not in bang.columns:
                co_o_tat_ca = False
        if co_o_tat_ca == True:
            cot_chung.append(ten_cot)
    return cot_chung


def tim_cot_so_chung(cac_bang, cot_chung):
    """Trong các cột chung, giữ lại những cột là cột số ở tất cả báo cáo
    (chỉ cột số mới so sánh lớn nhỏ, tính chênh lệch được)."""
    cot_so_chung = []
    for ten_cot in cot_chung:
        la_cot_so = True
        for bang in cac_bang:
            if pd.api.types.is_numeric_dtype(bang[ten_cot]) == False:
                la_cot_so = False
        if la_cot_so == True:
            cot_so_chung.append(ten_cot)
    return cot_so_chung


def chuan_hoa_ma(gia_tri):
    """Đưa mã về dạng chữ để các báo cáo ghép được với nhau, kể cả khi
    báo cáo này lưu mã dạng số, báo cáo kia lưu dạng chữ.
    Ví dụ: số 1, số 1.0 và chữ " 1 " đều thành chữ "1"."""
    if pd.isna(gia_tri):
        return gia_tri
    # Excel hay lưu số nguyên thành số thực (1 -> 1.0): bỏ phần ".0"
    if isinstance(gia_tri, float) and gia_tri.is_integer():
        gia_tri = int(gia_tri)
    return str(gia_tri).strip()


def so_khop_nhieu_bao_cao(cac_bang, cac_ten, cot_khoa, cot_gia_tri):
    """
    cac_bang    : danh sách các DataFrame (mỗi báo cáo 1 bảng)
    cac_ten     : tên các báo cáo, ví dụ ["Bán hàng", "Kế toán", "Kho"]
    cot_khoa    : cột dùng để ghép, ví dụ "Mã đơn"
    cot_gia_tri : cột cần so sánh, ví dụ "Số tiền"
    Trả về bảng kết quả có cột "Trạng thái" và "Ghi chú".
    """
    ket_qua = None

    # Bước 1: ghép lần lượt các báo cáo theo cột khoá
    for i in range(len(cac_bang)):
        bang = cac_bang[i][[cot_khoa, cot_gia_tri]].copy()
        # Cột khoá ở các báo cáo có thể khác kiểu (số / chữ): đưa hết về dạng chữ rồi mới ghép
        cac_ma = []
        for gia_tri in bang[cot_khoa]:
            cac_ma.append(chuan_hoa_ma(gia_tri))
        bang[cot_khoa] = cac_ma
        bang = bang.rename(columns={cot_gia_tri: cac_ten[i]})   # đổi tên cột số tiền thành tên báo cáo

        if ket_qua is None:
            ket_qua = bang
        else:
            # how="outer": giữ lại cả những mã chỉ có ở 1 bên
            ket_qua = ket_qua.merge(bang, on=cot_khoa, how="outer")

    # Bước 2: kiểm tra từng dòng
    cac_trang_thai = []
    cac_ghi_chu = []

    for chi_so, dong in ket_qua.iterrows():
        bao_cao_thieu = []
        cac_gia_tri = []

        for ten in cac_ten:
            if pd.isna(dong[ten]):            # ô trống = báo cáo này không có mã đơn đó
                bao_cao_thieu.append(ten)
            else:
                cac_gia_tri.append(dong[ten])

        if len(bao_cao_thieu) > 0:
            cac_trang_thai.append("Thiếu dữ liệu")
            cac_ghi_chu.append("Không có trong: " + ", ".join(bao_cao_thieu))
        else:
            chenh_lech = max(cac_gia_tri) - min(cac_gia_tri)
            if chenh_lech > 0.001:
                cac_trang_thai.append("Lệch số liệu")
                cac_ghi_chu.append("Chênh lệch: " + dinh_dang_so(chenh_lech))
            else:
                cac_trang_thai.append("Khớp")
                cac_ghi_chu.append("")

    ket_qua["Trạng thái"] = cac_trang_thai
    ket_qua["Ghi chú"] = cac_ghi_chu
    ket_qua = ket_qua.sort_values(cot_khoa).reset_index(drop=True)
    return ket_qua


def tom_tat_so_khop(bang_ket_qua):
    """Đếm số dòng theo từng trạng thái."""
    bang = bang_ket_qua["Trạng thái"].value_counts().reset_index()
    bang.columns = ["Trạng thái", "Số dòng"]
    return bang


def xuat_ket_qua_so_khop(bang_ket_qua, duong_dan):
    """Ghi kết quả ra Excel: sheet tóm tắt, sheet các dòng có vấn đề, sheet đầy đủ."""
    co_van_de = bang_ket_qua[bang_ket_qua["Trạng thái"] != "Khớp"]

    with pd.ExcelWriter(duong_dan) as file_excel:
        tom_tat_so_khop(bang_ket_qua).to_excel(file_excel, sheet_name="Tóm tắt", index=False)
        co_van_de.to_excel(file_excel, sheet_name="Dòng có vấn đề", index=False)
        bang_ket_qua.to_excel(file_excel, sheet_name="Đầy đủ", index=False)

    return duong_dan
