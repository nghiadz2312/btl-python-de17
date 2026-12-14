# =====================================================================
# GIAO DIỆN CHƯƠNG TRÌNH (Streamlit)
# Chạy:  streamlit run app.py   -> trình duyệt tự mở trang http://localhost:8501
# ---------------------------------------------------------------------
# Streamlit: viết giao diện web bằng Python thuần, không cần HTML/CSS.
#   st.title(), st.button(), st.dataframe()... mỗi hàm vẽ ra 1 thành phần.
#   Mỗi lần người dùng bấm nút, Streamlit chạy lại file này từ trên xuống.
# =====================================================================
import os
import time
import pandas as pd
import altair as alt
import streamlit as st

from modules import crawl_bs4
from modules import crawl_selenium
from modules import thong_ke
from modules import so_khop
from modules import kiem_tra_excel
from modules import gui_email
from modules import backup
import tu_dong

FILE_SACH = "output/du_lieu_sach.xlsx"
FILE_QUOTE = "output/du_lieu_quote.xlsx"
FILE_BAO_CAO_SACH = "output/bao_cao_sach.xlsx"
FILE_BIEU_DO_SACH = "output/bieu_do_sach.png"
FILE_KET_QUA_SO_KHOP = "output/ket_qua_so_khop.xlsx"
MAU_COT = "#257de0"

# Trên máy chủ Streamlit Cloud có sẵn Chromium; máy chủ không có màn hình nên không hiện được cửa sổ Chrome
DANG_CHAY_TREN_MAY_CHU = os.path.exists(crawl_selenium.CHROMIUM_TREN_MAY_CHU)

# Máy chủ Streamlit Cloud dùng giờ quốc tế (UTC, chậm hơn Việt Nam 7 tiếng):
# đặt lại múi giờ Việt Nam để ngày giờ trong nhật ký, tên file backup, tiêu đề email cho đúng.
# (time.tzset chỉ có trên Linux/macOS, Windows không có nên bỏ qua)
if os.name != "nt":
    os.environ["TZ"] = "Asia/Ho_Chi_Minh"
    time.tzset()

os.makedirs("data", exist_ok=True)
os.makedirs("output", exist_ok=True)

st.set_page_config(page_title="BTL Python - Đề 17: Automation", page_icon="⚙️", layout="wide")


# ---------------------------------------------------------------------
# CÁC HÀM DÙNG CHUNG
# ---------------------------------------------------------------------
def bieu_do_cot(bang, cot_nhan, cot_gia_tri, nam_ngang):
    """Vẽ biểu đồ cột (dùng thư viện Altair có sẵn trong Streamlit).
    Rê chuột lên cột sẽ hiện giá trị (tooltip). sort=None: giữ nguyên thứ tự trong bảng."""
    # Trục số: chỉ hiện số nguyên (tickMinStep=1), có dấu phân cách hàng nghìn (",d")
    dinh_dang_truc_so = alt.Axis(format=",d", tickMinStep=1)

    if nam_ngang == True:
        truc_nhan = alt.Y(cot_nhan + ":N", sort=None, title=None)
        truc_so = alt.X(cot_gia_tri + ":Q", title=cot_gia_tri, axis=dinh_dang_truc_so)
        cac_cot = alt.Chart(bang).mark_bar(color=MAU_COT, cornerRadiusEnd=4, size=14)
    else:
        truc_nhan = alt.X(cot_nhan + ":N", sort=None, title=cot_nhan, axis=alt.Axis(labelAngle=0))
        truc_so = alt.Y(cot_gia_tri + ":Q", title=cot_gia_tri, axis=dinh_dang_truc_so)
        cac_cot = alt.Chart(bang).mark_bar(color=MAU_COT, cornerRadiusEnd=4, size=36)

    if nam_ngang == True:
        cac_cot = cac_cot.encode(y=truc_nhan, x=truc_so, tooltip=[cot_nhan, cot_gia_tri])
    else:
        cac_cot = cac_cot.encode(x=truc_nhan, y=truc_so, tooltip=[cot_nhan, cot_gia_tri])

    st.altair_chart(cac_cot, width="stretch")


def doc_file_neu_co(duong_dan):
    """Đọc file Excel nếu đã có, chưa có thì trả về None."""
    if os.path.exists(duong_dan):
        return pd.read_excel(duong_dan)
    return None


def nut_tai_file(duong_dan, nhan):
    """Hiện nút cho người dùng tải file về máy."""
    if os.path.exists(duong_dan):
        f = open(duong_dan, "rb")
        du_lieu = f.read()
        f.close()
        st.download_button(nhan, du_lieu, file_name=os.path.basename(duong_dan))


