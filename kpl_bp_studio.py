"""Desktop entry point for the packaged KPL BP Studio executable."""
from __future__ import annotations

import multiprocessing
import os
import sys
import traceback
from pathlib import Path


def _prepare_startup_log() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "KPLBPStudio" / "logs"
    base.mkdir(parents=True, exist_ok=True)
    log_path = base / "startup.log"
    # PyInstaller's windowed build has no console streams. Route all print and
    # traceback output to a durable log so desktop startup failures are visible.
    if sys.stdout is None or sys.stderr is None:
        log = open(log_path, "a", encoding="utf-8", buffering=1)
        if sys.stdout is None:
            sys.stdout = log
        if sys.stderr is None:
            sys.stderr = log
    return log_path


if __name__ == "__main__":
    multiprocessing.freeze_support()
    log_path = _prepare_startup_log()
    if "--desktop" not in sys.argv and "--browser" not in sys.argv and "--open" not in sys.argv:
        sys.argv.append("--desktop")
    try:
        from server import main

        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:
        traceback.print_exc()
        try:
            import ctypes

            ctypes.windll.user32.MessageBoxW(
                None,
                f"KPL BP Studio 启动失败：\n{exc}\n\n日志：{log_path}",
                "KPL BP Studio",
                0x10,
            )
        except Exception:
            pass
        raise
