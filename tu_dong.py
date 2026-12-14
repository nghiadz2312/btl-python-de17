# =====================================================================
# TỰ ĐỘNG HOÁ THEO LỊCH (thư viện schedule)
# ---------------------------------------------------------------------
# Quy trình tự động mỗi lần chạy:
#   1. Crawl dữ liệu sách mới nhất (BeautifulSoup)
#   2. Thống kê + xuất báo cáo Excel + vẽ biểu đồ
#   3. Backup thư mục data, output
#   4. Gửi email báo cáo kèm file Excel và biểu đồ
#
# Cách chạy:
#   python tu_dong.py ngay      -> chạy quy trình 1 lần ngay lập tức
#   python tu_dong.py demo      -> cứ 1 phút chạy 1 lần (để demo khi bảo vệ)
#   python tu_dong.py           -> chạy mỗi ngày lúc 08:00
# Bấm Ctrl + C để dừng.
# =====================================================================
import os
import sys
import time
from datetime import datetime
import schedule

from modules import crawl_bs4
from modules import thong_ke
from modules import backup
from modules import gui_email

FILE_DU_LIEU = "output/du_lieu_sach.xlsx"
FILE_BAO_CAO = "output/bao_cao_sach.xlsx"
FILE_BIEU_DO = "output/bieu_do_sach.png"


def ghi_log(noi_dung):
    """In ra màn hình và ghi vào file output/nhat_ky.txt"""
    dong = "[" + datetime.now().strftime("%d/%m/%Y %H:%M:%S") + "] " + noi_dung
    print(dong)
    f = open("output/nhat_ky.txt", "a", encoding="utf-8")
    f.write(dong + "\n")
    f.close()


def quy_trinh_bao_cao():
    """Chạy lần lượt 4 bước. Trả về True nếu chạy xong hết, False nếu có bước bị lỗi
    (lỗi được ghi vào nhật ký, giao diện dựa vào giá trị trả về để báo cho đúng)."""
    ghi_log("===== BẮT ĐẦU QUY TRÌNH TỰ ĐỘNG =====")
    try:
        # 1. Crawl
        bang_sach = crawl_bs4.crawl_sach(3)
        bang_sach.to_excel(FILE_DU_LIEU, index=False)
        ghi_log("Crawl xong " + str(len(bang_sach)) + " cuốn sách")

        # 2. Thống kê
        thong_ke.xuat_bao_cao_excel(bang_sach, FILE_BAO_CAO)
        thong_ke.ve_bieu_do_sach(bang_sach, FILE_BIEU_DO)
        tong_quan = thong_ke.tong_quan_sach(bang_sach)
        ghi_log("Đã xuất báo cáo Excel và biểu đồ")

        # 3. Backup
        file_zip = backup.tao_backup(["data", "output"])
        so_file_xoa = backup.xoa_backup_cu(5)
        ghi_log("Đã backup: " + file_zip + " (xoá " + str(so_file_xoa) + " bản cũ)")

        # 4. Gửi email. Chưa cấu hình Gmail thì chỉ lưu file .eml
        noi_dung = "Báo cáo tự động ngày " + datetime.now().strftime("%d/%m/%Y %H:%M") + "\n\n"
        for ten_chi_so in tong_quan:
            noi_dung = noi_dung + "- " + ten_chi_so + ": " + str(tong_quan[ten_chi_so]) + "\n"
        noi_dung = noi_dung + "\nChi tiết xem file đính kèm."

        chi_luu_file = False
        if gui_email.da_cau_hinh() == False:
            chi_luu_file = True
        thong_bao = gui_email.gui_email("", "Báo cáo dữ liệu sách tự động", noi_dung,
                                        [FILE_BAO_CAO, FILE_BIEU_DO], chi_luu_file)
        ghi_log(thong_bao)
        ghi_log("===== HOÀN THÀNH =====")
        return True
    except Exception as loi:
        ghi_log("LỖI: " + str(loi))
        return False


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)

    che_do = ""
    if len(sys.argv) > 1:
        che_do = sys.argv[1]

    if che_do == "ngay":
        quy_trinh_bao_cao()
    else:
        if che_do == "demo":
            schedule.every(1).minutes.do(quy_trinh_bao_cao)
            ghi_log("Chế độ demo: cứ 1 phút chạy 1 lần. Bấm Ctrl + C để dừng.")
        else:
            schedule.every().day.at("08:00").do(quy_trinh_bao_cao)
            ghi_log("Đã đặt lịch: chạy mỗi ngày lúc 08:00. Bấm Ctrl + C để dừng.")

        while True:
            schedule.run_pending()       # kiểm tra xem đã đến giờ chạy chưa
            time.sleep(1)