def gan_bieu_tuong_trang_thai(bang):
    """Thêm biểu tượng vào cột Trạng thái để không phải nhìn màu mới hiểu."""
    bang = bang.copy()
    cac_trang_thai_moi = []
    for trang_thai in bang["Trạng thái"]:
        if trang_thai == "Khớp":
            cac_trang_thai_moi.append("✅ Khớp")
        elif trang_thai == "Lệch số liệu":
            cac_trang_thai_moi.append("⚠️ Lệch số liệu")
        else:
            cac_trang_thai_moi.append("❌ " + trang_thai)
    bang["Trạng thái"] = cac_trang_thai_moi
    return bang


# ---------------------------------------------------------------------
# MENU BÊN TRÁI
# ---------------------------------------------------------------------
st.sidebar.title("Automation với Python")
st.sidebar.caption("BTL học phần Python - Đề tài 17")
trang = st.sidebar.radio("Chức năng", [
    "🏠 Giới thiệu",
    "🌐 Crawl dữ liệu web",
    "📊 Thống kê dữ liệu",
    "🔍 So khớp báo cáo",
    "🧾 Kiểm tra file Excel",
    "📧 Gửi email báo cáo",
    "💾 Backup & Tự động hoá",
])


# =====================================================================
# TRANG 1: GIỚI THIỆU
# =====================================================================
if trang == "🏠 Giới thiệu":
    st.title("Tự động hoá công việc với Python")
    st.write("Chương trình minh hoạ 2 thư viện automation **requests + BeautifulSoup** "
             "và **Selenium**, kết hợp pandas để xử lý số liệu, smtplib để gửi email, "
             "schedule để chạy tự động theo lịch.")

    cac_cot = st.columns(2)
    cot1 = cac_cot[0]
    cot2 = cac_cot[1]
    with cot1:
        st.subheader("requests + BeautifulSoup")
        st.write("- Tải mã HTML của trang về rồi tìm thẻ để lấy dữ liệu")
        st.write("- **Nhanh, nhẹ**, không cần trình duyệt")
        st.write("- **Không chạy JavaScript**")
    with cot2:
        st.subheader("Selenium")
        st.write("- Điều khiển một trình duyệt Chrome thật")
        st.write("- Bấm nút, gõ chữ, đăng nhập như người dùng")
        st.write("- **Chạy được JavaScript** nhưng **chậm hơn**")

    st.subheader("Các chức năng")
    bang_chuc_nang = pd.DataFrame([
        {"Chức năng": "Crawl dữ liệu web", "Yêu cầu đề": "Truy xuất dữ liệu tự động từ website (bên ngoài + nội bộ)", "Thư viện": "BeautifulSoup, Selenium"},
        {"Chức năng": "Thống kê dữ liệu", "Yêu cầu đề": "Xử lý số liệu, thống kê", "Thư viện": "pandas, matplotlib"},
        {"Chức năng": "So khớp báo cáo", "Yêu cầu đề": "So khớp dữ liệu giữa nhiều báo cáo", "Thư viện": "pandas"},
        {"Chức năng": "Kiểm tra file Excel", "Yêu cầu đề": "Phân tích, kiểm tra dữ liệu nội bộ từ Excel", "Thư viện": "pandas, openpyxl"},
        {"Chức năng": "Gửi email báo cáo", "Yêu cầu đề": "Tự động gửi email báo cáo", "Thư viện": "smtplib, email"},
        {"Chức năng": "Backup & Tự động hoá", "Yêu cầu đề": "Tự động backup dữ liệu, chạy theo lịch", "Thư viện": "shutil, schedule"},
    ])
    st.dataframe(bang_chuc_nang, hide_index=True, width="stretch")


