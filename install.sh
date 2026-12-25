#!/usr/bin/env bash
# bash install.sh | bash install.sh uninstall   (không cần sudo)
set -euo pipefail
SRC=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
NAME=daily-report-reminder
DEST="$HOME/.local/share/$NAME"
UNITS="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
[[ $(id -u) != 0 ]] || { echo 'Đừng chạy bằng sudo/root.' >&2; exit 1; }

if [[ "${1:-}" == uninstall ]]; then
  systemctl --user disable --now "$NAME.timer" || true
  rm -f -- "$UNITS/$NAME.timer" "$UNITS/$NAME.service"
  rm -f -- "$DEST"/{notify.py,config.json,config.json.bak,last.json}
  rmdir -- "$DEST" 2>/dev/null || true
  systemctl --user daemon-reload
  echo 'Đã gỡ.'; exit 0
fi
[[ $# == 0 ]] || { echo 'Dùng: bash install.sh [uninstall]' >&2; exit 2; }

[[ -x /usr/bin/python3 ]] || { echo 'Thiếu python3: sudo apt install python3' >&2; exit 1; }
command -v notify-send >/dev/null || { echo 'Thiếu notify-send: sudo apt install libnotify-bin' >&2; exit 1; }
command -v zenity >/dev/null || echo 'Chưa có zenity nên chỉ hiện thông báo nhỏ. Muốn cửa sổ to: sudo apt install zenity' >&2
mkdir -p "$DEST" "$UNITS"
install -m 644 "$SRC"/notify.py "$DEST/"
# Lịch chung của team nằm trong repo; bản đã sửa tay được giữ lại thành config.json.bak
if [[ -e "$DEST/config.json" ]] && ! cmp -s "$SRC/config.json" "$DEST/config.json"; then
  cp -- "$DEST/config.json" "$DEST/config.json.bak"
  echo "Đã thay lịch cũ, bản cũ ở: $DEST/config.json.bak"
fi
install -m 644 "$SRC/config.json" "$DEST/"
install -m 644 "$SRC/$NAME".{service,timer} "$UNITS/"
systemctl --user daemon-reload
systemctl --user enable --now "$NAME.timer"
echo 'Đã cài. Lịch nhắc hôm nay:'
/usr/bin/python3 "$DEST/notify.py" --list
echo "Bắn thử: python3 $DEST/notify.py --demo"
