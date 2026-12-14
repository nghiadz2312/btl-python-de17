# =====================================================================
# TẠO DỮ LIỆU MẪU ĐỂ DEMO
#   - 3 báo cáo đơn hàng (Bán hàng, Kế toán, Kho) có cố tình để lệch -> demo SO KHỚP
#   - 1 bảng lương nhân viên có cố tình để lỗi                        -> demo KIỂM TRA EXCEL
# Chạy:  python tao_du_lieu_mau.py
# =====================================================================
import os
import random
import pandas as pd

os.makedirs("data", exist_ok=True)
random.seed(2026)        # cố định số ngẫu nhiên -> lần nào chạy cũng ra cùng dữ liệu

# ---------------- 3 BÁO CÁO ĐƠN HÀNG ----------------
cac_khach_hang = ["Công ty An Phát", "Cửa hàng Minh Anh", "Shop Hoa Mai", "Công ty Đại Việt",
                  "Nhà sách Tri Thức", "Siêu thị Bình Minh", "Cửa hàng Thu Trang"]

don_ban_hang = []
for so in range(1, 31):
    ma_don = "DH" + str(so).zfill(3)                 # DH001, DH002, ...
    khach = random.choice(cac_khach_hang)
    so_tien = random.randint(5, 80) * 100000         # từ 500.000 đến 8.000.000
    don_ban_hang.append({"Mã đơn": ma_don, "Khách hàng": khach, "Số tiền": so_tien})

bang_ban_hang = pd.DataFrame(don_ban_hang)

# Kế toán: chép từ bán hàng, rồi cố tình làm sai vài chỗ
bang_ke_toan = bang_ban_hang.copy()
bang_ke_toan.loc[4, "Số tiền"] = bang_ke_toan.loc[4, "Số tiền"] + 500000      # DH005 lệch
bang_ke_toan.loc[11, "Số tiền"] = bang_ke_toan.loc[11, "Số tiền"] - 200000    # DH012 lệch
bang_ke_toan = bang_ke_toan.drop(index=[19])                                   # thiếu DH020
don_moi = pd.DataFrame([{"Mã đơn": "DH031", "Khách hàng": "Shop Hoa Mai", "Số tiền": 1200000}])
bang_ke_toan = pd.concat([bang_ke_toan, don_moi], ignore_index=True)          # thừa DH031

# Kho: chép từ bán hàng, thiếu 2 đơn và lệch 1 đơn
bang_kho = bang_ban_hang.copy()
bang_kho = bang_kho.drop(index=[7, 25])                                        # thiếu DH008, DH026
bang_kho.loc[14, "Số tiền"] = bang_kho.loc[14, "Số tiền"] + 1000000           # DH015 lệch

bang_ban_hang.to_excel("data/bao_cao_ban_hang.xlsx", index=False)
bang_ke_toan.to_excel("data/bao_cao_ke_toan.xlsx", index=False)
bang_kho.to_excel("data/bao_cao_kho.xlsx", index=False)
print("Đã tạo 3 báo cáo: data/bao_cao_ban_hang.xlsx, bao_cao_ke_toan.xlsx, bao_cao_kho.xlsx")

# ---------------- BẢNG LƯƠNG NHÂN VIÊN ----------------
cac_ho = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi"]
cac_ten = ["An", "Bình", "Châu", "Dũng", "Hà", "Hương", "Khánh", "Linh", "Minh", "Nam", "Phương", "Quân"]
cac_phong = ["Kinh doanh", "Kế toán", "Kỹ thuật", "Nhân sự"]

nhan_vien = []
for so in range(1, 26):
    ho = random.choice(cac_ho)
    ten = random.choice(cac_ten)
    ma_nv = "NV" + str(so).zfill(3)
    email = ten.lower() + str(so) + "@congty.vn"
    mot_nguoi = {
        "Mã NV": ma_nv,
        "Họ tên": ho + " " + ten,
        "Phòng ban": random.choice(cac_phong),
        "Email": email,
        "Ngày công": random.randint(20, 26),
        "Lương cơ bản": random.randint(8, 25) * 1000000,
    }
    nhan_vien.append(mot_nguoi)

bang_luong = pd.DataFrame(nhan_vien)

# Cố tình tạo lỗi để chương trình phát hiện
bang_luong.loc[3, "Email"] = "khanh.congty.vn"            # email thiếu @
bang_luong.loc[6, "Phòng ban"] = None                      # bỏ trống
bang_luong.loc[9, "Ngày công"] = -2                        # số âm
bang_luong.loc[12, "Lương cơ bản"] = None                  # bỏ trống
bang_luong.loc[15, "Mã NV"] = "NV010"                      # trùng mã với NV010
bang_luong.loc[18, "Lương cơ bản"] = -5000000              # số âm
dong_trung = bang_luong.loc[[20]]
bang_luong = pd.concat([bang_luong, dong_trung], ignore_index=True)   # 1 dòng trùng lặp hoàn toàn

bang_luong.to_excel("data/bang_luong_nhan_vien.xlsx", index=False)
print("Đã tạo bảng lương có lỗi: data/bang_luong_nhan_vien.xlsx")