# =====================================================================
# TRANG 2: CRAWL DỮ LIỆU
# =====================================================================
elif trang == "🌐 Crawl dữ liệu web":
    st.title("Crawl dữ liệu web")
    cac_tab = st.tabs(["📚 Sách (BeautifulSoup)", "💬 Quote JS (Selenium)",
                       "🔐 Web cần đăng nhập (Selenium)", "⚖️ So sánh 2 thư viện"])
    tab1 = cac_tab[0]
    tab2 = cac_tab[1]
    tab3 = cac_tab[2]
    tab4 = cac_tab[3]

    # ----- Tab 1: BeautifulSoup -----
    with tab1:
        st.write("Nguồn dữ liệu: **books.toscrape.com**")
        so_trang = st.number_input("Số trang cần lấy (20 cuốn/trang)", min_value=1, max_value=50, value=3)
        if st.button("Bắt đầu crawl", key="nut_bs4", type="primary"):
            with st.spinner("Đang tải dữ liệu..."):
                bat_dau = time.time()
                bang_sach = crawl_bs4.crawl_sach(so_trang)
                thoi_gian = time.time() - bat_dau
            bang_sach.to_excel(FILE_SACH, index=False)
            st.success("Lấy được " + str(len(bang_sach)) + " cuốn sách trong "
                       + str(round(thoi_gian, 1)) + " giây. Đã lưu vào " + FILE_SACH)

        bang_sach = doc_file_neu_co(FILE_SACH)
        if bang_sach is not None:
            cau_hinh_cot = {"Link": st.column_config.LinkColumn("Link")}    # cột Link bấm được
            st.dataframe(bang_sach, hide_index=True, width="stretch", column_config=cau_hinh_cot)
            nut_tai_file(FILE_SACH, "⬇️ Tải file Excel")

    # ----- Tab 2: Selenium -----
    with tab2:
        st.write("Nguồn dữ liệu: **quotes.toscrape.com/js**")
        so_trang_quote = st.number_input("Số trang cần lấy (10 quote/trang)", min_value=1, max_value=10, value=3)
        hien_chrome = False
        if DANG_CHAY_TREN_MAY_CHU == False:
            hien_chrome = st.checkbox("Hiện cửa sổ Chrome", value=False, key="hien_chrome_quote")
        if st.button("Bắt đầu crawl", key="nut_selenium", type="primary"):
            with st.spinner("Đang mở Chrome và lấy dữ liệu..."):
                bat_dau = time.time()
                bang_quote = crawl_selenium.crawl_quote(so_trang_quote, hien_chrome == False)
                thoi_gian = time.time() - bat_dau
            bang_quote.to_excel(FILE_QUOTE, index=False)
            st.success("Lấy được " + str(len(bang_quote)) + " quote trong "
                       + str(round(thoi_gian, 1)) + " giây. Đã lưu vào " + FILE_QUOTE)

        bang_quote = doc_file_neu_co(FILE_QUOTE)
        if bang_quote is not None:
            st.dataframe(bang_quote, hide_index=True, width="stretch")
            nut_tai_file(FILE_QUOTE, "⬇️ Tải file Excel")

    # ----- Tab 3: Đăng nhập -----
    with tab3:
        TRANG_TU_NHAP = "Trang khác (tự nhập)"
        cac_lua_chon = []
        for ten in crawl_selenium.CAC_TRANG_DANG_NHAP:
            cac_lua_chon.append(ten)
        cac_lua_chon.append(TRANG_TU_NHAP)
        ten_trang = st.selectbox("Trang web", cac_lua_chon)

        if ten_trang == TRANG_TU_NHAP:
            # Người dùng tự nhập địa chỉ trang và CSS selector của các ô, nút
            cau_hinh = {}
            cau_hinh["url"] = st.text_input("Địa chỉ trang đăng nhập", placeholder="https://...")
            cac_cot = st.columns(2)
            cot1 = cac_cot[0]
            cot2 = cac_cot[1]
            cau_hinh["o_tai_khoan"] = cot1.text_input("Ô tài khoản (CSS selector)", value="#username")
            cau_hinh["o_mat_khau"] = cot2.text_input("Ô mật khẩu (CSS selector)", value="#password")
            cau_hinh["nut_dang_nhap"] = cot1.text_input("Nút đăng nhập (CSS selector)", value="button[type='submit']")
            cau_hinh["dau_hieu_thanh_cong"] = cot2.text_input("Dấu hiệu đăng nhập thành công (CSS selector)", value="a[href*='logout']")
            cau_hinh["du_lieu"] = st.text_input("Dữ liệu cần lấy (CSS selector)", value="h1, h2, h3")
        else:
            cau_hinh = crawl_selenium.CAC_TRANG_DANG_NHAP[ten_trang]
            st.write("Địa chỉ: **" + cau_hinh["url"] + "** · Tài khoản thử: " + cau_hinh["tai_khoan_thu"])

        ten_dang_nhap = st.text_input("Tài khoản")
        mat_khau = st.text_input("Mật khẩu", type="password")
        hien_chrome_dn = False
        if DANG_CHAY_TREN_MAY_CHU == False:
            hien_chrome_dn = st.checkbox("Hiện cửa sổ Chrome", value=False, key="hien_chrome_dn")

        if st.button("Đăng nhập và lấy dữ liệu", type="primary", key="nut_dang_nhap"):
            if ten_dang_nhap == "" or mat_khau == "":
                st.warning("Vui lòng nhập tài khoản và mật khẩu")
            elif cau_hinh["url"].startswith("http://") == False and cau_hinh["url"].startswith("https://") == False:
                st.warning("Địa chỉ trang phải bắt đầu bằng http:// hoặc https://")
            else:
                with st.spinner("Đang đăng nhập..."):
                    ket_qua = crawl_selenium.dang_nhap_va_lay_du_lieu(cau_hinh, ten_dang_nhap, mat_khau, hien_chrome_dn == False)
                thanh_cong = ket_qua[0]
                bang_du_lieu = ket_qua[1]
                thong_bao = ket_qua[2]
                if thanh_cong == True:
                    st.success(thong_bao)
                    if len(bang_du_lieu) > 0:
                        st.dataframe(bang_du_lieu, hide_index=True, width="stretch")
                else:
                    st.error(thong_bao)

    # ----- Tab 4: So sánh -----
    with tab4:
        st.write("Nguồn dữ liệu: **quotes.toscrape.com/js**")
        if st.button("Chạy so sánh", type="primary"):
            with st.spinner("BeautifulSoup đang chạy..."):
                bat_dau = time.time()
                bang_bs4 = crawl_bs4.crawl_quote_bs4(crawl_selenium.URL_QUOTE_JS)
                thoi_gian_bs4 = time.time() - bat_dau
            with st.spinner("Selenium đang chạy..."):
                bat_dau = time.time()
                bang_se = crawl_selenium.crawl_quote(1, True)
                thoi_gian_se = time.time() - bat_dau

            cac_cot = st.columns(2)
            cot1 = cac_cot[0]
            cot2 = cac_cot[1]
            with cot1:
                st.subheader("BeautifulSoup")
                st.metric("Số quote lấy được", len(bang_bs4))
                st.metric("Thời gian (giây)", round(thoi_gian_bs4, 2))
            with cot2:
                st.subheader("Selenium")
                st.metric("Số quote lấy được", len(bang_se))
                st.metric("Thời gian (giây)", round(thoi_gian_se, 2))

        st.subheader("Bảng so sánh")
        bang_so_sanh = pd.DataFrame([
            {"Tiêu chí": "Cách hoạt động", "requests + BeautifulSoup": "Tải HTML về rồi phân tích", "Selenium": "Điều khiển trình duyệt thật"},
            {"Tiêu chí": "Chạy JavaScript", "requests + BeautifulSoup": "Không", "Selenium": "Có"},
            {"Tiêu chí": "Tốc độ", "requests + BeautifulSoup": "Rất nhanh", "Selenium": "Chậm hơn (phải mở Chrome)"},
            {"Tiêu chí": "Tài nguyên máy", "requests + BeautifulSoup": "Ít", "Selenium": "Nhiều (RAM, CPU)"},
            {"Tiêu chí": "Bấm nút, điền form, đăng nhập", "requests + BeautifulSoup": "Khó (phải tự gửi request)", "Selenium": "Dễ (click, send_keys)"},
            {"Tiêu chí": "Cài đặt", "requests + BeautifulSoup": "pip install là xong", "Selenium": "Cần có trình duyệt (driver tự tải)"},
            {"Tiêu chí": "Nên dùng khi", "requests + BeautifulSoup": "Trang tĩnh, cần lấy nhiều dữ liệu nhanh", "Selenium": "Trang dùng JavaScript, cần thao tác như người dùng"},
        ])
        st.dataframe(bang_so_sanh, hide_index=True, width="stretch")


