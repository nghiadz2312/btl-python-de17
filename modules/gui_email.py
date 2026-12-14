# =====================================================================
# TỰ ĐỘNG GỬI EMAIL BÁO CÁO (thư viện có sẵn: smtplib + email)
# ---------------------------------------------------------------------
# Cấu hình nằm trong file .env (KHÔNG ghi mật khẩu thẳng vào code):
#   EMAIL_GUI=ban@gmail.com
#   EMAIL_MAT_KHAU=xxxx xxxx xxxx xxxx     <- App Password 16 ký tự của Gmail
#   EMAIL_NHAN=nguoinhan@gmail.com
#   EMAIL_MA_XAC_NHAN=...                  <- chỉ dùng cho bản chạy online (khai báo ở mục Secrets)
# Cách tạo App Password: Tài khoản Google > Bảo mật > Xác minh 2 bước (bật)
#   > Mật khẩu ứng dụng > tạo mới > chép 16 ký tự vào file .env
# =====================================================================
import os
import smtplib
import mimetypes
from datetime import datetime
from email.message import EmailMessage
from dotenv import load_dotenv

MAY_CHU_GMAIL = "smtp.gmail.com"
CONG_SSL = 465


def doc_cau_hinh():
    """Đọc thông tin email từ file .env"""
    load_dotenv(override=True)
    cau_hinh = {
        "email_gui": os.getenv("EMAIL_GUI", ""),
        "mat_khau": os.getenv("EMAIL_MAT_KHAU", ""),
        "email_nhan": os.getenv("EMAIL_NHAN", ""),
        "ma_xac_nhan": os.getenv("EMAIL_MA_XAC_NHAN", ""),
    }
    return cau_hinh


def da_cau_hinh():
    cau_hinh = doc_cau_hinh()
    if cau_hinh["email_gui"] == "" or cau_hinh["mat_khau"] == "":
        return False
    # Vẫn còn chữ mẫu (chưa điền mật khẩu thật) thì coi như chưa cấu hình
    if cau_hinh["mat_khau"] == "DIEN_APP_PASSWORD_VAO_DAY" or "xxxx" in cau_hinh["mat_khau"]:
        return False
    return True


def tao_email(nguoi_gui, nguoi_nhan, tieu_de, noi_dung, cac_file_dinh_kem):
    """Tạo 1 email có nội dung và các file đính kèm."""
    thu = EmailMessage()
    thu["From"] = nguoi_gui
    thu["To"] = nguoi_nhan
    thu["Subject"] = tieu_de
    thu.set_content(noi_dung)

    for duong_dan in cac_file_dinh_kem:
        if os.path.exists(duong_dan) == False:
            continue
        # Đoán loại file (excel, ảnh...) để email hiển thị đúng
        ket_qua_doan = mimetypes.guess_type(duong_dan)     # trả về (loại file, kiểu nén)
        loai_file = ket_qua_doan[0]
        if loai_file is None:
            loai_file = "application/octet-stream"
        loai_chinh = loai_file.split("/")[0]
        loai_phu = loai_file.split("/")[1]

        f = open(duong_dan, "rb")
        du_lieu = f.read()
        f.close()
        thu.add_attachment(du_lieu, maintype=loai_chinh, subtype=loai_phu,
                           filename=os.path.basename(duong_dan))
    return thu


def gui_email(nguoi_nhan, tieu_de, noi_dung, cac_file_dinh_kem, chi_luu_file):
    """
    Gửi email báo cáo.
    chi_luu_file = True : không gửi thật, chỉ lưu email thành file .eml trong thư mục output
                          (dùng để demo khi chưa cấu hình Gmail hoặc mất mạng)
    Trả về chuỗi thông báo kết quả.
    """
    cau_hinh = doc_cau_hinh()
    nguoi_gui = cau_hinh["email_gui"]
    if nguoi_gui == "":
        nguoi_gui = "demo@example.com"
    if nguoi_nhan == "":
        nguoi_nhan = cau_hinh["email_nhan"]
    # Vẫn chưa có người nhận (không khai báo EMAIL_NHAN) thì gửi cho chính mình
    if nguoi_nhan == "":
        nguoi_nhan = nguoi_gui
    # Cho phép gửi nhiều người: "a@gmail.com, b@gmail.com" (gõ dấu ; cũng được)
    nguoi_nhan = nguoi_nhan.replace(";", ",")

    thu = tao_email(nguoi_gui, nguoi_nhan, tieu_de, noi_dung, cac_file_dinh_kem)

    if chi_luu_file == True:
        os.makedirs("output", exist_ok=True)
        ten_file = "output/email_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".eml"
        f = open(ten_file, "wb")
        f.write(thu.as_bytes())
        f.close()
        return "Đã lưu email vào file " + ten_file

    if da_cau_hinh() == False:
        raise ValueError("Chưa cấu hình email trong file .env (EMAIL_GUI, EMAIL_MAT_KHAU)")

    # Kết nối tới máy chủ Gmail bằng SSL, đăng nhập rồi gửi
    may_chu = smtplib.SMTP_SSL(MAY_CHU_GMAIL, CONG_SSL, timeout=30)
    try:
        may_chu.login(cau_hinh["email_gui"], cau_hinh["mat_khau"])
        may_chu.send_message(thu)
    finally:
        may_chu.quit()

    return "Đã gửi email tới " + nguoi_nhan
