# opencode + Playwright MCP: kontrol Chrome dari AI agent

Catatan supaya **opencode** bisa mengendalikan **Chrome** (buka halaman, klik, isi form, screenshot)
lewat **Playwright MCP** yang tersambung ke Chrome via **CDP** (Chrome DevTools Protocol).

Setup terakhir: 2026-12-15 (opencode 1.19.2, Node v24.18.0, Chrome 158, Windows 11).

---

## Konsepnya

```
opencode  ──(MCP stdio)──►  @playwright/mcp  ──(CDP, ws://127.0.0.1:9222)──►  Chrome
```

- **Playwright MCP** (`@playwright/mcp`) adalah MCP server yang memberi tool browser ke agent
  (`browser_navigate`, `browser_click`, `browser_snapshot`, `browser_take_screenshot`, dll).
- Dengan flag `--cdp-endpoint`, Playwright **tidak meluncurkan browser sendiri**. Ia menempel ke
  Chrome yang sudah jalan dengan `--remote-debugging-port=9222`.
- Chrome itu memakai **profil terpisah** (`%LOCALAPPDATA%\chrome-playwright-profile`), karena
  Chrome 136+ menolak remote debugging di profil default. Login ke situs cukup sekali di profil itu,
  dan tersimpan untuk sesi berikutnya.
- Port hanya listen di `127.0.0.1`, jadi tidak bisa diakses dari mesin lain.

| File | Fungsi |
|---|---|
| `C:\Users\feira\.config\opencode\opencode.jsonc` | Config global opencode, termasuk blok `mcp.playwright` |
| `C:\Users\feira\.config\opencode\start-chrome-debug.cmd` | Membuka Chrome dengan remote debugging port 9222 |

---

## Langkah setup (kalau perlu diulang di laptop baru)

### 0. Prasyarat

```powershell
node --version        # perlu Node.js 18+ (npx ikut terpasang)
opencode --version    # npm i -g opencode-ai kalau belum ada
```

Chrome terpasang di `C:\Program Files\Google\Chrome\Application\chrome.exe`.

### 1. Tambahkan Playwright MCP ke config opencode

Edit `~/.config/opencode/opencode.jsonc` (backup dulu), lalu tambahkan blok `mcp`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  // ... model/provider yang sudah ada ...
  "mcp": {
    // Playwright mengontrol Chrome yang sudah jalan via CDP (port 9222).
    "playwright": {
      "type": "local",
      "command": ["npx", "-y", "@playwright/mcp@latest", "--cdp-endpoint", "http://127.0.0.1:9222"],
      "enabled": true
    }
  }
}
```

### 2. Buat script peluncur Chrome

`~/.config/opencode/start-chrome-debug.cmd`:

```bat
@echo off
REM Chrome dengan remote debugging untuk Playwright MCP (opencode).
REM Pakai profil terpisah: Chrome 136+ menolak remote debugging di profil default.
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" ^
  --remote-debugging-port=9222 ^
  --user-data-dir="%LOCALAPPDATA%\chrome-playwright-profile" ^
  --no-first-run --no-default-browser-check
```

### 3. Jalankan dan cek

```powershell
& "$HOME\.config\opencode\start-chrome-debug.cmd"
curl.exe -s http://127.0.0.1:9222/json/version   # harus keluar JSON berisi "webSocketDebuggerUrl"
opencode mcp list                               # harus: ✓ playwright connected
```

---

## Pemakaian sehari-hari

1. Jalankan `start-chrome-debug.cmd` (kalau jendela Chrome debug itu belum terbuka).
2. Buka `opencode`, lalu minta tugas browser, misalnya:
   *"buka github.com lalu ambil screenshot"* atau *"buka halaman X, isi form login, lalu cek hasilnya"*.

---

## Troubleshooting

| Gejala | Penyebab / solusi |
|---|---|
| `playwright` gagal connect / timeout | Chrome debug belum jalan. Jalankan `start-chrome-debug.cmd`, cek `curl.exe http://127.0.0.1:9222/json/version`. |
| `curl` ke 9222 tidak ada jawaban padahal Chrome terbuka | Chrome yang terbuka adalah Chrome biasa (tanpa flag). Tutup **semua** jendela Chrome profil itu, lalu jalankan script lagi. |
| Remote debugging diabaikan | Jangan pakai profil default. `--user-data-dir` harus folder terpisah. |
| Model tidak memanggil tool browser | Model kecil (mis. `qwen2.5-coder:7b` di Ollama) kurang andal untuk tool calling. Pakai model yang lebih kuat, mis. `qwen3`, `llama3.1:8b` ke atas. |
| Port 9222 bentrok | Ganti port di kedua tempat: script (`--remote-debugging-port`) dan config (`--cdp-endpoint`). |

---

## Alternatif: pakai Chrome utama (tab + login yang sudah ada)

Kalau ingin agent mengontrol Chrome sehari-hari, bukan profil terpisah:

1. Install extension **Playwright MCP Bridge** di Chrome.
2. Di config, ganti argumen `"--cdp-endpoint", "http://127.0.0.1:9222"` dengan `"--extension"`.
3. Script `start-chrome-debug.cmd` tidak diperlukan.

Hati-hati: agent jadi punya akses ke semua sesi login di Chrome utama.
