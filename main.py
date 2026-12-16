"""Khởi chạy giao diện bằng đúng môi trường Python đang dùng."""
from pathlib import Path
import subprocess
import sys


def main() -> int:
    app = Path(__file__).resolve().parent / "ui" / "app.py"
    command = [sys.executable, "-X", "utf8", "-m", "streamlit", "run", str(app)]
    try:
        return subprocess.call([*command, *sys.argv[1:]])
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
