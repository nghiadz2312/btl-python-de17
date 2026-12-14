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
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import pandas as pd

URL_QUOTE_JS = "https://quotes.toscrape.com/js/"       # trang hiện dữ liệu bằng JavaScript

# Các trang đăng nhập có sẵn để thử (giả lập website nội bộ).
# Mỗi trang cần biết: địa chỉ, cách tìm ô tài khoản, ô mật khẩu, nút đăng nhập,
# dấu hiệu đăng nhập thành công và phần dữ liệu cần lấy. Tất cả viết bằng CSS selector:
#   "#username"            -> thẻ có id="username"
#   "button[type='submit']" -> thẻ button có thuộc tính type="submit"
#   "div.quote span.text"  -> thẻ span class="text" nằm trong thẻ div class="quote"
CAC_TRANG_DANG_NHAP = {
    "quotes.toscrape.com": {
        "url": "https://quotes.toscrape.com/login",
        "o_tai_khoan": "#username",
        "o_mat_khau": "#password",
        "nut_dang_nhap": "input[type='submit']",
        "dau_hieu_thanh_cong": "a[href='/logout']",
        "du_lieu": "div.quote span.text",
        "tai_khoan_thu": "nhập tài khoản, mật khẩu bất kỳ",
    },
    "the-internet.herokuapp.com": {
        "url": "https://the-internet.herokuapp.com/login",
        "o_tai_khoan": "#username",
        "o_mat_khau": "#password",
        "nut_dang_nhap": "button[type='submit']",
        "dau_hieu_thanh_cong": "a[href='/logout']",
        "du_lieu": "div.example h2, div.example h4",
        "tai_khoan_thu": "tomsmith / SuperSecretPassword!",
    },
}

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


def tim_phan_tu(cho, css):
    """Chờ tối đa 10 giây đến khi trên trang có phần tử khớp CSS selector.
    Không thấy (hoặc viết selector sai) thì trả về None."""
    try:
        phan_tu = cho.until(EC.presence_of_element_located((By.CSS_SELECTOR, css)))
    except Exception:
        return None
    return phan_tu


def dang_nhap_va_lay_du_lieu(cau_hinh, ten_dang_nhap, mat_khau, chay_an):
    """Tự động đăng nhập vào 1 trang web rồi lấy dữ liệu.
    cau_hinh: từ điển gồm địa chỉ trang và CSS selector các ô, nút (xem CAC_TRANG_DANG_NHAP).
    Trả về (đăng nhập thành công hay không, bảng dữ liệu, câu thông báo)."""
    bang_rong = pd.DataFrame()
    trinh_duyet = tao_trinh_duyet(chay_an)

    try:
        # 1. Mở trang đăng nhập
        try:
            trinh_duyet.get(cau_hinh["url"])
        except Exception:
            ket_qua = (False, bang_rong, "Không mở được trang " + cau_hinh["url"])
            return ket_qua
        cho = WebDriverWait(trinh_duyet, 10)

        # 2. Tìm ô tài khoản, ô mật khẩu, nút đăng nhập
        o_ten = tim_phan_tu(cho, cau_hinh["o_tai_khoan"])
        if o_ten is None:
            ket_qua = (False, bang_rong, "Không tìm thấy ô tài khoản: " + cau_hinh["o_tai_khoan"])
            return ket_qua
        o_mat_khau = tim_phan_tu(cho, cau_hinh["o_mat_khau"])
        if o_mat_khau is None:
            ket_qua = (False, bang_rong, "Không tìm thấy ô mật khẩu: " + cau_hinh["o_mat_khau"])
            return ket_qua
        nut = tim_phan_tu(cho, cau_hinh["nut_dang_nhap"])
        if nut is None:
            ket_qua = (False, bang_rong, "Không tìm thấy nút đăng nhập: " + cau_hinh["nut_dang_nhap"])
            return ket_qua

        # 3. Gõ tài khoản, mật khẩu rồi bấm nút.
        # Nếu nút bị phần khác của trang che mất, không bấm được thì nhấn Enter ở ô mật khẩu.
        o_ten.send_keys(ten_dang_nhap)
        o_mat_khau.send_keys(mat_khau)
        try:
            nut.click()
        except Exception:
            o_mat_khau.send_keys(Keys.ENTER)

        # 4. Chờ dấu hiệu đăng nhập thành công (ví dụ link Logout).
        # Phải CHỜ trang mới tải xong, nếu tìm ngay sau khi bấm sẽ chưa thấy.
        dau_hieu = tim_phan_tu(cho, cau_hinh["dau_hieu_thanh_cong"])
        if dau_hieu is None:
            ket_qua = (False, bang_rong, "Đăng nhập thất bại: sai tài khoản hoặc mật khẩu")
            return ket_qua

        # 5. Lấy chữ trong các phần tử khớp selector dữ liệu
        try:
            cac_phan_tu = trinh_duyet.find_elements(By.CSS_SELECTOR, cau_hinh["du_lieu"])
        except Exception:
            cac_phan_tu = []
        danh_sach = []
        so_thu_tu = 1
        for phan_tu in cac_phan_tu:
            noi_dung = phan_tu.text.strip()
            if noi_dung != "":
                danh_sach.append({"STT": so_thu_tu, "Nội dung": noi_dung})
                so_thu_tu = so_thu_tu + 1
        bang = pd.DataFrame(danh_sach)
        ket_qua = (True, bang, "Đăng nhập thành công, lấy được " + str(len(bang)) + " dòng dữ liệu")
        return ket_qua
    finally:
        trinh_duyet.quit()
