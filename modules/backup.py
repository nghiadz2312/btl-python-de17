# =====================================================================
# TỰ ĐỘNG BACKUP DỮ LIỆU (thư viện có sẵn: shutil, os)
# ---------------------------------------------------------------------
# Nén thư mục data + output thành 1 file .zip có ghi ngày giờ,
# ví dụ: backup/backup_20261209_083000.zip
# Chỉ giữ lại N bản mới nhất, bản cũ hơn tự xoá để không đầy ổ cứng.
# =====================================================================
import os
import shutil
from datetime import datetime

THU_MUC_BACKUP = "backup"


def tao_backup(cac_thu_muc):
    """Nén các thư mục trong danh sách thành 1 file zip. Trả về đường dẫn file zip."""
    os.makedirs(THU_MUC_BACKUP, exist_ok=True)

    # Gom các thư mục cần backup vào 1 thư mục tạm, rồi nén thư mục tạm đó
    thoi_gian = datetime.now().strftime("%Y%m%d_%H%M%S")
    thu_muc_tam = os.path.join(THU_MUC_BACKUP, "tam_" + thoi_gian)
    os.makedirs(thu_muc_tam)

    for thu_muc in cac_thu_muc:
        if os.path.exists(thu_muc):
            shutil.copytree(thu_muc, os.path.join(thu_muc_tam, thu_muc))

    ten_file_zip = os.path.join(THU_MUC_BACKUP, "backup_" + thoi_gian)
    duong_dan_zip = shutil.make_archive(ten_file_zip, "zip", thu_muc_tam)   # tự thêm đuôi .zip
    shutil.rmtree(thu_muc_tam)                                              # xoá thư mục tạm
    duong_dan_zip = os.path.relpath(duong_dan_zip)     # đường dẫn ngắn: backup/backup_....zip
    return duong_dan_zip


def danh_sach_backup():
    """Liệt kê các file backup, mới nhất đứng đầu."""
    if os.path.exists(THU_MUC_BACKUP) == False:
        return []
    cac_file = []
    for ten in os.listdir(THU_MUC_BACKUP):
        if ten.startswith("backup_") and ten.endswith(".zip"):
            cac_file.append(ten)
    cac_file.sort(reverse=True)
    return cac_file


def xoa_backup_cu(so_ban_giu_lai):
    """Chỉ giữ so_ban_giu_lai bản mới nhất. Trả về số file đã xoá."""
    cac_file = danh_sach_backup()
    so_file_xoa = 0
    for i in range(so_ban_giu_lai, len(cac_file)):
        os.remove(os.path.join(THU_MUC_BACKUP, cac_file[i]))
        so_file_xoa = so_file_xoa + 1
    return so_file_xoa
