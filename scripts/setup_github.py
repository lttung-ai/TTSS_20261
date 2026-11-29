#!/usr/bin/env python3
"""Tạo label, milestone và issue trên GitHub từ scripts/issues.csv
(13 nhiệm vụ bài 1 + 53 nhiệm vụ bài 2 theo bảng kế hoạch v2).

Chạy MỘT lần bởi TV1, trong thư mục kho đã `git clone`, sau khi đã `gh auth login`:
  python3 scripts/setup_github.py --dry-run                  # xem trước, không gọi GitHub
  python3 scripts/setup_github.py --start 2026-12-01         # tạo thật; --start = ngày 1 của kế hoạch (đặt hạn milestone)

Chạy lại an toàn: bỏ qua label/milestone/issue đã tồn tại (so theo tên/tiêu đề).
Gán người thực hiện: dùng --assignees TV1=user1,TV2=user2,TV3=user3 (tùy chọn, tên GitHub).
Yêu cầu: GitHub CLI `gh` (https://cli.github.com).
"""
import argparse
import csv
import datetime as dt
import json
import os
import subprocess
import sys

GATES = {  # tên milestone, ngày kết thúc theo kế hoạch (G0–G5: bài 2; B1: bài 1)
    "G0": ("G0 — Khởi động", 3),
    "G1": ("G1 — Thiết kế & prototype", 7),
    "G2": ("G2 — Baseline tuần tự & hạ tầng đo", 14),
    "G3": ("G3 — Song song đúng & đóng băng v1.0", 21),
    "G4": ("G4 — Benchmark, khảo sát & báo cáo", 28),
    "G5": ("G5 — Nộp & bảo vệ", 31),
    "B1": ("Bài 1 — Tích vô hướng", None),   # bài chung: chưa có lịch cố định trong bảng kế hoạch
}
LABELS = [("P0", "d73a4a", "Ưu tiên cao"), ("P1", "fbca04", "Ưu tiên thường"),
          ("tv1", "0e8a16", "TV1"), ("tv2", "1d76db", "TV2"), ("tv3", "5319e7", "TV3"),
          ("review", "c5def5", "Cần review"), ("bug", "b60205", "Lỗi"), ("blocked", "000000", "Đang bị chặn")]
LABELS += [(f"Y{i:02d}", "ededed", f"Yêu cầu Y{i:02d} của bảng kế hoạch") for i in range(1, 13)]
LABELS += [(f"week-{i}", "bfdadc", f"Tuần {i}") for i in range(1, 5)] + [("final", "bfdadc", "Chặng cuối")]
LABELS += [("bai1", "f9d0c4", "Bài 1: tích vô hướng"), ("bai2", "c2e0c6", "Bài 2: Huffman (chủ đề 11)")]


def gh(args, dry, capture=True):
    if dry:
        print("  $ gh " + " ".join(args))
        return ""
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  gh {' '.join(args[:3])}… lỗi: {r.stderr.strip()}", file=sys.stderr)
        return None
    return r.stdout


def short(text, n=80):
    text = text.strip().replace("\n", " ")
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0]
    return cut + "…"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "issues.csv"))
    ap.add_argument("--start", help="ngày 1 của kế hoạch, YYYY-MM-DD (đặt hạn milestone)")
    ap.add_argument("--assignees", default="", help="TV1=user1,TV2=user2,TV3=user3")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    assignee = dict(x.split("=", 1) for x in a.assignees.split(",") if "=" in x)
    start = dt.date.fromisoformat(a.start) if a.start else None
    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    if not a.dry_run:
        try:
            subprocess.run(["gh", "--version"], capture_output=True, check=True)
        except (FileNotFoundError, subprocess.CalledProcessError):
            sys.exit("Không thấy GitHub CLI `gh`. Cài đặt rồi `gh auth login`, hoặc chạy với --dry-run.")

    print("== Label")
    for name, color, desc in LABELS:
        gh(["label", "create", name, "--color", color, "--description", desc, "--force"], a.dry_run)

    print("== Milestone")
    existing_ms = set()
    if not a.dry_run:
        out = gh(["api", "repos/{owner}/{repo}/milestones?state=all&per_page=100", "--paginate"], False)
        if out:
            try: existing_ms = {m["title"] for m in json.loads(out)}
            except json.JSONDecodeError: pass
    for key, (title, end_day) in GATES.items():
        if title in existing_ms:
            print(f"  (đã có) {title}"); continue
        desc = f"Cổng {key} theo bảng kế hoạch (kết thúc ngày {end_day})" if end_day else "Các nhiệm vụ bài chung (tích vô hướng)"
        args = ["api", "repos/{owner}/{repo}/milestones", "-f", f"title={title}", "-f", f"description={desc}"]
        if start and end_day:
            due = start + dt.timedelta(days=end_day - 1)
            args += ["-f", f"due_on={due.isoformat()}T23:59:59Z"]
        gh(args, a.dry_run)

    print("== Issue")
    existing = set()
    if not a.dry_run:
        out = gh(["issue", "list", "--state", "all", "--limit", "1000", "--json", "title"], False)
        if out:
            existing = {i["title"] for i in json.loads(out)}
    created = 0
    for r in rows:
        title = f"[{r['id']}] {short(r['content'])}"
        if title in existing:
            print(f"  (đã có) {title}"); continue
        when = f"**Thời gian:** {r['week']}, ngày {r['day_from']}–{r['day_to']} (tính từ ngày 1 của kế hoạch)\n" if r["day_from"] else ""
        part_name = "Bài 1 — tích vô hướng" if r["part"] == "bai1" else "Bài 2 — Huffman (chủ đề 11)"
        body = (
            f"**Phần:** {part_name}   **Mã:** {r['id']}   **Thành viên:** {r['member']}   **Yêu cầu:** {r['y'] or '—'}   **Ưu tiên:** {r['priority']}\n"
            f"{when}"
            f"**Người review:** {r['reviewer']}   **Phối hợp:** {r['collab'] or '—'}\n\n"
            f"## Nội dung\n{r['content']}\n\n"
            f"## Đầu ra / bằng chứng cần bàn giao\n{r['output']}\n\n"
            f"## Điều kiện hoàn thành\n- [ ] Đúng yêu cầu, có commit/PR liên kết issue (`Closes #...`)\n"
            f"- [ ] {r['reviewer']} review PASS\n- [ ] Có minh chứng (file/log/link) như mục trên\n"
            f"- [ ] Mã do AI gợi ý (nếu có) đã ghi vào AI_USAGE.md\n\n"
            f"_Nguồn: scripts/issues.csv (bài 2 lấy từ bảng kế hoạch Progress_Tracker v2, sheet Nhiem_vu)._\n"
        )
        labels = [r["priority"], r["member"].lower(), r["part"]]
        if r["y"]: labels.append(r["y"])
        if r["gate"] == "G5": labels.append("final")
        elif r["week"]: labels.append(f"week-{r['week'].split()[-1]}")
        args = ["issue", "create", "--title", title, "--body", body, "--label", ",".join(labels),
                "--milestone", GATES[r["gate"]][0]]
        if r["member"] in assignee:
            args += ["--assignee", assignee[r["member"]]]
        if a.dry_run:
            print(f"  [dry-run] {title}   labels={','.join(labels)}  milestone={GATES[r['gate']][0]}")
        else:
            if gh(args, False) is not None:
                created += 1
                print(f"  tạo: {title}")
    print(f"Xong. {'(dry-run) ' if a.dry_run else ''}Issue mới: {created if not a.dry_run else len(rows)}")


if __name__ == "__main__":
    main()
