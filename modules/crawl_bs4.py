# =====================================================================
# CRAWL DỮ LIỆU BẰNG requests + BeautifulSoup
# ---------------------------------------------------------------------
# Cách hoạt động:
#   1. requests.get(url)       -> tải mã HTML của trang về (giống "xem nguồn trang")
#   2. BeautifulSoup(html)     -> phân tích HTML thành cây để tìm thẻ
#   3. .select() / .select_one() -> tìm thẻ bằng CSS selector, lấy chữ / thuộc tính
# Ưu điểm: nhanh, nhẹ, không cần mở trình duyệt.
# Nhược điểm: KHÔNG chạy JavaScript -> trang nào dùng JavaScript để hiện dữ liệu
#             thì BeautifulSoup không thấy dữ liệu.
# =====================================================================
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd

# Trang web mẫu dành riêng cho việc luyện crawl (được phép crawl)
URL_SACH = "https://books.toscrape.com/catalogue/"

# Trên web, số sao được ghi bằng chữ trong class, ví dụ: class="star-rating Three"
DOI_SAO_RA_SO = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}

# Gửi kèm User-Agent để máy chủ biết đây là trình duyệt/chương trình nào
HEADERS = {
    "User-Agent": "Mozilla/5.0 (BTL Python TLU - hoc tap)"
}


def tai_trang(url):
    """Tải 1 trang web và trả về đối tượng BeautifulSoup."""
    phan_hoi = requests.get(url, headers=HEADERS, timeout=20)
    phan_hoi.raise_for_status()                  # nếu lỗi (404, 500...) thì báo lỗi luôn
    trang = BeautifulSoup(phan_hoi.content, "html.parser")
    return trang


def crawl_sach(so_trang):
    """Crawl danh sách sách từ trang 1 đến trang so_trang (mỗi trang 20 cuốn).
    Trả về bảng pandas DataFrame."""
    danh_sach = []

    for so in range(1, so_trang + 1):
        url = URL_SACH + "page-" + str(so) + ".html"
        trang = tai_trang(url)

        # Mỗi cuốn sách nằm trong 1 thẻ <article class="product_pod">
        cac_cuon_sach = trang.select("article.product_pod")

        for sach in cac_cuon_sach:
            the_link = sach.select_one("h3 a")
            ten_sach = the_link["title"]                       # tên đầy đủ nằm ở thuộc tính title

            gia_chu = sach.select_one("p.price_color").text    # ví dụ: "£51.77"
            gia_chu = gia_chu.replace("£", "").strip()
            gia = float(gia_chu)

            cac_class = sach.select_one("p.star-rating")["class"]   # ví dụ: ["star-rating", "Three"]
            so_sao = DOI_SAO_RA_SO[cac_class[1]]

            tinh_trang = sach.select_one("p.availability").text.strip()
            link = URL_SACH + the_link["href"]

            mot_cuon = {
                "Tên sách": ten_sach,
                "Giá (£)": gia,
                "Số sao": so_sao,
                "Tình trạng": tinh_trang,
                "Trang": so,
                "Link": link,
            }
            danh_sach.append(mot_cuon)

        time.sleep(0.5)          # nghỉ 0.5 giây giữa 2 trang để không làm phiền máy chủ

    bang = pd.DataFrame(danh_sach)
    return bang


def crawl_quote_bs4(url):
    """Thử crawl câu trích dẫn (quote) bằng BeautifulSoup.
    Dùng để SO SÁNH với Selenium:
      - Trang thường  https://quotes.toscrape.com/     -> lấy được
      - Trang JS      https://quotes.toscrape.com/js/  -> KHÔNG lấy được (0 dòng)"""
    trang = tai_trang(url)
    danh_sach = []

    cac_quote = trang.select("div.quote")
    for quote in cac_quote:
        noi_dung = quote.select_one("span.text").text
        tac_gia = quote.select_one("small.author").text
        mot_quote = {
            "Nội dung": noi_dung,
            "Tác giả": tac_gia,
        }
        danh_sach.append(mot_quote)

    bang = pd.DataFrame(danh_sach)
    return bang