# =====================================================================
# TRANG 3: THỐNG KÊ
# =====================================================================
elif trang == "📊 Thống kê dữ liệu":
    st.title("Thống kê dữ liệu đã crawl")
    bang_sach = doc_file_neu_co(FILE_SACH)

    if bang_sach is None:
        st.info("Chưa có dữ liệu sách.")
    else:
        st.subheader("📚 Dữ liệu sách")
        tong_quan = thong_ke.tong_quan_sach(bang_sach)
        cac_cot = st.columns(len(tong_quan))
        vi_tri = 0
        for ten_chi_so in tong_quan:
            cac_cot[vi_tri].metric(ten_chi_so, tong_quan[ten_chi_so])
            vi_tri = vi_tri + 1

        cac_cot = st.columns(2)
        cot1 = cac_cot[0]
        cot2 = cac_cot[1]
        with cot1:
            st.write("**Số sách theo số sao**")
            theo_sao = thong_ke.thong_ke_theo_sao(bang_sach)
            theo_sao["Số sao"] = theo_sao["Số sao"].astype(str) + " sao"
            bieu_do_cot(theo_sao, "Số sao", "Số sách", False)
        with cot2:
            st.write("**Số sách theo khoảng giá**")
            theo_gia = thong_ke.thong_ke_theo_khoang_gia(bang_sach)
            theo_gia["Khoảng giá"] = theo_gia["Khoảng giá"].astype(str)
            bieu_do_cot(theo_gia, "Khoảng giá", "Số sách", False)

        st.write("**Top 10 sách đắt nhất**")
        st.dataframe(thong_ke.top_sach_dat_nhat(bang_sach, 10), hide_index=True, width="stretch")

        if st.button("📄 Xuất báo cáo Excel + biểu đồ"):
            thong_ke.xuat_bao_cao_excel(bang_sach, FILE_BAO_CAO_SACH)
            thong_ke.ve_bieu_do_sach(bang_sach, FILE_BIEU_DO_SACH)
            st.success("Đã xuất " + FILE_BAO_CAO_SACH + " và " + FILE_BIEU_DO_SACH)
        nut_tai_file(FILE_BAO_CAO_SACH, "⬇️ Tải báo cáo Excel")

    bang_quote = doc_file_neu_co(FILE_QUOTE)
    if bang_quote is not None:
        st.divider()
        st.subheader("💬 Dữ liệu quote")
        bang_quote["Tags"] = bang_quote["Tags"].fillna("")
        cac_cot = st.columns(2)
        cot1 = cac_cot[0]
        cot2 = cac_cot[1]
        with cot1:
            st.write("**Tác giả có nhiều quote nhất**")
            bieu_do_cot(thong_ke.top_tac_gia(bang_quote, 8), "Tác giả", "Số quote", True)
        with cot2:
            st.write("**Tag xuất hiện nhiều nhất**")
            bieu_do_cot(thong_ke.dem_tag(bang_quote).head(8), "Tag", "Số lần", True)


