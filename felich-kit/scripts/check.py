"""Secret scan + project checks (Node, Rust, Go, Python). --all scans every tracked file (CI)."""
import json, re, shutil, subprocess, sys
from pathlib import Path

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, check=True).stdout

def run_step(cmd, label, ok_codes=(0,)):
    if subprocess.run(cmd).returncode not in ok_codes:
        sys.exit("GAGAL: " + label)

every = "--all" in sys.argv
cmd = ["ls-files", "-z"] if every else ["diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"]
files = [f for f in git(*cmd).decode().split("\0") if f]
secret = re.compile(r"AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_\-]{35}|sk-[A-Za-z0-9_\-]{20,}|gh[pousr]_[A-Za-z0-9]{36}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
bad = []
for f in files:
    name = Path(f).name
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        bad.append(f + " (file env)")
        continue
    text = git("show", ":" + f).decode("utf-8", "ignore")
    if secret.search(text):
        bad.append(f + " (kemungkinan secret)")
if bad:
    sys.exit("DIBLOKIR:\n" + "\n".join(bad))

if Path("package.json").exists():
    scripts = json.loads(Path("package.json").read_text(encoding="utf-8")).get("scripts", {})
    pm = "pnpm" if Path("pnpm-lock.yaml").exists() else "bun" if Path("bun.lock").exists() or Path("bun.lockb").exists() else "npm"
    exe = shutil.which(pm) or sys.exit(pm + " tidak ditemukan")
    for s in ["lint", "typecheck", "test"] + (["build"] if every else []):
        if s in scripts:
            run_step([exe, "run", s], s)

if Path("Cargo.toml").exists():
    cargo = shutil.which("cargo") or sys.exit("cargo tidak ditemukan")
    run_step([cargo, "fmt", "--all", "--", "--check"], "cargo fmt")
    run_step([cargo, "clippy", "--all-targets", "--", "-D", "warnings"], "cargo clippy")
    run_step([cargo, "test"], "cargo test")
    if every:
        run_step([cargo, "build"], "cargo build")

if Path("go.mod").exists():
    go = shutil.which("go") or sys.exit("go tidak ditemukan")
    run_step([go, "vet", "./..."], "go vet")
    run_step([go, "test", "./..."], "go test")
    if every:
        run_step([go, "build", "./..."], "go build")

if Path("pyproject.toml").exists() or Path("requirements.txt").exists():
    ruff = shutil.which("ruff") or sys.exit("GAGAL: ruff tidak ditemukan (install: pip install ruff)")
    run_step([ruff, "check", "."], "ruff check")
    pytest = shutil.which("pytest") or sys.exit("GAGAL: pytest tidak ditemukan (install: pip install pytest)")
    run_step([pytest], "pytest", ok_codes=(0, 5))

print("Cek lolos.")
