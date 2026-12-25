# Nhắc điền báo cáo hằng ngày

Hiện cửa sổ cảnh báo chữ lớn kèm thông báo desktop khi tới giờ điền báo cáo tab **OJT Batch5**.
Dành cho Linux có systemd (làm trên Ubuntu 24.04, GNOME). Không chạy trên Windows/macOS.

| Báo cáo | Còn 10 phút | Còn 5 phút | Chốt |
|---|---|---|---|
| 9h30: kế hoạch hôm nay | 09:50 | 09:55 | 10:00 |
| 14h: sáng đã làm, chiều sẽ làm | 13:50 | 13:55 | 14:00 |
| 18h: chiều đã làm | 17:50 | 17:55 | 18:00 |

Lần nhắc còn 5 phút hiện màu đỏ.
Thứ 2 đến thứ 7, nghỉ 01/01/2027, hết ngày 30/01/2027 thì tự ngừng nhắc.
Mở máy muộn mà chưa quá giờ chốt thì vẫn được nhắc. Công cụ chỉ nhắc, không tự điền
và không biết bạn đã điền hay chưa.

## Cài

Chạy một lệnh, không cần sudo:

```bash
git clone https://github.com/NganConDev/daily-report-reminder.git && bash daily-report-reminder/install.sh
```

Lịch đã có sẵn, không phải cấu hình gì. Cài xong xoá thư mục clone cũng được.

```bash
python3 ~/.local/share/daily-report-reminder/notify.py --demo   # bắn thử
python3 ~/.local/share/daily-report-reminder/notify.py --list   # lịch hôm nay
```

## Đổi lịch

Lịch chung nằm trong `config.json` của repo. Khi repo có lịch mới, mỗi người chạy
`git pull && bash install.sh` trong thư mục clone (hoặc clone lại).
`remind_before_minutes`: nhắc trước giờ chốt bao nhiêu phút.
`days`: 1 là thứ 2, 7 là chủ nhật. `skip_dates`: ngày nghỉ. `until`: ngày cuối còn nhắc.
`url`: link sheet, điền vào thì link hiện trong thông báo.

## Gỡ

```bash
bash daily-report-reminder/install.sh uninstall
```

Không thấy nhắc: `systemctl --user status daily-report-reminder.timer` và
`journalctl --user -u daily-report-reminder -n 20`.
