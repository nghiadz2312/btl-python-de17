# =====================================================================
# CRAWL DỮ LIỆU + TỰ ĐỘNG THAO TÁC WEB BẰNG Selenium
# ---------------------------------------------------------------------
# Cách hoạt động:
#   1. webdriver.Chrome()      -> mở một trình duyệt Chrome THẬT (có thể chạy ẩn)
#   2. trinh_duyet.get(url)    -> vào trang web, trình duyệt chạy cả JavaScript
#   3. find_element(s)         -> tìm thẻ trên trang
#   4. .click() / .send_keys() -> bấm nút, gõ chữ... giống hệt người dùng
# Ưu điểm: lấy được dữ liệu ở trang dùng JavaScript, đăng nhập, bấm nút, chuyển trang.
# Nhược điểm: chậm hơn và tốn RAM hơn vì phải mở cả trình duyệt.
# =====================================================================
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import pandas as pd

URL_QUOTE_JS = "https://quotes.toscrape.com/js/"       # trang hiện dữ liệu bằng JavaScript
URL_DANG_NHAP = "https://quotes.toscrape.com/login"    # trang đăng nhập (giả lập web nội bộ)

# Đường dẫn Chromium và driver trên máy chủ Linux (Streamlit Cloud)
CHROMIUM_TREN_MAY_CHU = "/usr/bin/chromium"
DRIVER_TREN_MAY_CHU = "/usr/bin/chromedriver"


def tao_trinh_duyet(chay_an):
    """Mở trình duyệt Chrome.
    chay_an = True  -> chạy ẩn (headless), không hiện cửa sổ
    chay_an = False -> hiện cửa sổ Chrome để xem nó tự thao tác (dùng khi demo)"""
    tuy_chon = webdriver.ChromeOptions()
    if chay_an == True:
        tuy_chon.add_argument("--headless=new")
    tuy_chon.add_argument("--window-size=1200,900")

    # Khi chạy trên máy chủ Streamlit Cloud (Linux, không có màn hình):
    # dùng Chromium cài sẵn qua file packages.txt và bắt buộc chạy ẩn
    if os.path.exists(CHROMIUM_TREN_MAY_CHU):
        tuy_chon.binary_location = CHROMIUM_TREN_MAY_CHU
        tuy_chon.add_argument("--headless=new")
        tuy_chon.add_argument("--no-sandbox")
        tuy_chon.add_argument("--disable-dev-shm-usage")
        dich_vu = Service(DRIVER_TREN_MAY_CHU)
        trinh_duyet = webdriver.Chrome(service=dich_vu, options=tuy_chon)
        return trinh_duyet

    # Trên máy cá nhân: Selenium bản 4 trở lên tự tải driver phù hợp với Chrome
    trinh_duyet = webdriver.Chrome(options=tuy_chon)
    return trinh_duyet


def lay_quote_tren_trang(trinh_duyet, so_trang):
    """Lấy tất cả quote đang hiển thị trên trang hiện tại."""
    danh_sach = []
    cac_quote = trinh_duyet.find_elements(By.CSS_SELECTOR, "div.quote")

    for quote in cac_quote:
        noi_dung = quote.find_element(By.CSS_SELECTOR, "span.text").text
        tac_gia = quote.find_element(By.CSS_SELECTOR, "small.author").text

        cac_the_tag = quote.find_elements(By.CSS_SELECTOR, "a.tag")
        cac_tag = []
        for the_tag in cac_the_tag:
            cac_tag.append(the_tag.text)

        mot_quote = {
            "Nội dung": noi_dung,
            "Tác giả": tac_gia,
            "Tags": ", ".join(cac_tag),
            "Trang": so_trang,
        }
        danh_sach.append(mot_quote)

    return danh_sach


def crawl_quote(so_trang_toi_da, chay_an):
    """Crawl quote ở trang dùng JavaScript, tự bấm nút "Next" để sang trang sau."""
    trinh_duyet = tao_trinh_duyet(chay_an)
    tat_ca = []

    try:
        trinh_duyet.get(URL_QUOTE_JS)
        cho = WebDriverWait(trinh_duyet, 10)      # chờ tối đa 10 giây

        for so in range(1, so_trang_toi_da + 1):
            # Chờ đến khi JavaScript vẽ xong các quote lên trang
            cho.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote")))

            quote_trang_nay = lay_quote_tren_trang(trinh_duyet, so)
            for quote in quote_trang_nay:
                tat_ca.append(quote)

            # Tìm nút "Next". Trang cuối không có nút này thì dừng.
            cac_nut_next = trinh_duyet.find_elements(By.CSS_SELECTOR, "li.next a")
            if len(cac_nut_next) == 0:
                break

            quote_cu = trinh_duyet.find_element(By.CSS_SELECTOR, "div.quote")
            cac_nut_next[0].click()                       # TỰ ĐỘNG BẤM NÚT như người dùng
            cho.until(EC.staleness_of(quote_cu))          # chờ trang cũ biến mất, trang mới hiện ra
    finally:
        trinh_duyet.quit()                                # luôn đóng trình duyệt, kể cả khi lỗi

    bang = pd.DataFrame(tat_ca)
    return bang


def dang_nhap_va_crawl(ten_dang_nhap, mat_khau, chay_an):
    """Tự động đăng nhập vào website rồi lấy dữ liệu.
    Minh hoạ cho việc lấy dữ liệu từ website NỘI BỘ (phải đăng nhập mới xem được).
    Trang mẫu chấp nhận mọi tài khoản/mật khẩu không rỗng.
    Trả về (đăng nhập thành công hay không, bảng dữ liệu)."""
    trinh_duyet = tao_trinh_duyet(chay_an)

    try:
        trinh_duyet.get(URL_DANG_NHAP)
        cho = WebDriverWait(trinh_duyet, 10)

        # Gõ tài khoản, mật khẩu vào ô nhập rồi bấm nút Login
        o_ten = cho.until(EC.presence_of_element_located((By.ID, "username")))
        o_ten.send_keys(ten_dang_nhap)
        o_mat_khau = trinh_duyet.find_element(By.ID, "password")
        o_mat_khau.send_keys(mat_khau)
        nut_login = trinh_duyet.find_element(By.CSS_SELECTOR, "input[type='submit']")
        nut_login.click()

        # Đăng nhập thành công thì trang mới xuất hiện link "Logout".
        # Phải CHỜ trang mới tải xong, nếu tìm ngay sau khi bấm sẽ chưa thấy.
        try:
            cho.until(EC.presence_of_element_located((By.LINK_TEXT, "Logout")))
        except TimeoutException:
            # Chờ 10 giây vẫn không thấy Logout -> đăng nhập thất bại
            ket_qua_that_bai = (False, pd.DataFrame())
            return ket_qua_that_bai

        du_lieu = lay_quote_tren_trang(trinh_duyet, 1)
        bang = pd.DataFrame(du_lieu)
        ket_qua_thanh_cong = (True, bang)
        return ket_qua_thanh_cong
    finally:
        trinh_duyet.quit()
