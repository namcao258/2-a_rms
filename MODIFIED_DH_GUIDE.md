# Hướng Dẫn Modified DH cho Robot

## Modified DH vs Standard DH

### Sự khác biệt chính:

| | Standard DH | Modified DH (Craig) |
|---|-------------|---------------------|
| **Zi** | Trục quay của khớp **i+1** | Trục quay của khớp **i** ✅ |
| **θi** | Quay quanh **Zi-1** | Quay quanh **Zi** ✅ |
| **di** | Dọc theo **Zi-1** | Dọc theo **Zi** ✅ |
| **ai** | Dọc theo **Xi** | Dọc theo **Xi-1** |
| **αi** | Quanh **Xi** | Quanh **Xi-1** |

### Ưu điểm Modified DH:
✅ **Trực quan hơn**: Zi = trục quay của khớp i (không phải i+1)
✅ **Dễ hiểu**: θi quay quanh Zi của chính khớp đó
✅ **Phù hợp với vẽ CAD**: Hệ tọa độ gắn với khớp hiện tại

## Bảng Modified DH cho Robot của bạn

Dựa trên kích thước:

| Tham số | Giá trị (m) |
|---------|-------------|
| L1 | 0.15945 |
| L2 | 0.0317 |
| L3 | 0.20573 |
| L4 | 0.19572 |
| L5 | 0.02315 |
| L6 | 0.02666 |
| H1 | 0.365 |
| H2 | 0.03403 |
| H3 | 0.01075 |
| H4 | 0.0402 |
| H5 | 0.0498 |

### Bảng Modified DH Parameters:

| Khớp | θ offset | d (m) | a (m) | α (deg) | Ghi chú |
|------|----------|-------|-------|---------|---------|
| **J1** | 0 | 0.365 | 0 | 0 | Base đến J1, H1 |
| **J2** | -90 | 0.03403 | 0.15945 | 90 | J1→J2, H2 & L1 |
| **J3** | 0 | 0 | 0.20573 | 0 | J2→J3, L3 |
| **J4** | 0 | 0 | 0.19572 | 0 | J3→J4, L4 |
| **J5** | -90 | 0.01075 | 0 | -90 | J4→J5, H3 |
| **J6** | 0 | 0 | 0 | 90 | J5→J6 |
| **EE** | 0 | 0.12759 | 0 | 0 | End-effector |

**Giải thích chi tiết:**

### Frame 0 (Base, tọa độ thế giới):
- O₀: (0, 0, 0)
- X₀: Ra ngoài (perpendicular to robot)
- Y₀: Sang phải
- Z₀: Lên trên ↑

### J1: Xoay vai quanh trục ngang
- **Z1**: Nằm ngang (trục quay J1)
- **θ1**: Góc quay của J1 quanh Z1
- **d1 = H1 = 0.365**: Chiều cao từ base đến trục J1
- **a1 = 0**: Không có offset ngang
- **α1 = 0**: Frame 1 chưa xoay

### J2: Đưa tay ngang/trước/sau
- **Z2**: Hướng lên (trục quay J2)
- **θ2**: Góc quay J2, offset -90° để về home position
- **d2 = H2 = 0.03403**: Offset dọc Z2
- **a2 = L1 = 0.15945**: Khoảng cách từ Z1 đến Z2
- **α2 = 90°**: Z2 vuông góc Z1

### J3: Tương tự J2
- **Z3**: Song song Z2 (hướng lên)
- **θ3**: Góc quay J3
- **d3 = 0**: Không offset
- **a3 = L3 = 0.20573**: Chiều dài khâu 2
- **α3 = 0°**: Z3 song song Z2

### J4: Tương tự J3
- **Z4**: Song song Z3 (hướng lên)
- **θ4**: Góc quay J4
- **d4 = 0**
- **a4 = L4 = 0.19572**: Chiều dài khâu 3
- **α4 = 0°**: Z4 song song Z3

### J5: Xoay cổ tay quanh trục đứng
- **Z5**: Hướng lên (trục quay J5)
- **θ5**: Góc quay J5, offset -90°
- **d5 = H3 = 0.01075**: Offset đến cổ tay
- **a5 = 0**
- **α5 = -90°**: Z5 vuông góc Z4

### J6: Gập cổ tay
- **Z6**: Nằm ngang (trục quay J6)
- **θ6**: Góc quay J6
- **d6 = 0**
- **a6 = 0**
- **α6 = 90°**: Z6 vuông góc Z5

### End-Effector:
- **d7 = L5 + H4 + H5 + L6 = 0.12759**: Chiều dài đến đầu EE

## Cách nhập vào giao diện web:

Truy cập http://localhost:5000 và nhập:

```
Khớp 1: θ=0,    d=0.365,   a=0,       α=0
Khớp 2: θ=-90,  d=0.03403, a=0.15945, α=90
Khớp 3: θ=0,    d=0,       a=0.20573, α=0
Khớp 4: θ=0,    d=0,       a=0.19572, α=0
Khớp 5: θ=-90,  d=0.01075, a=0,       α=-90
Khớp 6: θ=0,    d=0.12759, a=0,       α=90
```

## Kiểm tra:

1. Nhập bảng D-H như trên
2. Nhấn "Áp dụng cấu hình"
3. Điều chỉnh góc các khớp:
   - J1: Xoay cánh tay quanh vai
   - J2: Đưa tay ra trước/sau
   - J3: Gập thêm
   - J4: Tiếp tục gập
   - J5: Xoay cổ tay
   - J6: Gập cổ tay

4. Kiểm tra trong mô hình 3D xem robot có chuyển động đúng không

## Lưu ý:

- Tất cả góc đo bằng **độ (degrees)**
- Tất cả chiều dài đo bằng **mét (m)**
- Modified DH: **Zi là trục quay của khớp i** (trực quan!)
- Hệ tọa độ thế giới: Z hướng lên, X ra ngoài, Y sang phải
