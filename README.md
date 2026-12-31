# Lab 03: Logical Clock Simulator

## A. Thông tin chung

| Mục | Nội dung |
|---|---|
| Trường | Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| Học phần | INT1405 Hệ thống Phân tán |
| Giảng viên | Lê Hà Thanh |
| Mã sinh viên | N23DCCN041 |
| Họ tên | Trần Cao Nguyên |
| Lớp | D23CQCN01-N |
| Email trường | n23dccn041@student.ptithcm.edu.vn |

## B. Thông tin bài tập

**Bài tập thuộc chương:** Lecture 03 - Time and Synchronization

### Đề bài như đã giao

**Programming Lab - Logical Clock Simulator**

Lab Objectives & Setup

- Programming Language: Python 3, Java, or Go.
- Architecture: Implement 3 concurrent thread processes (P0, P1, P2) communicating via thread-safe queues.
- Clock Data Structures: Scalar integer counter for Lamport clocks. Integer array of size 3 for Vector clocks.

Simulator Event Loop Requirements

- Random Event Generator: Each thread randomly executes: (1) Internal local compute event (increments local clock). (2) Message send event (piggybacks vector timestamp, pushes to target queue). (3) Message receive event (pops queue, performs component-wise max merge).
- Concurrency Detection: Automated Log when received vector clock is concurrently conflict with local vector clock.

Implementation Requirements

- Specification: Thread architecture diagram showing 3 worker threads with input/output queue pipes and internal clock state registers.
- Thread synchronization MUST use message-passing queues rather than shared global memory variables to reflect distributed systems constraints.

Grading Rubric: Lamport Clock Update Mechanics 25%, Vector Clock Merge Logic 35%, Concurrency Conflict Detection 20%, Code Quality & Logging Transparency 20%.

### Đối chiếu yêu cầu với bài làm

| Yêu cầu | Thực hiện ở |
|---|---|
| Luật Lamport, trộn vector | `clocks.py`, `Clock.tick()`, `Clock.receive()` |
| 3 thread, giao tiếp chỉ qua hàng đợi | `process.py`, `Process`, `simulate()` |
| Bộ sinh sự kiện ngẫu nhiên | `Process.random_event()` |
| Phát hiện xung đột tự động | `Process.receive()`, `clocks.concurrent()` |
| Sơ đồ kiến trúc thread | [`docs/DESIGN_REPORT.pdf`](docs/DESIGN_REPORT.pdf), mục 1 |
| Kiểm chứng kết quả | `analysis.py` |

### Cài đặt

Cần Python 3.10 trở lên. Trên Linux/macOS thay `python` bằng `python3`.

Chương trình chỉ dùng thư viện chuẩn, không cần cài thêm gì.

### Chạy chương trình

```bash
python main.py                      # cả 3 phần
python main.py --events 20 --seed 7 # nhiều sự kiện hơn, hạt giống khác
python main.py --log logs/trace.txt # đồng thời ghi trace ra file
```

| Phần | Nội dung | Kết quả mong đợi |
|---|---|---|
| 1 | Kịch bản mẫu của đề | Đúng các giá trị đồng hồ trong đề, P2 báo CONFLICT với P1 |
| 2 | Sự kiện ngẫu nhiên | Vector clock không phân loại sai cặp nào |
| 3 | 30 lượt ngẫu nhiên, mỗi tiến trình 40 sự kiện | 0 lỗi |

Trong trace mẫu của đề, dòng CONFLICT ghi vector của P1 là [2,1,0]. Ở đây là [2,2,0], vì P1 phải gửi thông điệp cho P2 và sự kiện gửi cũng tăng đồng hồ.

Các thread chạy song song nên phần 2 có thể in khác nhau giữa các lần chạy, dù cùng seed. Trace mẫu: [`logs/sample_trace.txt`](logs/sample_trace.txt).

### Kiểm thử tự động

```bash
python -m unittest discover -s tests -v
```

6 test, trong đó có test chứng minh bộ kiểm chứng phát hiện được đồng hồ sai.

### Ảnh chụp màn hình chương trình đã chạy

**Phần 1: kịch bản mẫu của đề**

![Phần 1: kịch bản mẫu của đề](screenshots/01-kich-ban-mau.png)

**Phần 2: sự kiện ngẫu nhiên và CONFLICT**

![Phần 2: sự kiện ngẫu nhiên và CONFLICT](screenshots/02-ngau-nhien.png)

**Phần 3 và dòng tổng kết**

![Phần 3 và dòng tổng kết](screenshots/03-tong-ket.png)

**Kết quả unittest**

![Kết quả unittest](screenshots/04-unittest.png)
