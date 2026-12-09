"""Auto-install felich-kit into any new project folder created in F:\\Projects."""
import argparse
import ctypes
import logging
import os
import re
import subprocess
import sys
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KIT_INSTALLER = BASE_DIR / "felich-kit" / "install.py"
DEFAULT_WATCH_DIR = BASE_DIR.parent
LOG_FILE = BASE_DIR / "watcher.log"

EXPLORER_NEW_FOLDER_RE = re.compile(r"^New folder( \(\d+\))?$", re.IGNORECASE)
IGNORED_NAMES = {BASE_DIR.name, "node_modules", "__pycache__", "venv", ".venv"}


def setup_logger() -> logging.Logger:
    logger = logging.getLogger("felich_watcher")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = RotatingFileHandler(LOG_FILE, maxBytes=512 * 1024, backupCount=1, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        logger.addHandler(handler)
    return logger


def acquire_single_instance_mutex(name: str = "Local\\FelichKitProjectWatcher"):
    """Prevent duplicate watcher processes on Windows using a named mutex."""
    if sys.platform != "win32":
        return None
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.CreateMutexW(None, False, name)
    if not handle:
        return None
    if kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        kernel32.CloseHandle(handle)
        sys.exit(0)
    return handle


def should_ignore(name: str) -> bool:
    if name in IGNORED_NAMES:
        return True
    if name.startswith((".", "$")):
        return True
    if EXPLORER_NEW_FOLDER_RE.match(name):
        return True
    return False


def scan_dirs(watch_dir: Path) -> set[str]:
    try:
        return {entry.name for entry in os.scandir(watch_dir) if entry.is_dir(follow_symlinks=False)}
    except OSError:
        return set()


def _python_exe() -> str:
    python_exe = sys.executable
    if sys.platform == "win32" and python_exe.lower().endswith("pythonw.exe"):
        candidate = Path(python_exe).with_name("python.exe")
        if candidate.exists():
            return str(candidate)
    return python_exe


def _run_installer(args: list[str]) -> subprocess.CompletedProcess:
    kwargs = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
    return subprocess.run(
        [_python_exe(), str(KIT_INSTALLER), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        **kwargs,
    )


def wait_for_git_unlock(target_dir: Path, timeout: float = 10.0) -> None:
    """Wait briefly if a git operation (e.g. clone) currently holds a lock."""
    git_dir = target_dir / ".git"
    if not git_dir.is_dir():
        return
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not (git_dir / "index.lock").exists() and not (git_dir / "HEAD.lock").exists():
            return
        time.sleep(0.25)


def is_cloned_repo(target_dir: Path) -> bool:
    """Detect repos created via git clone (have a configured remote) so we don't touch third-party clones."""
    if not (target_dir / ".git").exists():
        return False
    kwargs = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
    res = subprocess.run(
        ["git", "-C", str(target_dir), "remote"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        **kwargs,
    )
    return res.returncode == 0 and bool(res.stdout.strip())


def install_kit(target_dir: Path, logger: logging.Logger) -> bool:
    result = _run_installer([str(target_dir)])
    output = (result.stdout + "\n" + result.stderr).strip()
    if result.returncode == 0:
        logger.info("Installed felich-kit into %s | %s", target_dir, output.replace("\n", " ; "))
        return "Pre-commit aktif." in output or "Pre-commit sudah aktif." in output
    logger.error("Failed installing into %s (code %d) | %s", target_dir, result.returncode, output)
    return False


def activate_hook(target_dir: Path, logger: logging.Logger) -> None:
    result = _run_installer(["--hook", str(target_dir)])
    output = (result.stdout + "\n" + result.stderr).strip()
    if result.returncode == 0:
        logger.info("Activated git hook in %s | %s", target_dir, output.replace("\n", " ; "))
    else:
        logger.error("Failed activating git hook in %s (code %d) | %s", target_dir, result.returncode, output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Watch a projects folder and auto-install felich-kit.")
    parser.add_argument("--watch", type=Path, default=DEFAULT_WATCH_DIR, help="Directory to watch")
    parser.add_argument("--interval", type=float, default=2.0, help="Polling interval in seconds")
    parser.add_argument("--debounce", type=float, default=2.0, help="Debounce delay in seconds for new folders")
    parser.add_argument("--once", action="store_true", help="Run one check cycle after delay (for testing)")
    args = parser.parse_args()

    watch_dir = args.watch.resolve()
    if not watch_dir.is_dir():
        sys.exit(f"Watch directory does not exist: {watch_dir}")
    if not KIT_INSTALLER.is_file():
        sys.exit(f"Installer not found: {KIT_INSTALLER}")

    _mutex = None if (args.once or watch_dir != DEFAULT_WATCH_DIR.resolve()) else acquire_single_instance_mutex()
    logger = setup_logger()
    seen = scan_dirs(watch_dir)
    pending_hooks: set[str] = set()
    logger.info("Watcher started on %s (%d existing folders ignored)", watch_dir, len(seen))

    while True:
        time.sleep(args.interval)
        current = scan_dirs(watch_dir)
        new_names = sorted(current - seen)

        for name in new_names:
            if should_ignore(name):
                continue

            target = watch_dir / name
            if args.debounce > 0:
                time.sleep(args.debounce)
            if not target.is_dir():
                continue

            seen.add(name)
            wait_for_git_unlock(target)
            if is_cloned_repo(target):
                logger.info("Skipped cloned repo %s (has git remote)", target)
                continue
            hook_active = install_kit(target, logger)
            if not hook_active:
                pending_hooks.add(name)

        # Auto-activate .githooks once git init is run in a newly installed project.
        for name in list(pending_hooks):
            target = watch_dir / name
            if not target.is_dir():
                pending_hooks.discard(name)
                continue
            if (target / ".git").is_dir() and (target / ".githooks" / "pre-commit").is_file():
                activate_hook(target, logger)
                pending_hooks.discard(name)

        # Forget deleted folders so recreating the same name later still triggers install.
        seen.intersection_update(current)

        if args.once:
            break


if __name__ == "__main__":
    main()