# =====================================================================
# TRANG 4: SO KHỚP BÁO CÁO
# =====================================================================
elif trang == "🔍 So khớp báo cáo":
    st.title("So khớp dữ liệu giữa nhiều báo cáo")

    nguon = st.radio("Nguồn dữ liệu", ["Dùng 3 báo cáo mẫu (Bán hàng, Kế toán, Kho)", "Tải file Excel lên"])
    cac_bang = []
    cac_ten = []

    if nguon == "Tải file Excel lên":
        nut_tai_file("data/bao_cao_ban_hang.xlsx", "⬇️ Tải file mẫu")
        cac_file = st.file_uploader("Chọn từ 2 file Excel trở lên", type=["xlsx"], accept_multiple_files=True)
        for file in cac_file:
            ten = file.name.replace(".xlsx", "")
            # Cùng 1 file chọn 2 lần thì chỉ lấy 1 lần
            if ten in cac_ten:
                st.warning("File " + file.name + " bị chọn 2 lần, chỉ lấy 1 lần")
                continue
            # File hỏng hoặc không phải Excel thật thì báo lỗi và bỏ qua file đó
            try:
                bang = pd.read_excel(file)
            except Exception:
                st.error("Không đọc được file " + file.name)
                continue
            if len(bang) == 0:
                st.error("File " + file.name + " không có dữ liệu")
                continue
            if kiem_tra_excel.thieu_dong_tieu_de(bang) == True:
                st.error("File " + file.name + ": dòng đầu tiên phải là tên cột")
                continue
            cac_bang.append(bang)
            cac_ten.append(ten)
    else:
        if os.path.exists("data/bao_cao_ban_hang.xlsx") == False:
            st.warning("Chưa có dữ liệu mẫu.")
        else:
            cac_bang.append(pd.read_excel("data/bao_cao_ban_hang.xlsx"))
            cac_bang.append(pd.read_excel("data/bao_cao_ke_toan.xlsx"))
            cac_bang.append(pd.read_excel("data/bao_cao_kho.xlsx"))
            cac_ten = ["Bán hàng", "Kế toán", "Kho"]

    # Cột khoá: cột mà báo cáo nào cũng có. Cột giá trị: phải là cột số ở mọi báo cáo
    cot_chung = []
    cot_so_chung = []
    if len(cac_bang) >= 2:
        cot_chung = so_khop.tim_cot_chung(cac_bang)
        cot_so_chung = so_khop.tim_cot_so_chung(cac_bang, cot_chung)
        if len(cot_chung) == 0:
            st.error("Các file không có cột nào cùng tên, không so khớp được")
        elif len(cot_so_chung) == 0:
            st.error("Các file không có cột số nào cùng tên để so sánh")
    elif nguon == "Tải file Excel lên" and len(cac_bang) == 1:
        st.info("Cần ít nhất 2 file để so khớp.")

    if len(cot_chung) > 0 and len(cot_so_chung) > 0:
        cac_cot = st.columns(2)
        cot1 = cac_cot[0]
        cot2 = cac_cot[1]
        cot_khoa = cot1.selectbox("Cột khoá", cot_chung, index=0)
        vi_tri_mac_dinh = len(cot_so_chung) - 1
        cot_gia_tri = cot2.selectbox("Cột giá trị cần so sánh", cot_so_chung, index=vi_tri_mac_dinh)

        # Ghi lại đầu vào hiện tại (tên các file + 2 cột đã chọn).
        # Đổi file hoặc đổi cột thì kết quả so khớp cũ không còn đúng nên không hiện nữa.
        dau_vao = ", ".join(cac_ten) + " | " + str(cot_khoa) + " | " + str(cot_gia_tri)

        with st.expander("Xem dữ liệu các báo cáo"):
            cac_tab = st.tabs(cac_ten)
            for i in range(len(cac_bang)):
                cac_tab[i].dataframe(cac_bang[i], hide_index=True, width="stretch")

        if st.button("🔍 So khớp", type="primary"):
            if cot_khoa == cot_gia_tri:
                st.error("Cột khoá và cột giá trị phải khác nhau")
            else:
                cac_bang_hop_le = []
                for i in range(len(cac_bang)):
                    bang = cac_bang[i]
                    # Dòng để trống cột khoá thì không biết ghép với dòng nào: báo và bỏ qua
                    so_dong_trong = bang[cot_khoa].isna().sum()
                    if so_dong_trong > 0:
                        st.warning("Báo cáo " + cac_ten[i] + " có " + str(so_dong_trong) + " dòng trống cột " + str(cot_khoa) + ", đã bỏ qua")
                        bang = bang[bang[cot_khoa].notna()]
                    # Cảnh báo nếu báo cáo có mã bị trùng
                    bi_trung = so_khop.tim_ma_trung(bang, cot_khoa)
                    if len(bi_trung) > 0:
                        st.warning("Báo cáo " + cac_ten[i] + " có " + str(len(bi_trung)) + " dòng trùng mã, kết quả có thể bị lặp")
                    cac_bang_hop_le.append(bang)

                ket_qua = so_khop.so_khop_nhieu_bao_cao(cac_bang_hop_le, cac_ten, cot_khoa, cot_gia_tri)
                so_khop.xuat_ket_qua_so_khop(ket_qua, FILE_KET_QUA_SO_KHOP)
                st.session_state["ket_qua_so_khop"] = ket_qua
                st.session_state["dau_vao_so_khop"] = dau_vao

        co_ket_qua = False
        if "ket_qua_so_khop" in st.session_state:
            if st.session_state["dau_vao_so_khop"] == dau_vao:
                co_ket_qua = True

        if co_ket_qua == True:
            ket_qua = st.session_state["ket_qua_so_khop"]
            tom_tat = so_khop.tom_tat_so_khop(ket_qua)
            cac_cot = st.columns(len(tom_tat) + 1)
            cac_cot[0].metric("Tổng số dòng", len(ket_qua))
            for i in range(len(tom_tat)):
                cac_cot[i + 1].metric(tom_tat.loc[i, "Trạng thái"], int(tom_tat.loc[i, "Số dòng"]))

            chi_xem_loi = st.checkbox("Chỉ xem dòng có vấn đề", value=True)
            bang_hien = ket_qua
            if chi_xem_loi == True:
                bang_hien = ket_qua[ket_qua["Trạng thái"] != "Khớp"]
            # Hiện số có dấu phân cách hàng nghìn: 7800000 -> 7,800,000
            cau_hinh_cot = {}
            for ten in cac_ten:
                cau_hinh_cot[ten] = st.column_config.NumberColumn(ten, format="localized")
            st.dataframe(gan_bieu_tuong_trang_thai(bang_hien), hide_index=True, width="stretch",
                         column_config=cau_hinh_cot)
            nut_tai_file(FILE_KET_QUA_SO_KHOP, "⬇️ Tải kết quả so khớp (Excel)")


