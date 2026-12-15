# Claude Code `claude-work` di WSL Ubuntu + herdr

Catatan supaya profil **Work** Claude Code (login/settings/memory terpisah dari Personal)
bisa dipakai juga di **WSL Ubuntu** dan di dalam **herdr** (terminal workspace untuk AI agent).

Setup terakhir: 2026-12-14 (Claude Code 2.1.346, herdr 0.9.5, Ubuntu di WSL2, user `jaka-ubuntu`).

---

## Konsepnya

Claude Code memilih folder config lewat env var `CLAUDE_CONFIG_DIR`:

| Profil | Windows (PowerShell) | WSL Ubuntu |
|---|---|---|
| Personal | `~/.claude` → `C:\Users\feira\.claude` | `~/.claude` → `/home/jaka-ubuntu/.claude` |
| Work | `~/.claude-work` → `C:\Users\feira\.claude-work` | `~/.claude-work` → `/home/jaka-ubuntu/.claude-work` |

- Di **Windows**, `claude-work` / `claude-personal` adalah *function* di profil PowerShell
  (`C:\Users\feira\OneDrive\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1`).
- Di **WSL**, keduanya berupa *script* di `~/.local/bin` (bukan function/alias di `.bashrc`), supaya
  bisa dipanggil dari mana saja: shell interaktif, pane herdr, `wsl -e claude-work`, dll.
- Config WSL **terpisah** dari config Windows. Jangan arahkan `CLAUDE_CONFIG_DIR` di WSL ke
  `/mnt/c/Users/feira/.claude-work`: file `.claude.json` bisa rusak kalau Windows dan WSL menulis
  bersamaan, path di dalamnya path Windows, dan I/O lewat `/mnt/c` lambat.

---

## Langkah setup (kalau perlu diulang di laptop baru)

Semua perintah di bawah dijalankan **di dalam Ubuntu (WSL)**.

### 1. Install Claude Code (native installer)

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude --version          # binary ada di ~/.local/bin/claude
```

Pastikan `~/.local/bin` ada di PATH (`~/.bashrc` sudah punya `export PATH="$PATH:$HOME/.local/bin"`).

### 2. Buat launcher `claude-work` dan `claude-personal`

```bash
cat > ~/.local/bin/claude-work <<'EOF'
#!/usr/bin/env bash
# Claude Code - Work profile (login/settings/memory terpisah di ~/.claude-work)
export CLAUDE_CONFIG_DIR="$HOME/.claude-work"
exec "$HOME/.local/bin/claude" "$@"
EOF

cat > ~/.local/bin/claude-personal <<'EOF'
#!/usr/bin/env bash
# Claude Code - Personal profile (default ~/.claude)
unset CLAUDE_CONFIG_DIR
exec "$HOME/.local/bin/claude" "$@"
EOF

