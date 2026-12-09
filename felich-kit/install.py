import argparse, shutil, subprocess, sys
from pathlib import Path

UPDATABLE_PREFIXES = (
    (".agents", "skills"),
    ("docs", "templates"),
)
UPDATABLE_FILES = {
    ("scripts", "check.py"),
    (".githooks", "pre-commit"),
    (".github", "workflows", "ci.yml"),
}


def is_updatable(rel: Path) -> bool:
    parts = rel.parts
    if parts in UPDATABLE_FILES:
        return True
    return any(parts[: len(p)] == p for p in UPDATABLE_PREFIXES)


def copy_file(a: Path, b: Path, dst: Path, overwrite: bool = False) -> None:
    if b.exists():
        if b.read_bytes() == a.read_bytes():
            return
        if not overwrite:
            print("TIDAK ditimpa, bandingkan manual:", b.relative_to(dst))
            return
        shutil.copy2(a, b)
        print("Diperbarui:", b.relative_to(dst))
        return
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(a, b)


def setup_hook(src: Path, dst: Path) -> bool:
    def git(*a: str):
        return subprocess.run(["git", "-C", str(dst), *a], capture_output=True, text=True)

    if git("rev-parse", "--git-dir").returncode:
        print("Belum repo git. Jalankan git init, lalu: python install.py --hook", dst)
        return False
    current_hooks = git("config", "core.hooksPath").stdout.strip()
    if current_hooks == ".githooks":
        print("Pre-commit sudah aktif.")
        return True
    if current_hooks or (dst / ".git/hooks/pre-commit").exists():
        print("Sudah ada git hook. Gabungkan scripts/check.py secara manual.")
        return False
    dst_hook = dst / ".githooks" / "pre-commit"
    src_hook = src / ".githooks" / "pre-commit"
    if not dst_hook.exists():
        print("File .githooks/pre-commit belum ada di target.")
        return False
    if dst_hook.read_bytes() != src_hook.read_bytes():
        print("DIBLOKIR: .githooks/pre-commit berbeda dari versi kit; tidak diaktifkan otomatis demi keamanan.")
        return False
    git("config", "core.hooksPath", ".githooks")
    git("add", "--chmod=+x", ".githooks/pre-commit")
    print("Pre-commit aktif.")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Pasang atau perbarui felich-kit ke folder project.")
    parser.add_argument("target", type=Path, help="Path ke folder project target")
    parser.add_argument(
        "--update",
        action="store_true",
        help="Perbarui skills, templates, check.py, hook & CI tanpa menimpa PROJECT.md/HANDOFF.md/AGENTS.md",
    )
    parser.add_argument(
        "--hook",
        action="store_true",
        help="Hanya aktifkan git pre-commit hook (.githooks) di repo target",
    )
    args = parser.parse_args()

    if not args.target.is_dir():
        sys.exit("Pakai: python install.py [--update | --hook] /path/ke/project")

    src, dst = Path(__file__).resolve().parent, args.target.resolve()

    if args.hook:
        setup_hook(src, dst)
        return

    for f in src.rglob("*"):
        rel = f.relative_to(src)
        if f.is_file() and str(rel) not in ("install.py", "README.md"):
            overwrite = args.update and is_updatable(rel)
            copy_file(f, dst / rel, dst, overwrite=overwrite)
            if rel.parts[:2] == (".agents", "skills"):
                copy_file(f, dst / ".claude" / Path(*rel.parts[1:]), dst, overwrite=overwrite)

    setup_hook(src, dst)
    print("Selesai.")


if __name__ == "__main__":
    main()