# =====================================================================
# TRANG 5: KIỂM TRA FILE EXCEL
# =====================================================================
elif trang == "🧾 Kiểm tra file Excel":
    st.title("Phân tích, kiểm tra dữ liệu từ file Excel")

    nguon = st.radio("Nguồn dữ liệu", ["Dùng bảng lương mẫu", "Tải file Excel lên"])
    bang = None
    if nguon == "Tải file Excel lên":
        file = st.file_uploader("Chọn file Excel", type=["xlsx"])
        if file is not None:
            # File hỏng hoặc không phải Excel thật thì báo lỗi
            try:
                bang = kiem_tra_excel.doc_excel(file)
            except Exception:
                st.error("Không đọc được file " + file.name)
            if bang is not None:
                if len(bang) == 0:
                    st.error("File " + file.name + " không có dữ liệu")
                    bang = None
                elif kiem_tra_excel.thieu_dong_tieu_de(bang) == True:
                    st.error("File " + file.name + ": dòng đầu tiên phải là tên cột")
                    bang = None
    else:
        if os.path.exists("data/bang_luong_nhan_vien.xlsx"):
            bang = kiem_tra_excel.doc_excel("data/bang_luong_nhan_vien.xlsx")
        else:
            st.warning("Chưa có dữ liệu mẫu.")

    if bang is not None:
        cac_cot = st.columns(3)
        cot1 = cac_cot[0]
        cot2 = cac_cot[1]
        cot3 = cac_cot[2]
        cot1.metric("Số dòng", len(bang))
        cot2.metric("Số cột", len(bang.columns))
        cot_khoa = cot3.selectbox("Cột mã (không được trùng)", list(bang.columns))

        bang_loi = kiem_tra_excel.kiem_tra_loi(bang, cot_khoa)
        if len(bang_loi) == 0:
            st.success("✅ Không phát hiện lỗi nào")
        else:
            st.error("❌ Phát hiện " + str(len(bang_loi)) + " lỗi")
            st.dataframe(bang_loi, hide_index=True, width="stretch")

        with st.expander("Dữ liệu gốc"):
            st.dataframe(bang, width="stretch")

        st.subheader("Thông tin các cột")
        st.dataframe(kiem_tra_excel.thong_tin_chung(bang), hide_index=True, width="stretch")

        bang_mo_ta = kiem_tra_excel.thong_ke_cot_so(bang)
        if len(bang_mo_ta) > 0:
            st.subheader("Thống kê các cột số")
            st.dataframe(bang_mo_ta, width="stretch")

            st.subheader("Thống kê theo nhóm")
            cac_cot_so = list(bang.select_dtypes(include="number").columns)
            cac_cot_chu = list(bang.select_dtypes(exclude="number").columns)
            if len(cac_cot_chu) > 0:
                cac_cot = st.columns(2)
                cot1 = cac_cot[0]
                cot2 = cac_cot[1]
                # Mặc định chọn cột thứ 3 (Phòng ban trong bảng lương mẫu) nếu có
                vi_tri_nhom = 0
                if len(cac_cot_chu) >= 3:
                    vi_tri_nhom = 2
                cot_nhom = cot1.selectbox("Nhóm theo cột", cac_cot_chu, index=vi_tri_nhom)
                cot_so = cot2.selectbox("Cột số", cac_cot_so, index=len(cac_cot_so) - 1)
                bang_nhom = kiem_tra_excel.thong_ke_theo_nhom(bang, cot_nhom, cot_so)
                cau_hinh_cot = {
                    "Tổng": st.column_config.NumberColumn("Tổng", format="localized"),
                    "Trung bình": st.column_config.NumberColumn("Trung bình", format="localized"),
                }
                st.dataframe(bang_nhom, hide_index=True, width="stretch", column_config=cau_hinh_cot)
                bieu_do_cot(bang_nhom, cot_nhom, "Tổng", False)


