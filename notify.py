#!/usr/bin/python3
"""Nhắc điền báo cáo hằng ngày theo config.json. --list: lịch hôm nay, --demo: bắn thử."""
import json
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
STATE = HERE / "last.json"
SOUNDS = Path("/usr/share/sounds/freedesktop/stereo")


def show(title, body, minutes, last):
    """`minutes`: còn bao lâu tới giờ chốt. `last`: lần nhắc cuối, dùng icon đỏ và âm báo thức."""
    subprocess.run(["notify-send", "-u", "critical", "-a", "Báo cáo hằng ngày",
                    "-i", "dialog-error" if last else "dialog-warning",
                    f"CÒN {minutes} PHÚT ĐIỀN BÁO CÁO!", escape(f"{title}\n{body}")], check=True)
    sound = SOUNDS / ("alarm-clock-elapsed.oga" if last else "complete.oga")
    player = shutil.which("pw-play") or shutil.which("paplay")
    if player and sound.exists():
        try:
            subprocess.run([player, str(sound)], timeout=8, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            pass


def alarms(cfg, day):
    """[(giờ nhắc, hết lượt nhắc, hạn chót, tiêu đề, nội dung)] của một ngày."""
    if (day.isoweekday() not in cfg["days"] or day.isoformat() in cfg.get("skip_dates", [])
            or (cfg.get("until") and day > date.fromisoformat(cfg["until"]))):
        return []
    before = sorted(set(cfg["remind_before_minutes"]), reverse=True)
    out = []
    for r in cfg["reports"]:
        end = datetime.combine(day, datetime.strptime(r["deadline"], "%H:%M").time())
        body = (f'Quá {end:%H:%M} chưa điền là bị ghi Trống!\nĐiền tab {cfg["sheet"]}: {r["fields"]}'
                + (f'\n{cfg["url"]}' if cfg.get("url") else ""))
        times = [end - timedelta(minutes=m) for m in before]
        for at, close in zip(times, times[1:] + [end]):
            out.append((at, close, end, r["title"], body))
    return sorted(out)


def due(items, last, now):
    """Các lần nhắc đến giờ từ `last` tới `now`. Mở máy muộn vẫn được nhắc nếu chưa quá hạn, mỗi báo cáo một lần."""
    return [a for a in items if last < a[0] and a[0] <= now < a[1]]


def main():
    cfg = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    now = datetime.now()
    if "--demo" in sys.argv:
        before = sorted(set(cfg["remind_before_minutes"]), reverse=True)
        for m in before:
            show(cfg["reports"][0]["title"], "Đây là bản xem thử", m, last=m == before[-1])
        return
    today = alarms(cfg, now.date())
    if "--list" in sys.argv:
        for at, _, end, title, _ in today:
            print(f"{at:%H:%M}  còn {(end - at).seconds // 60} phút  {title}")
        if not today:
            print("Hôm nay không có lịch nhắc.")
        return
    try:
        last = datetime.fromisoformat(json.loads(STATE.read_text()))
    except (OSError, ValueError, TypeError):
        last = datetime.combine(now.date(), datetime.min.time())
    STATE.write_text(json.dumps(now.isoformat()))
    for _, close, end, title, body in due(today, last, now):
        show(title, body, max(1, round((end - now).total_seconds() / 60)), last=close == end)


if __name__ == "__main__":
    main()
