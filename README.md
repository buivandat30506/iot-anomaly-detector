# IoT Anomaly Detector

Một ứng dụng Python nhỏ để kiểm tra xem một lần đo có khác thường so với dữ liệu mẫu hay không. Giao diện chạy trên máy cá nhân, không cần ESP32 hoặc tài khoản dịch vụ.

Ví dụ, nhập `27, 65, 80` theo thứ tự nhiệt độ (°C), độ ẩm (%) và khoảng cách (cm). So sánh với `41, 40, 150`. Dải đo hợp lệ lần lượt là −40 đến 80°C, 0–100% và 2–400 cm.

## Chạy trên máy

Dùng Python 3.12. Mở PowerShell trong thư mục chứa `app.py` rồi chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Mở [http://127.0.0.1:8011](http://127.0.0.1:8011) trên trình duyệt. Nhấn Ctrl+C để dừng. Trên macOS hoặc Linux, thay `.\.venv\Scripts\python.exe` bằng `.venv/bin/python`.

Để chạy kiểm thử và xem lại kết quả:

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe evaluate.py
```

## Cách hoạt động

Dự án dùng ba trường dữ liệu giống [IOT-LAB2](https://github.com/buivandat30506/IOT-LAB2), với các mẫu được sinh bằng NumPy. Không cần kết nối trực tiếp với hệ thống IoT.

1. [detector.py](detector.py) sinh 1.500 mẫu bình thường để huấn luyện Isolation Forest gồm 100 cây. Trong mô phỏng, độ ẩm có xu hướng giảm khi nhiệt độ tăng.
2. Với mỗi mẫu, tính độ lệch tuyệt đối so với trung bình theo đơn vị độ lệch chuẩn cho từng trường và thêm giá trị lớn nhất trong ba độ lệch. Trung bình và độ lệch chuẩn chỉ lấy từ tập huấn luyện. Mô hình cô lập từng điểm bằng cách chia ngẫu nhiên dữ liệu. Điểm dễ cô lập thường khác biệt hơn. Đổi dấu `score_samples` để điểm cao hơn biểu thị bất thường hơn.
3. Dùng 500 mẫu bình thường khác để chọn ngưỡng tại phân vị 98. Mẫu có điểm lớn hơn ngưỡng được gắn cờ. Điểm này không phải xác suất.
4. [evaluate.py](evaluate.py) kiểm tra trên 600 mẫu độc lập, trong đó 60 mẫu được thay đổi một trường với độ lệch từ 2 đến 6 lần độ lệch chuẩn tham chiếu. Mỗi trường có 20 mẫu bị thay đổi.

## Evaluation

Cùng một tập kiểm tra mô phỏng (seed 31) và quy tắc chọn ngưỡng, chỉ thay đổi đầu vào của mô hình:

| Đầu vào | Phát hiện đúng / 60 | Báo nhầm / 540 | Bỏ sót |
|---|---:|---:|---:|
| Ba giá trị gốc | 16 | 16 | 44 |
| Ba độ lệch chuẩn hóa tuyệt đối và độ lệch lớn nhất | 48 | 13 | 12 |

Với phiên bản thứ hai, **precision = 78,7%, recall = 80,0%, F1 = 0,793** cho lớp bất thường. Thêm độ lệch lớn nhất giúp nhận ra một cảm biến thay đổi mạnh dù hai cảm biến còn lại vẫn bình thường. Kết quả được đo trên một lần mô phỏng, không đại diện cho mọi môi trường.

## Giới hạn

Dữ liệu mô phỏng có phân bố đơn giản. Một thay đổi nhỏ có thể vẫn nằm trong vùng thường gặp. Mô hình xét từng lần đo riêng lẻ, chưa phát hiện được xu hướng trôi chậm theo thời gian. Khi dùng dữ liệu thật cần chọn lại ngưỡng và đánh giá bằng các sự kiện đã được xác minh.

Dự án học tập được xây dựng với sự hỗ trợ của AI.