# =====================================================================
# TRANG 6: GỬI EMAIL
# =====================================================================
elif trang == "📧 Gửi email báo cáo":
    st.title("Gửi email báo cáo")

    cau_hinh = gui_email.doc_cau_hinh()
    if gui_email.da_cau_hinh() == True:
        st.success("Tài khoản gửi: " + cau_hinh["email_gui"])
    else:
        st.warning("Chưa cấu hình Gmail, email chỉ được lưu thành file .eml.")

    nguoi_nhan = st.text_input("Người nhận (nhiều người thì cách nhau bằng dấu phẩy)", value=cau_hinh["email_nhan"])
    tieu_de = st.text_input("Tiêu đề", value="Báo cáo dữ liệu ngày " + time.strftime("%d/%m/%Y"))

    noi_dung_mac_dinh = "Kính gửi anh/chị,\n\nEm gửi báo cáo dữ liệu trong file đính kèm.\n"
    bang_sach = doc_file_neu_co(FILE_SACH)
    if bang_sach is not None:
        tong_quan = thong_ke.tong_quan_sach(bang_sach)
        noi_dung_mac_dinh = noi_dung_mac_dinh + "\nTóm tắt:\n"
        for ten_chi_so in tong_quan:
            noi_dung_mac_dinh = noi_dung_mac_dinh + "- " + ten_chi_so + ": " + str(tong_quan[ten_chi_so]) + "\n"
    noi_dung_mac_dinh = noi_dung_mac_dinh + "\nTrân trọng."
    noi_dung = st.text_area("Nội dung", value=noi_dung_mac_dinh, height=220)

    cac_file_co_san = []
    for ten in sorted(os.listdir("output")):
        if ten.endswith(".xlsx") or ten.endswith(".png"):
            cac_file_co_san.append(ten)
    cac_file_chon = st.multiselect("File đính kèm (trong thư mục output)", cac_file_co_san)
    chi_luu_file = st.checkbox("Chỉ lưu file .eml (không gửi thật)", value=gui_email.da_cau_hinh() == False)

    # Bản chạy online có đặt mã xác nhận: phải nhập đúng mã mới gửi thật được,
    # để người lạ có link không dùng app gửi email bằng tài khoản Gmail của mình
    ma_dung = cau_hinh["ma_xac_nhan"]
    ma_nhap = ""
    if ma_dung != "" and chi_luu_file == False:
        ma_nhap = st.text_input("Mã xác nhận gửi email", type="password")

    if st.button("📨 Gửi email", type="primary"):
        if nguoi_nhan == "" and chi_luu_file == False:
            st.warning("Vui lòng nhập người nhận")
        elif ma_dung != "" and chi_luu_file == False and ma_nhap != ma_dung:
            st.error("Mã xác nhận không đúng")
        else:
            cac_duong_dan = []
            for ten in cac_file_chon:
                cac_duong_dan.append(os.path.join("output", ten))
            try:
                with st.spinner("Đang gửi..."):
                    thong_bao = gui_email.gui_email(nguoi_nhan, tieu_de, noi_dung, cac_duong_dan, chi_luu_file)
                st.success(thong_bao)
            except Exception as loi:
                st.error("Gửi thất bại: " + str(loi))


