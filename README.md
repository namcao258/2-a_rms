# Robot 2 Tay - Hệ Thống Động Học Thuận

Ứng dụng web để mô phỏng và kiểm tra động học thuận (Forward Kinematics) cho robot 2 tay, mỗi tay có 6 bậc tự do (6-DOF).

## Tính năng

- ✅ Nhập bảng thông số Denavit-Hartenberg (Standard DH Convention)
- ✅ Cấu hình độc lập cho 2 tay (trái và phải)
- ✅ Điều khiển góc khớp theo thời gian thực
- ✅ Mô phỏng 3D với Three.js
- ✅ Hiển thị hệ tọa độ tại mỗi khớp
- ✅ Tính toán động học thuận với NumPy
- ✅ Giao diện web thân thiện

## Quy ước

- **Bảng D-H**: Modified DH parameters (Craig's convention)
- **Góc**: Độ (degrees)
- **Chiều dài**: Mét (m)
- **Loại khớp**: Revolute joints

## Cấu trúc thư mục

```
2_arms/
├── backend/                    # Python backend
│   ├── app.py                 # Flask application
│   ├── kinematics/            # Kinematics modules
│   │   ├── robot_arm.py       # Single arm class
│   │   └── dual_arm_robot.py  # Dual arm robot class
│   └── utils/                 # Utilities
│       └── dh_transform.py    # DH transformation functions
├── frontend/                   # Web frontend
│   ├── index.html             # Main HTML
│   ├── css/
│   │   └── style.css          # Styling
│   └── js/
│       ├── app.js             # Main application logic
│       └── visualization.js   # 3D visualization
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Cài đặt

### 1. Cài đặt Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Chạy Flask server

```bash
cd backend
python app.py
```

Server sẽ chạy tại `http://localhost:5000`

### 3. Mở trình duyệt

Truy cập: `http://localhost:5000`

## Hướng dẫn sử dụng

### 1. Chọn tay để cấu hình

Nhấn vào nút "Tay Trái" hoặc "Tay Phải" để chọn tay cần cấu hình.

### 2. Nhập vị trí gốc tọa độ (Base Position)

Nhập tọa độ X, Y, Z (đơn vị: mét) cho vị trí gốc của tay robot.

### 3. Nhập bảng D-H

Điền các thông số D-H cho 6 khớp:
- **θ offset**: Góc offset (độ)
- **d**: Link offset dọc theo trục z (mét)
- **a**: Link length dọc theo trục x (mét)
- **α**: Link twist quanh trục x (độ)

### 4. Áp dụng cấu hình

Nhấn nút "Áp dụng cấu hình" để gửi cấu hình đến backend.

### 5. Điều khiển góc khớp

Sử dụng các thanh trượt (sliders) để điều chỉnh góc của từng khớp (từ -180° đến 180°).

Mô hình 3D sẽ cập nhật theo thời gian thực.

### 6. Xem vị trí End Effector

Vị trí của End Effector (đầu tay) được hiển thị ở phần dưới bảng điều khiển.

## Thông số D-H (Modified DH Convention)

Các thông số Modified DH mô tả mối quan hệ giữa hai hệ tọa độ liên tiếp:

| Tham số | Mô tả |
|---------|-------|
| θi (theta) | Góc quay quanh trục **Zi** (trục khớp i) |
| di | Dịch chuyển dọc theo trục **Zi** |
| ai | Dịch chuyển dọc theo trục **Xi-1** |
| αi (alpha) | Góc quay quanh trục **Xi-1** |

**Ưu điểm Modified DH:**
- Zi là trục quay của khớp i (trực quan hơn!)
- θi quay quanh Zi (dễ hiểu hơn)

Ma trận biến đổi D-H (Modified):

```
T = Rot(X(i-1), αi) * Trans(X(i-1), ai) * Rot(Zi, θi) * Trans(Zi, di)

T = [cos(θ)      -sin(θ)     0        a    ]
    [sin(θ)cos(α)  cos(θ)cos(α) -sin(α) -sin(α)·d]
    [sin(θ)sin(α)  cos(θ)sin(α)  cos(α)  cos(α)·d]
    [    0             0          0        1    ]
```

## API Endpoints

### POST /api/configure
Cấu hình thông số D-H cho robot

**Request body:**
```json
{
  "left_arm": {
    "dh_params": [
      {"theta_offset": 0, "d": 0.1, "a": 0.0, "alpha": 90},
      ...
    ],
    "base_position": [0, 0, 0]
  },
  "right_arm": { ... }
}
```

### POST /api/kinematics
Tính toán động học thuận

**Request body:**
```json
{
  "left_angles": [0, 0, 0, 0, 0, 0],
  "right_angles": [0, 0, 0, 0, 0, 0]
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "left": {
      "positions": [[x1,y1,z1], [x2,y2,z2], ...],
      "end_effector": {
        "position": [x, y, z],
        "orientation": [[r11,r12,r13], ...]
      }
    },
    "right": { ... }
  }
}
```

### GET /api/robot_state
Lấy trạng thái hiện tại của robot

## Ví dụ cấu hình

### Ví dụ 1: PUMA 560-like arm (trái)

| Khớp | θ offset | d (m) | a (m) | α (deg) |
|------|----------|-------|-------|---------|
| 1    | 0        | 0     | 0     | 90      |
| 2    | 0        | 0     | 0.5   | 0       |
| 3    | 0        | 0     | 0.3   | 0       |
| 4    | 0        | 0.4   | 0     | 90      |
| 5    | 0        | 0     | 0     | -90     |
| 6    | 0        | 0.1   | 0     | 0       |

## Công nghệ sử dụng

### Backend
- **Flask**: Web framework
- **NumPy**: Tính toán ma trận và động học
- **Flask-CORS**: Xử lý Cross-Origin requests

### Frontend
- **HTML/CSS/JavaScript**: Giao diện web
- **Three.js**: Mô phỏng 3D
- **OrbitControls**: Điều khiển camera 3D

## Phát triển thêm

Các tính năng có thể mở rộng:
- [ ] Động học ngược (Inverse Kinematics)
- [ ] Lập quỹ đạo (Trajectory Planning)
- [ ] Phát hiện va chạm giữa 2 tay
- [ ] Xuất/nhập cấu hình từ file
- [ ] Workspace visualization
- [ ] Jacobian matrix calculation
- [ ] Singularity detection

## Tác giả

Dự án Robot 2 Tay - 6 DOF

## Giấy phép

MIT License
