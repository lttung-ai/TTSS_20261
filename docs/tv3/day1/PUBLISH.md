# Trạng thái đưa công việc ngày 1 lên GitHub

Các thay đổi nằm trên nhánh `codex/tv3-day1`, tác giả Trần Thanh Tùng, GitHub `TrTung208`, dùng email công khai `199340318+TrTung208@users.noreply.github.com`. Nhánh được tạo từ `main` của kho lttung-ai/TTSS_20261; không thay đổi nhánh main hoặc các tag bàn giao.

Trong phiên chuẩn bị ngày 1, Git HTTPS trên máy chưa đăng nhập; kết nối GitHub trong ứng dụng trả HTTP 403 khi ghi. Sau khi người dùng đăng nhập GitHub CLI, đã xác minh đúng `TrTung208`. GitHub tiếp tục chặn GH007 vì email commit riêng tư; hai commit chưa công bố được dựng lại với địa chỉ noreply của cùng tài khoản. Bản cũ chỉ giữ trên nhánh sao lưu cục bộ `codex/tv3-day1-before-email-fix` và không được push.

## Sau khi có quyền ghi

Đăng nhập Git HTTPS/SSH bằng tài khoản của TV3 hoặc kết nối lại GitHub với quyền ghi kho. Sau đó, từ gốc checkout:

```bash
git status --short
git log -2 --format='%h %an <%ae> %s'
git push -u origin codex/tv3-day1
```

Tạo pull request từ `codex/tv3-day1` vào `main`, chọn **Draft pull request** và dùng nội dung [PR_DRAFT.md](PR_DRAFT.md). Chỉ sau khi tạo thành công mới gửi yêu cầu review cho TV1/TV2. Không dùng `--force`, không gắn tag `v1.0` cho phần việc ngày 1.

Đây là phần còn bị chặn bởi xác thực/quyền ghi; các tệp, log, dữ liệu cục bộ và commit đã được chuẩn bị để review.