# =====================================================================
# TRANG 7: BACKUP & TỰ ĐỘNG HOÁ
# =====================================================================
elif trang == "💾 Backup & Tự động hoá":
    st.title("Backup dữ liệu & Tự động hoá")

    st.subheader("💾 Backup")
    cac_cot = st.columns(2)
    cot1 = cac_cot[0]
    cot2 = cac_cot[1]
    if cot1.button("Tạo bản backup ngay"):
        duong_dan_zip = backup.tao_backup(["data", "output"])
        st.success("Đã tạo: " + duong_dan_zip)
    so_ban_giu = cot2.number_input("Số bản giữ lại", min_value=1, max_value=50, value=5)
    if cot2.button("Xoá bản cũ"):
        so_file_xoa = backup.xoa_backup_cu(so_ban_giu)
        st.success("Đã xoá " + str(so_file_xoa) + " bản cũ")

    cac_ban = backup.danh_sach_backup()
    if len(cac_ban) > 0:
        danh_sach = []
        for ten in cac_ban:
            kich_thuoc = os.path.getsize(os.path.join("backup", ten))
            danh_sach.append({"File backup": ten, "Dung lượng (KB)": round(kich_thuoc / 1024, 1)})
        st.dataframe(pd.DataFrame(danh_sach), hide_index=True, width="stretch")

    st.divider()
    st.subheader("⚙️ Quy trình tự động")
    st.write("Crawl sách → Thống kê, xuất Excel và biểu đồ → Backup → Gửi email báo cáo")
    if st.button("▶️ Chạy toàn bộ quy trình ngay", type="primary"):
        with st.spinner("Đang chạy..."):
            thanh_cong = tu_dong.quy_trinh_bao_cao()
        if thanh_cong == True:
            st.success("Đã chạy xong, xem nhật ký bên dưới")
        else:
            st.error("Quy trình bị lỗi, xem nhật ký bên dưới")

    if os.path.exists("output/nhat_ky.txt"):
        st.write("**Nhật ký chạy (20 dòng gần nhất)**")
        f = open("output/nhat_ky.txt", "r", encoding="utf-8")
        cac_dong = f.readlines()
        f.close()
        # Lấy 20 dòng cuối cùng
        vi_tri_bat_dau = len(cac_dong) - 20
        if vi_tri_bat_dau < 0:
            vi_tri_bat_dau = 0
        nhat_ky = ""
        for i in range(vi_tri_bat_dau, len(cac_dong)):
            nhat_ky = nhat_ky + cac_dong[i]
        st.code(nhat_ky, language="text")
