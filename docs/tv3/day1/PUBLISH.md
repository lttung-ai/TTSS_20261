# Trạng thái đưa công việc ngày 1 lên GitHub

**Đã công bố ngày 16/12/2026:** [PR nháp #73](https://github.com/lttung-ai/TTSS_20261/pull/73), từ `codex/tv3-day1` vào `main`, tác giả `TrTung208`. Đã xác minh `isDraft=true`, `state=OPEN`, `mergeable=MERGEABLE`. Chưa merge và chưa có nghiệm thu của thành viên khác.

Các thay đổi nằm trên nhánh `codex/tv3-day1`, tác giả Trần Thanh Tùng, GitHub `TrTung208`, dùng email công khai `199340318+TrTung208@users.noreply.github.com`. Nhánh được tạo từ `main` của kho lttung-ai/TTSS_20261; không thay đổi nhánh main hoặc các tag bàn giao.

Trong phiên chuẩn bị ngày 1, Git HTTPS trên máy chưa đăng nhập; kết nối GitHub trong ứng dụng trả HTTP 403 khi ghi. Sau khi người dùng đăng nhập GitHub CLI, đã xác minh đúng `TrTung208`. GitHub tiếp tục chặn GH007 vì email commit riêng tư; hai commit chưa công bố được dựng lại với địa chỉ noreply của cùng tài khoản. Bản cũ chỉ giữ trên nhánh sao lưu cục bộ `codex/tv3-day1-before-email-fix` và không được push.

## Đồng bộ các cập nhật sau này

GitHub CLI đã đăng nhập đúng tài khoản TV3 và Git đã push thành công. Từ gốc checkout, kiểm tra rồi đẩy các commit bổ sung lên cùng nhánh:

```bash
git status --short
git log -2 --format='%h %an <%ae> %s'
git push -u origin codex/tv3-day1
```

PR nháp đã có; không tạo PR trùng. Các commit bổ sung trên nhánh tự xuất hiện trong PR #73. Nội dung đã chuẩn bị ở [PR_DRAFT.md](PR_DRAFT.md); mô tả trên PR được trình bày theo mẫu của kho. Chưa gửi yêu cầu review riêng trên GitHub. Không dùng `--force`, không gắn tag `v1.0` cho phần việc ngày 1.

Các lỗi xác thực và GH007 khi push đã được xử lý. Kết nối ứng dụng từng trả 403; việc công bố lần này dùng GitHub CLI đã được người dùng đăng nhập. Phạm vi vẫn chỉ là ngày 1.
