# Hướng Dẫn Nhanh - Robot 2 Tay

## Khởi động ứng dụng

### Bước 1: Cài đặt thư viện

```bash
pip install -r requirements.txt
```

### Bước 2: Chạy server

```bash
cd backend
python app.py
```

Server sẽ chạy tại: **http://localhost:5000**

### Bước 3: Mở trình duyệt

Truy cập: **http://localhost:5000**

## Sử dụng nhanh

### 1. Chọn tay cần cấu hình
- Nhấn nút "Tay Trái" hoặc "Tay Phải"

### 2. Nhập bảng D-H

Ví dụ cho tay robot PUMA-like:

| Khớp | θ offset | d (m) | a (m) | α (deg) |
|------|----------|-------|-------|---------|
| 1    | 0        | 0.5   | 0     | 90      |
| 2    | 0        | 0     | 0.4   | 0       |
| 3    | 0        | 0     | 0.3   | 0       |
| 4    | 0        | 0.3   | 0     | 90      |
| 5    | 0        | 0     | 0     | -90     |
| 6    | 0        | 0.1   | 0     | 0       |

### 3. Nhấn "Áp dụng cấu hình"

### 4. Điều chỉnh góc khớp

Sử dụng các thanh trượt để thay đổi góc từng khớp. Mô hình 3D sẽ cập nhật tự động.

## Ví dụ cấu hình 2 tay

### Tay Trái
- Base Position: X = -0.2 m, Y = 0, Z = 0
- Nhập bảng D-H như trên
- Nhấn "Áp dụng cấu hình"

### Tay Phải
- Chuyển sang tab "Tay Phải"
- Base Position: X = 0.2 m, Y = 0, Z = 0
- Nhập bảng D-H tương tự
- Nhấn "Áp dụng cấu hình"

Bây giờ bạn có thể điều khiển cả 2 tay!

## Điều khiển 3D Viewport

- **Xoay**: Click chuột trái + kéo
- **Pan**: Click chuột phải + kéo
- **Zoom**: Lăn chuột
- **Reset camera**: Nhấn nút "Reset Camera"
- **Ẩn/hiện lưới**: Nhấn nút "Ẩn/Hiện lưới"
- **Hiển thị hệ tọa độ**: Tích vào checkbox

## Màu sắc trong mô phỏng

- **Trục X**: Đỏ
- **Trục Y**: Xanh lá
- **Trục Z**: Xanh dương
- **Tay trái**: Xanh dương
- **Tay phải**: Đỏ
- **End effector**: Vàng cam

## Dừng server

Nhấn `Ctrl + C` trong terminal đang chạy server.

## Xử lý lỗi thường gặp

### Lỗi: "Không thể kết nối với server"
- Kiểm tra server đã chạy chưa
- Kiểm tra port 5000 có bị chiếm dụng không

### Lỗi: "ImportError"
- Chạy lại: `pip install -r requirements.txt`

### Mô hình không hiển thị
- Kiểm tra đã nhập đúng bảng D-H chưa
- Kiểm tra đã nhấn "Áp dụng cấu hình" chưa
- Mở Console (F12) trong trình duyệt để xem lỗi

## Ghi chú

- Góc khớp: -180° đến 180°
- Đơn vị chiều dài: mét (m)
- Standard DH convention được sử dụng