chmod +x ~/.local/bin/claude-work ~/.local/bin/claude-personal
```

> **Penting:** delimiter heredoc pakai **kutip** (`<<'EOF'`), supaya `$HOME` dan `"$@"` tidak
> ter-expand waktu file ditulis. Kalau tanpa kutip, isi script jadi `exec ".../claude" ""` dan
> muncul error `Input must be provided either through stdin or as a prompt argument when using --print`.
>
> Kalau script diedit dari Windows (lewat `\\wsl.localhost\Ubuntu\...`), permission execute bisa
> hilang. Jalankan `chmod +x` lagi.

`exec` dipakai supaya nama proses tetap `claude`. herdr mendeteksi agent dari prosesnya.

### 3. Bawa settings Work dari Windows (opsional)

```bash
mkdir -p ~/.claude-work
cp /mnt/c/Users/feira/.claude-work/settings.json ~/.claude-work/settings.json
```

Settings **Personal** Windows jangan dicopy langsung, karena berisi path `.cmd` Windows.
Versi WSL-nya ada di bagian **`claude` polos di WSL → CCR** di bawah.

### 4. Pasang integrasi herdr untuk Claude (status agent di sidebar herdr)

herdr menulis hook ke folder config Claude, dan mengikuti `CLAUDE_CONFIG_DIR`. Jadi pasang untuk **kedua** profil:

```bash
CLAUDE_CONFIG_DIR=$HOME/.claude-work herdr integration install claude   # Work
herdr integration install claude                                         # Personal
```

Hasilnya:
- `~/.claude-work/hooks/herdr-agent-state.sh`, plus hook `SessionStart` di `~/.claude-work/settings.json`
- `~/.claude/hooks/herdr-agent-state.sh`, plus hook di `~/.claude/settings.json`

Cek: `herdr integration status | grep claude` hanya menampilkan profil default (`~/.claude`).
Untuk Work, cek file `~/.claude-work/hooks/herdr-agent-state.sh`.

Kalau herdr di-update dan statusnya bilang integrasi *outdated*, ulangi kedua perintah di atas.

### 5. Login sekali per profil

```bash
claude-work        # lalu /login → pakai akun kerja (ioh)
claude-personal    # lalu /login → akun pribadi (kalau perlu)
```

Login WSL terpisah dari login Windows, jadi tetap harus login sekali di sini.

---

## `claude` polos di WSL → CCR + Ollama lokal (seperti di Windows)

Tujuannya: `claude` / `claude-personal` di WSL memakai model lokal lewat **CCR yang jalan di Windows**,
sedangkan `claude-work` tetap ke akun kerja (Anthropic). CCR dan Ollama **tidak** diinstall ulang di WSL.

```
WSL: claude ─► 127.0.0.1:3456 (CCR gateway di Windows) ─► CCR core :3457 ─► Ollama :11434 ─► qwen3-8b-32k
```

### a. WSL networking = mirrored (supaya `127.0.0.1` di WSL = `127.0.0.1` Windows)

Buat `C:\Users\feira\.wslconfig`:

```ini
[wsl2]
networkingMode=mirrored
```

Lalu restart WSL dari PowerShell: `wsl --shutdown`. Semua sesi WSL dan herdr ikut tertutup; buka lagi setelahnya.
Cek dari Ubuntu: `wslinfo --networking-mode` harus menampilkan `mirrored`.

> ⚠️ Menutup terminal Ubuntu **tidak** me-restart WSL. VM tetap hidup karena server herdr, systemd,
> dan Docker Desktop masih jalan, jadi modenya tetap `nat`. Wajib `wsl --shutdown` dari PowerShell.
> Bukti sudah restart: `uptime -s` di Ubuntu harus menunjukkan waktu **setelah** `.wslconfig` diubah.

> Mode default `nat` membuat `127.0.0.1` di WSL menunjuk ke WSL sendiri, sehingga CCR di Windows tidak terjangkau.

### b. Helper API key (pakai key profile CCR yang sama dengan Windows)

`~/.local/bin/ccr-api-key`:

```bash
#!/usr/bin/env bash
CMD=/mnt/c/Users/feira/AppData/Roaming/claude-code-router/bin/ccr-claude-code-api-key-default-claude-code.cmd
sed -n 's/^echo //p' "$CMD" | tr -d '\r'
```

Lalu `chmod +x ~/.local/bin/ccr-api-key`. Script ini membaca file `.cmd` Windows setiap kali dipanggil,
jadi kalau CCR membuat key baru, WSL ikut otomatis.

### c. `~/.claude/settings.json` di WSL (profil Personal/default)

Tambahkan (hook herdr yang sudah ada tetap dibiarkan):

```json
{
  "apiKeyHelper": "/home/jaka-ubuntu/.local/bin/ccr-api-key",
  "env": {
    "CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY": "1",
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:3456",
    "ANTHROPIC_API_BASE_URL": "http://127.0.0.1:3456",
    "CLAUDE_AGENT_API_BASE_URL": "http://127.0.0.1:3456",
    "ANTHROPIC_MODEL": "Ollama/qwen3-8b-32k",
    "CCR_CLAUDE_CODE_MODEL": "Ollama/qwen3-8b-32k"
  },
  "hasCompletedOnboarding": true
}
```

`claude-work` tidak terpengaruh, karena memakai `~/.claude-work/settings.json`.

### d. Pemakaian

1. Di **Windows**, jalankan Ollama dan `ccr start` (lihat `README_claude_local.md`).
   Port 3456 dan 3457 harus LISTENING.
2. Di WSL/herdr: cek `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3456/`. Kalau keluar angka HTTP apa pun (bukan `000`), CCR terjangkau.
3. Jalankan `claude` (atau `claude-personal`). Model yang dipakai adalah `Ollama/qwen3-8b-32k`.

| Gejala | Solusi |
|---|---|
| `ConnectionRefused` / `Unable to connect` ke `127.0.0.1:3456` | CCR di Windows belum jalan (`ccr start`), atau WSL belum mirrored (`wslinfo --networking-mode`). |
| Model menjawab "tidak bisa membaca file" | Konteks model terlalu kecil. Pakai varian 32k (lihat `README_claude_local.md` §2). |
| `401` / key ditolak | Profile CCR berubah. Cek file `.cmd` di `%APPDATA%\claude-code-router\bin\`; nama file default-nya bisa beda. |

---

## Pemakaian sehari-hari

```bash
herdr                                    # buka/attach session herdr
# di pane herdr:
cd /mnt/c/Users/feira/Documents/workspace/ola-cms-backend
claude-work
```

- Project di `/mnt/c/...` bisa dipakai, tapi git/IO lebih lambat. Untuk repo yang sering
  dikerjakan dari WSL, lebih cepat kalau di-clone ke `~/...` di dalam Linux.
- Jangan buka repo yang sama dari Windows dan WSL bersamaan kalau dua-duanya menjalankan `git`
  (bisa bentrok di `index.lock`, dan line ending CRLF/LF bisa beda).

### Memory project tidak otomatis sama

Memory Claude disimpan per path project:
- Windows: `C:\Users\feira\.claude-work\projects\C--Users-feira-Documents-workspace-ola-cms-backend\memory\`
- WSL: `~/.claude-work/projects/-mnt-c-Users-feira-Documents-workspace-ola-cms-backend/memory/`

Kalau mau memory repo itu dipakai bersama, buat symlink (opsional; hati-hati kalau dua sesi menulis bersamaan):

```bash
P=-mnt-c-Users-feira-Documents-workspace-ola-cms-backend
mkdir -p ~/.claude-work/projects/$P
ln -s /mnt/c/Users/feira/.claude-work/projects/C--Users-feira-Documents-workspace-ola-cms-backend/memory \
      ~/.claude-work/projects/$P/memory
