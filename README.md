# BTL Python - Đề tài 17: Tự động hoá công việc với Python

So sánh 2 thư viện automation **requests + BeautifulSoup** và **Selenium**, áp dụng vào:

| Yêu cầu của đề | File xử lý |
|---|---|
| Truy xuất dữ liệu tự động từ website (bên ngoài + nội bộ cần đăng nhập) | `modules/crawl_bs4.py`, `modules/crawl_selenium.py` |
| Xử lý số liệu, thống kê dữ liệu crawl được | `modules/thong_ke.py` |
| So khớp dữ liệu giữa nhiều báo cáo | `modules/so_khop.py` |
| Phân tích, kiểm tra dữ liệu nội bộ từ file Excel | `modules/kiem_tra_excel.py` |
| Tự động gửi email báo cáo | `modules/gui_email.py` |
| Tự động backup dữ liệu | `modules/backup.py` |
| Chạy tự động theo lịch (crawl → thống kê → backup → gửi email) | `tu_dong.py` |
| Giao diện | `app.py` (Streamlit) |

## Cài đặt (làm 1 lần)

Yêu cầu: Python 3.10 trở lên, trình duyệt Google Chrome.

```bash
cd ~/Desktop/btl-python-de17
python3 -m venv .venv                 # tạo môi trường ảo
source .venv/bin/activate             # Windows: .venv\Scripts\activate
pip install -r requirements.txt       # cài thư viện
python tao_du_lieu_mau.py             # tạo file Excel mẫu trong thư mục data
```

Muốn gửi email thật: tạo file `.env` trong thư mục dự án gồm các dòng sau (App Password lấy ở https://myaccount.google.com/apppasswords):

```
EMAIL_GUI=ban@gmail.com
EMAIL_MAT_KHAU=xxxx xxxx xxxx xxxx
EMAIL_NHAN=nguoinhan@gmail.com
```

Chưa cấu hình thì chương trình vẫn chạy, email được lưu thành file `.eml` trong thư mục `output`.

## Chạy chương trình

Luôn chạy trong thư mục dự án và đã kích hoạt môi trường ảo (`source .venv/bin/activate`).

```bash
streamlit run app.py          # mở giao diện, trình duyệt tự mở http://localhost:8501
python tu_dong.py ngay        # chạy quy trình tự động 1 lần
python tu_dong.py demo        # chạy tự động cứ 1 phút 1 lần (để demo)
python tu_dong.py             # chạy tự động mỗi ngày lúc 08:00
```

## Cấu trúc thư mục

```
btl-python-de17/
├── app.py                 # giao diện Streamlit
├── tu_dong.py             # chạy tự động theo lịch
├── tao_du_lieu_mau.py     # tạo dữ liệu Excel mẫu
├── modules/               # các chức năng
├── data/                  # dữ liệu đầu vào (báo cáo mẫu, bảng lương mẫu)
├── output/                # kết quả: Excel, biểu đồ, email .eml, nhật ký   (tự tạo)
├── backup/                # các file backup .zip                         (tự tạo)
├── .env                   # cấu hình email (tự tạo, không đưa lên GitHub)
└── requirements.txt       # danh sách thư viện
```

## Trang web dùng để crawl

- https://books.toscrape.com và https://quotes.toscrape.com: hai trang **dành riêng cho việc luyện crawl**, được phép thu thập dữ liệu.
- `quotes.toscrape.com/js`: dữ liệu chỉ hiện sau khi JavaScript chạy, dùng để so sánh BeautifulSoup và Selenium.
- `quotes.toscrape.com/login`: trang đăng nhập, giả lập website nội bộ.

## Triển khai lên Streamlit Community Cloud

1. Đưa mã nguồn lên GitHub (file `.env` đã nằm trong `.gitignore` nên không bị đưa lên).
2. Vào https://share.streamlit.io, đăng nhập bằng GitHub, chọn **Create app**.
3. Chọn repository, nhánh `main`, file chính `app.py`, rồi bấm **Deploy**.

- `requirements.txt`: các thư viện Python máy chủ sẽ cài.
- `packages.txt`: phần mềm Linux máy chủ sẽ cài (Chromium và driver cho Selenium).
- `modules/crawl_selenium.py` tự nhận biết khi chạy trên máy chủ để dùng Chromium và luôn chạy ẩn.
- Thông tin email của bản online khai báo ở **Settings → Secrets** của app (cùng các biến như file `.env`),
  thêm `EMAIL_MA_XAC_NHAN`: phải nhập đúng mã này trên giao diện mới gửi email thật được.
