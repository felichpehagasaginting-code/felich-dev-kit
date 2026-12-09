# Felich Dev Kit

## Pasang ke project
    python install.py /path/ke/project
File yang sudah ada tidak ditimpa. Kalau project sudah punya AGENTS.md atau CLAUDE.md, gabungkan manual.

Perbarui skill, template, check.py, hook & CI di project lama tanpa menimpa PROJECT.md / HANDOFF.md / AGENTS.md:
    python install.py --update /path/ke/project

Aktifkan pre-commit hook setelah `git init`:
    python install.py --hook /path/ke/project

## Tes dev kit
    python -m unittest discover -s tests -v

## Pakai
1. Buka project di T3 Code, pilih provider.
2. Tes: "Skill apa saja yang kamu baca untuk bikin halaman login?"
3. Kasih task pakai docs/templates/TASK.md. Task kecil cukup satu kalimat.

Prompt project baru:
> Ini task L. Baca AGENTS.md, buat docs/spec.md untuk <ide>, tanya yang belum jelas, jangan coding dulu.

Review silang: setelah satu model selesai, minta model lain: "Review diff ini pakai kit-ship dan kit-security. Cari yang salah."

## Rawat
AI mengulang kesalahan? Tambah satu baris aturan di skill terkait. Jangan biarkan AGENTS.md membengkak.

## Pengaman
- Isi PROJECT.md dulu (atau minta AI mengisinya).
- Pre-commit memblokir file .env dan pola API key umum, lalu menjalankan lint, typecheck, test. Scan ini sederhana, bukan jaminan.
- Permission: .claude/settings.json (Claude Code) dan opencode.json (OpenCode). Untuk Codex dan Antigravity, atur mode approval/sandbox di setting masing-masing.
- Aturan permission berbasis pola bisa dilewati; tetap baca command sebelum approve.
