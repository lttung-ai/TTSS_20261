# 03 — Ghi chú nghiên cứu OpenMP cho bài toán

> Chủ sở hữu: TV2 (T2-01), review: TV1. Hạn: ngày 3. Viết bằng lời của TV2, kèm nguồn đã đọc (ghi vào THIRD_PARTY.md nếu dùng mã).

## 1. Histogram: atomic và cục bộ + reduction
- Ý tưởng, ưu/nhược, khi nào xung đột nặng (phân phối lệch). [điền]
- Dự kiến cách đo để so sánh (liên hệ T3-11): [điền]

## 2. Prefix sum cho bit offset
- Bao nhiêu chunk? Có đáng song song hóa prefix sum không, hay tuần tự là đủ? [điền]

## 3. Ghi bit và byte biên
- `pad` vs `or`: ưu/nhược, rủi ro race, cách kiểm (TSan). [điền]

## 4. Giải nén song song theo chunk
- Dùng bảng tra giải mã (T1-17); cách tránh đọc vượt biên. [điền]

## 5. Schedule và false sharing
- `static` vs `dynamic` khi chunk cuối ngắn; buffer theo thread để tránh false sharing. [điền]

## 6. Nguồn đã đọc
- [điền: tên tài liệu, URL, ngày đọc]