```

Nama folder project persisnya bisa dicek dengan `ls ~/.claude-work/projects` setelah sekali menjalankan `claude-work` di repo itu.

---

## Troubleshooting

| Gejala | Penyebab / solusi |
|---|---|
| `claude-work: command not found` | `~/.local/bin` belum ada di PATH. Buka shell baru atau cek `~/.bashrc`. |
| `Permission denied` saat menjalankan `claude-work` | `chmod +x ~/.local/bin/claude-work ~/.local/bin/claude-personal` |
| Error `Input must be provided ... --print` | Script rusak (`"$@"` jadi `""`). Tulis ulang pakai `<<'EOF'`. |
| Agent tidak muncul/berubah status di herdr | Integrasi belum dipasang untuk profil itu. Lihat langkah 4. |
| Diminta login terus | Pastikan menjalankan `claude-work` (bukan `claude` polos), karena `claude` polos memakai `~/.claude`. |
| Menjalankan perintah WSL dari Git Bash Windows, path `/home/...` berubah jadi `C:/Program Files/Git/home/...` | Itu path conversion MSYS. Pakai PowerShell, atau `MSYS_NO_PATHCONV=1 wsl.exe ...` |
| Update Claude Code | `claude update` (berlaku untuk kedua profil, karena binary-nya sama) |
