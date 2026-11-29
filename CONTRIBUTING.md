# CONTRIBUTING — Quy ước làm việc của nhóm

## 0. Cấu trúc kho
- Gốc: tài liệu dùng chung (`README.md`, `AI_USAGE.md`, `CONTRIBUTIONS.md`, `THIRD_PARTY.md`, `CONTRIBUTING.md`, `LICENSE`), `scripts/setup_github.py`.
- `bai1-dot-product/` và `bai2-huffman/`: mỗi phần tự đủ (mã, test, script, dữ liệu mẫu, kết quả, tài liệu, báo cáo, slide) và có `README.md` riêng.
- Scope commit dùng tiền tố phần: `feat(bai1/omp): …`, `fix(bai2/seq): …`.

- Kế hoạch theo dõi: Progress_Tracker (sheet `Nhiem_vu` = bài 2, `Nhiem_vu_Bai1` = bài 1); issue GitHub sinh từ `scripts/issues.csv` khớp hai sheet này.

## 1. Tài khoản và commit
- Mỗi người dùng **tài khoản GitHub riêng**; cấu hình `git config user.name` / `user.email` đúng của mình
  (kiểm tra: `git log -3 --format='%an <%ae>'`).
- Commit nhỏ, có ý nghĩa, theo Conventional Commits: `feat(par): encode theo bit offset`, `fix(seq): file rỗng`,
  `test: thêm Q17`, `docs: format spec`, `bench: script chạy 5 lần`, `chore: cmake sanitizer`.
- **Không** dồn mã vào 1–2 commit cuối. Mỗi thành viên phải có commit trong từng tuần.
- Không dùng chung tài khoản; không commit hộ người khác.

## 2. Nhánh và pull request
- `main` được bảo vệ: chỉ merge qua PR, ít nhất 1 người khác review.
- Nhánh: `feature/<tv>-<việc>`, ví dụ `feature/tv2-histogram`, `feature/tv3-gen-data`.
- PR nhỏ (≤ vài trăm dòng), liên kết issue (`Closes #12`), điền mẫu PR. Người review kiểm đúng sai, race condition, rò rỉ tài nguyên.
- Mỗi PR có phần mã do AI gợi ý phải đã được ghi trong [AI_USAGE.md](AI_USAGE.md).

## 3. Tag và đóng băng mã
Kho có hai phần độc lập: `bai1-dot-product/` (bài chung) và `bai2-huffman/` (chủ đề 11). Mỗi phần có tag riêng.

| Tag | Phần | Khi nào | Điều kiện |
|---|---|---|---|
| `bai1-v1.0` | Bài 1 | **Đóng băng mã bài 1** | Pass `scripts/run_tests.sh` (cả sanitizer); từ đây chỉ sửa lỗi đúng/sai |
| `v0.1` | Bài 2 | Bản tuần tự xong | Pass test biên + round-trip, CLI chung chạy được |
| `v0.2` | Bài 2 | Song song đầy đủ | Pass test với 1,2,4,8 thread; TSan/ASan sạch |
| `v1.0` | Bài 2 | **Đóng băng mã bài 2** | Chạy lại toàn bộ Q01–Q18 trên đúng tag; từ đây chỉ sửa lỗi đúng/sai |
| `bai1-v1.0.x`, `v1.0.x` | Mỗi bài | Sửa lỗi sau đóng băng | Báo TV3 chạy lại các cấu hình benchmark bị ảnh hưởng |

Benchmark chính thức chỉ chạy trên tag đóng băng của bài đó (`run_bench.py --require-tag bai1-v1.0` hoặc `--require-tag v1.0`
sẽ từ chối nếu HEAD không đúng tag). (Tên tag bài 2 giữ `v0.1/v0.2/v1.0` cho khớp bảng kế hoạch; nếu nhóm muốn đổi thành
`bai2-v…` thì sửa cả bảng kế hoạch và các script.)

```bash
git tag -a bai1-v1.0 -m "Bài 1 đóng băng"
git push origin bai1-v1.0
```

## 4. Trung thực dữ liệu
- Số liệu, biểu đồ, log trong `results/` phải do nhóm **tự chạy** bằng script trong kho; kèm `results/env.json`.
- Cấm tạo/chỉnh số liệu, biểu đồ, log, trích dẫn giả — kể cả khi dùng AI.
- Dữ liệu lớn không commit; chỉ commit script sinh hoặc liên kết tải (ghi trong [THIRD_PARTY.md](THIRD_PARTY.md)).

## 5. Hỏi đáp chéo
Mỗi thành viên phải giải thích được mọi dòng mã của CẢ HAI bài (kể cả phần do AI gợi ý hoặc mã đã có sẵn đưa vào khung). Trước khi nộp, tập dượt hỏi đáp chéo ít nhất 2 lần (checklist Z09 trong bảng kế hoạch).
