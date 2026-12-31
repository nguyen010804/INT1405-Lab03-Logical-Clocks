# Báo cáo Lab 03: Mô phỏng đồng hồ logic

**Học phần:** INT1405 Hệ thống Phân tán. **Chương:** Lecture 03. **Sinh viên:** Trần Cao Nguyên, N23DCCN041, D23CQCN01-N. **Giảng viên:** Lê Hà Thanh.

## 1. Kiến trúc thread

```
        +-------------------+  +-------------------+  +-------------------+
vào --> | hàng đợi P0       |  | hàng đợi P1       |  | hàng đợi P2       |
        +---------+---------+  +---------+---------+  +---------+---------+
                  v                      v                      v
        +-------------------+  +-------------------+  +-------------------+
        | THREAD P0         |  | THREAD P1         |  | THREAD P2         |
        | Lamport: L0       |  | Lamport: L1       |  | Lamport: L2       |
        | Vector: [ , , ]   |  | Vector: [ , , ]   |  | Vector: [ , , ]   |
        +----+---------+----+  +----+---------+----+  +----+---------+----+
             |         +--- SEND: đặt vào hàng đợi của tiến trình khác ---+
             v                      v                      v
        +-----------------------------------------------------------------+
ra  <-- | HÀNG ĐỢI RA -> thread chính (Sink): in log, gom sự kiện         |
        +-----------------------------------------------------------------+
```

Đồng hồ là biến riêng của từng thread. Không có biến toàn cục hay khóa nào dùng chung: mọi trao đổi đi qua hàng đợi, kể cả việc in log. Thông điệp là đối tượng bất biến, nên người gửi không thể sửa nó sau khi gửi.

## 2. Luật đồng hồ

| Sự kiện | Lamport | Vector |
|---|---|---|
| Cục bộ | L = L + 1 | V[i] = V[i] + 1 |
| Gửi | L = L + 1, đính kèm L | V[i] = V[i] + 1, đính kèm V |
| Nhận | L = max(L, L_msg) + 1 | V = max từng thành phần (V, V_msg), rồi V[i] + 1 |

## 3. Phát hiện xung đột

a -> b khi mọi thành phần của V(a) không lớn hơn V(b) và hai vector khác nhau. Nếu không có a -> b lẫn b -> a thì a || b.

Khi nhận thông điệp, tiến trình so vector trong thông điệp với vector cục bộ **trước khi trộn**. Trộn xong thì vector cục bộ luôn lớn hơn vector nhận được, dấu vết đồng thời không còn.

## 4. Kiểm chứng

Đồng hồ sai vẫn có thể in ra log trông hợp lý. Vì vậy `analysis.py` dựng quan hệ happened-before trực tiếp từ định nghĩa: thứ tự trong cùng tiến trình, cặp gửi - nhận, và tính bắc cầu. Bước này không dùng đồng hồ. Sau đó nó đối chiếu với đồng hồ trên mọi cặp sự kiện:

| Kiểm tra | Kết quả |
|---|---|
| Vector clock: a -> b khi và chỉ khi V(a) < V(b) | 0 lỗi |
| Lamport: a -> b thì L(a) < L(b) | 0 lỗi |

Phần 3 của demo đối chiếu hơn 200.000 cặp sự kiện trong 30 lượt chạy. Một unittest cố tình sửa sai đồng hồ để chắc chắn bộ kiểm chứng báo lỗi.

## 5. Nhận xét

**Lamport chỉ đúng một chiều.** Trong trace mẫu phần 2 có 119 cặp đồng thời, và 102 cặp trong đó có giá trị Lamport khác nhau. Nhìn L(a) < L(b) không kết luận được a xảy ra trước b. Vector clock thì kết luận được cả hai chiều.

**Cái giá của vector clock** là mỗi thông điệp mang N số thay vì 1. Với hệ thống rất nhiều node, chi phí này đáng kể.

## 6. Hạn chế

- Số tiến trình cố định là 3.
- Kênh truyền không mất và không đảo thông điệp giữa cùng một cặp tiến trình.
- Thứ tự in là thứ tự tới hàng đợi ra, không phải thứ tự thời gian thật giữa các tiến trình.
