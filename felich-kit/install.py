import shutil, subprocess, sys
from pathlib import Path

if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
    sys.exit("Pakai: python install.py /path/ke/project")
src, dst = Path(__file__).resolve().parent, Path(sys.argv[1]).resolve()

def copy(a, b):
    if b.exists():
        if b.read_bytes() != a.read_bytes():
            print("TIDAK ditimpa, bandingkan manual:", b.relative_to(dst))
        return
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(a, b)

for f in src.rglob("*"):
    rel = f.relative_to(src)
    if f.is_file() and str(rel) not in ("install.py", "README.md"):
        copy(f, dst / rel)
        if rel.parts[:2] == (".agents", "skills"):
            copy(f, dst / ".claude" / Path(*rel.parts[1:]))

def git(*a):
    return subprocess.run(["git", "-C", str(dst), *a], capture_output=True, text=True)

if git("rev-parse", "--git-dir").returncode:
    print("Belum repo git. Jalankan git init, lalu: git config core.hooksPath .githooks")
elif git("config", "core.hooksPath").stdout.strip() or (dst / ".git/hooks/pre-commit").exists():
    print("Sudah ada git hook. Gabungkan scripts/check.py secara manual.")
else:
    git("config", "core.hooksPath", ".githooks")
    git("add", "--chmod=+x", ".githooks/pre-commit")
    print("Pre-commit aktif.")
print("Selesai.")
