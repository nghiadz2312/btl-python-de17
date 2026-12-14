# =====================================================================
# THỐNG KÊ, XỬ LÝ SỐ LIỆU ĐÃ CRAWL (dùng pandas)
# =====================================================================
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # vẽ biểu đồ ra file ảnh, không cần mở cửa sổ
import matplotlib.pyplot as plt


def tong_quan_sach(bang_sach):
    """Các con số tổng quan về giá sách."""
    # float() đổi kiểu số của pandas về số thực bình thường của Python
    ket_qua = {
        "Số đầu sách": len(bang_sach),
        "Giá trung bình (£)": round(float(bang_sach["Giá (£)"].mean()), 2),
        "Giá thấp nhất (£)": float(bang_sach["Giá (£)"].min()),
        "Giá cao nhất (£)": float(bang_sach["Giá (£)"].max()),
        "Số sao trung bình": round(float(bang_sach["Số sao"].mean()), 2),
    }
    return ket_qua


def thong_ke_theo_sao(bang_sach):
    """Đếm số sách và giá trung bình theo từng mức sao (1-5)."""
    nhom = bang_sach.groupby("Số sao")
    bang = nhom["Giá (£)"].agg(["count", "mean"])
    bang = bang.rename(columns={"count": "Số sách", "mean": "Giá trung bình (£)"})
    bang["Giá trung bình (£)"] = bang["Giá trung bình (£)"].round(2)
    bang = bang.reset_index()
    return bang


def thong_ke_theo_khoang_gia(bang_sach):
    """Chia sách theo khoảng giá: dưới 20, 20-40, trên 40."""
    cac_moc = [0, 20, 40, 1000]
    cac_nhan = ["Dưới £20", "£20 - £40", "Trên £40"]
    khoang_gia = pd.cut(bang_sach["Giá (£)"], bins=cac_moc, labels=cac_nhan)
    bang = khoang_gia.value_counts().reindex(cac_nhan).reset_index()
    bang.columns = ["Khoảng giá", "Số sách"]
    return bang


def top_sach_dat_nhat(bang_sach, so_luong):
    bang = bang_sach.sort_values("Giá (£)", ascending=False)
    bang = bang.head(so_luong)
    bang = bang[["Tên sách", "Giá (£)", "Số sao"]]
    return bang


def top_tac_gia(bang_quote, so_luong):
    """Tác giả có nhiều quote nhất."""
    bang = bang_quote["Tác giả"].value_counts().head(so_luong).reset_index()
    bang.columns = ["Tác giả", "Số quote"]
    return bang


def dem_tag(bang_quote):
    """Đếm số lần xuất hiện của mỗi tag. Cột Tags có dạng "love, life, books"."""
    dem = {}
    for chuoi_tag in bang_quote["Tags"]:
        if chuoi_tag == "":
            continue
        cac_tag = chuoi_tag.split(", ")
        for tag in cac_tag:
            if tag in dem:
                dem[tag] = dem[tag] + 1
            else:
                dem[tag] = 1

    bang = pd.DataFrame(list(dem.items()), columns=["Tag", "Số lần"])
    bang = bang.sort_values("Số lần", ascending=False)
    bang = bang.reset_index(drop=True)
    return bang


MAU_COT = "#257de0"          # 1 chuỗi số liệu -> 1 màu xanh duy nhất
MAU_CHU_PHU = "#666666"      # màu chữ trục, nhãn
MAU_LUOI = "#e6e6e6"         # lưới mờ để không lấn át cột


def ve_mot_bieu_do_cot(truc, cac_nhan, cac_gia_tri, tieu_de, ten_truc_x):
    """Vẽ 1 biểu đồ cột gọn gàng: cột mảnh, lưới mờ, ghi số trên đầu mỗi cột."""
    cac_cot = truc.bar(cac_nhan, cac_gia_tri, color=MAU_COT, width=0.6)
    truc.bar_label(cac_cot, padding=3, color="#191919", fontsize=9)   # số trên đầu cột

    truc.set_title(tieu_de, loc="left", fontsize=11)
    truc.set_xlabel(ten_truc_x, color=MAU_CHU_PHU)
    truc.set_ylabel("Số sách", color=MAU_CHU_PHU)
    truc.tick_params(colors=MAU_CHU_PHU)

    truc.grid(axis="y", color=MAU_LUOI)
    truc.set_axisbelow(True)                      # lưới nằm dưới cột
    truc.spines["top"].set_visible(False)         # bỏ khung trên, phải cho thoáng
    truc.spines["right"].set_visible(False)
    truc.spines["left"].set_color(MAU_LUOI)
    truc.spines["bottom"].set_color(MAU_CHU_PHU)


def ve_bieu_do_sach(bang_sach, duong_dan_anh):
    """Vẽ 2 biểu đồ (số sách theo sao, số sách theo khoảng giá) và lưu thành file PNG
    để đính kèm vào email báo cáo."""
    theo_sao = thong_ke_theo_sao(bang_sach)
    theo_gia = thong_ke_theo_khoang_gia(bang_sach)

    # subplots(1, 2): 1 hàng, 2 biểu đồ cạnh nhau
    ket_qua = plt.subplots(1, 2, figsize=(10, 4))
    hinh = ket_qua[0]
    cac_truc = ket_qua[1]
    truc_trai = cac_truc[0]
    truc_phai = cac_truc[1]

    ve_mot_bieu_do_cot(truc_trai, theo_sao["Số sao"].astype(str), theo_sao["Số sách"],
                       "Số sách theo số sao", "Số sao")
    ve_mot_bieu_do_cot(truc_phai, theo_gia["Khoảng giá"].astype(str), theo_gia["Số sách"],
                       "Số sách theo khoảng giá", "Khoảng giá")

    hinh.tight_layout()
    os.makedirs(os.path.dirname(duong_dan_anh), exist_ok=True)
    hinh.savefig(duong_dan_anh, dpi=120)
    plt.close(hinh)
    return duong_dan_anh


def xuat_bao_cao_excel(bang_sach, duong_dan):
    """Ghi dữ liệu + các bảng thống kê vào 1 file Excel, mỗi bảng 1 sheet."""
    os.makedirs(os.path.dirname(duong_dan), exist_ok=True)

    tong_quan = tong_quan_sach(bang_sach)
    bang_tong_quan = pd.DataFrame(list(tong_quan.items()), columns=["Chỉ số", "Giá trị"])

    with pd.ExcelWriter(duong_dan) as file_excel:
        bang_tong_quan.to_excel(file_excel, sheet_name="Tổng quan", index=False)
        thong_ke_theo_sao(bang_sach).to_excel(file_excel, sheet_name="Theo số sao", index=False)
        thong_ke_theo_khoang_gia(bang_sach).to_excel(file_excel, sheet_name="Theo khoảng giá", index=False)
        top_sach_dat_nhat(bang_sach, 10).to_excel(file_excel, sheet_name="Top 10 đắt nhất", index=False)
        bang_sach.to_excel(file_excel, sheet_name="Dữ liệu gốc", index=False)

    return duong_dan
