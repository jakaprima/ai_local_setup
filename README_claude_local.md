# Panduan Setup Local AI (Claude Code + CCR + Ollama di Cursor)

Panduan ini untuk menyiapkan **AI coding lokal** di laptop Windows yang masih fresh:
Claude Code (di terminal atau extension Cursor) yang bisa membaca, mencari, dan mengedit file project, dengan model AI yang jalan **lokal** di Ollama.

```
Cursor (extension Claude Code)  ─┐
                                 ├─►  CCR gateway :3456  ─►  CCR core :3457  ─►  Ollama :11434  ─►  qwen3-8b-32k
Claude Code CLI (terminal)      ─┘
```

- **Claude Code**: menyediakan tool file (Read, Grep, Glob, Edit, Bash).
- **CCR (claude-code-router)**: menerjemahkan request Claude Code (format Anthropic) ke Ollama.
- **Ollama**: menjalankan model secara lokal.

---

## 0. Kebutuhan

| Item | Minimum | Laptop referensi |
|---|---|---|
| OS | Windows 10/11 | Windows 11 |
| GPU | NVIDIA VRAM 8 GB (disarankan) | RTX 4060 Laptop 8 GB |
| RAM | 16 GB | 16 GB |
| Disk kosong | ~15 GB | |
| Software | Node.js 20+ (disarankan 22/24), Git, Cursor | Node 24 |

Tanpa GPU NVIDIA tetap bisa, tapi akan **sangat lambat**.

---

## 1. Install Ollama

1. Download dan install dari https://ollama.com/download (Windows).
2. Set environment variable (User) supaya konteks besar muat di VRAM. Jalankan di PowerShell:

   ```powershell
   [Environment]::SetEnvironmentVariable('OLLAMA_FLASH_ATTENTION','1','User')
   [Environment]::SetEnvironmentVariable('OLLAMA_KV_CACHE_TYPE','q8_0','User')
   ```

3. **Restart Ollama** (Quit dari tray icon, lalu buka lagi) supaya env var terbaca.
4. Cek: `ollama --version`

## 2. Download model dan buat varian konteks 32k

> **Kenapa 32k?** Setiap request, Claude Code mengirim sekitar **23.000 token** (instruksi sistem + daftar tool).
> Dengan konteks default (4k/8k) instruksinya terpotong. Model lalu tidak tahu dia punya tool,
> dan menjawab *"saya tidak bisa membaca file"* atau mengeluarkan JSON mentah.

```powershell
ollama pull qwen3:8b
```

Buat file `Modelfile-qwen3` dengan isi:

```
FROM qwen3:8b
PARAMETER num_ctx 32768
```

Lalu:

```powershell
ollama create qwen3-8b-32k -f Modelfile-qwen3
ollama list
```

### Tes tool calling langsung ke Ollama

```bash
curl -s http://127.0.0.1:11434/v1/chat/completions -H "Content-Type: application/json" -d '{"model":"qwen3-8b-32k","messages":[{"role":"user","content":"bisa kamu baca isi README.md?"}],"tools":[{"type":"function","function":{"name":"Read","description":"Read a file","parameters":{"type":"object","properties":{"file_path":{"type":"string"}},"required":["file_path"]}}}]}'
```

✅ Benar: respons berisi `"finish_reason":"tool_calls"` dan `"tool_calls":[{... "name":"Read" ...}]`.
❌ Salah: tool call muncul sebagai **teks** di `content` (misalnya `{"name": "Read", ...}`). Artinya model/template tidak cocok untuk tool calling. Lihat bagian Troubleshooting.

Cek pemakaian GPU: `ollama ps`. Kolom PROCESSOR idealnya sebagian besar GPU. Di laptop referensi: 8.2 GB, 22%/78% CPU/GPU.

## 3. Install Claude Code CLI dan CCR

```powershell
npm install -g @anthropic-ai/claude-code
npm install -g @musistudio/claude-code-router
claude --version
ccr --help
```

> Panduan ini ditulis dengan CCR **v3.x** (config tersimpan di `%APPDATA%\claude-code-router\config.sqlite`, diatur lewat web UI).
> CCR versi lama (v1/v2) memakai `~/.claude-code-router/config.json` dan cara setup-nya berbeda.

## 4. Konfigurasi CCR (lewat web UI)

```powershell
ccr start
```

Buka URL yang tercetak (`http://127.0.0.1:3458/?ccr_web_token=...`), lalu:

1. **Provider** → tambah provider:
   - Name: `Ollama`
   - Base URL: `http://127.0.0.1:11434/v1`
   - API key: isi bebas (misalnya `ollama`); Ollama tidak memeriksanya
   - Models: `qwen3-8b-32k`
2. **Gateway** → pastikan aktif di `127.0.0.1:3456` (core di `3457`).
3. **Profile Claude Code** → aktifkan, scope **global**, model `Ollama/qwen3-8b-32k`.
   CCR akan menulis `~/.claude/settings.json` otomatis.

Setelah itu `~/.claude/settings.json` kurang lebih berisi:

```json
{
  "apiKeyHelper": "\"C:\\Users\\<user>\\AppData\\Roaming\\claude-code-router\\bin\\ccr-claude-code-api-key-default-claude-code.cmd\"",
  "env": {
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:3456",
    "ANTHROPIC_MODEL": "Ollama/qwen3-8b-32k",
    "CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY": "1"
  }
}
```

> ⚠️ Nama model di CCR harus **sama persis** dengan yang ada di `ollama list`.
> Contoh: `qwen2.5-coder:latest` ≠ `qwen2.5-coder:7b`. Kalau berbeda, request gagal.

### Cek CCR sehat

```powershell
netstat -ano | findstr ":3456 :3457 :3458"
```

Port **3456 (gateway) dan 3457 (core) harus dua-duanya LISTENING**.

## 5. Tes end-to-end di terminal

```powershell
cd <folder-project>
claude -p "Gunakan tool Read untuk membaca README.md lalu ringkas dalam 3 poin" --allowedTools "Read,Grep,Glob"
```

Kalau ringkasannya sesuai isi file, rantai Claude Code → CCR → Ollama sudah benar.

## 6. Hubungkan ke Cursor

> Chat/Composer bawaan Cursor **tidak bisa** memakai Ollama lokal, karena request-nya lewat server Cursor dan tidak sampai ke `localhost`.
> Gunakan **extension Claude Code** di dalam Cursor.

1. Install extension: `cursor --install-extension anthropic.claude-code`
2. **Jika memakai profile Cursor** (misalnya "PHP Developer", "Senior Golang Dev"): extension terpisah per profile, jadi install ke setiap profile:

   ```powershell
   cursor --install-extension anthropic.claude-code --profile "Nama Profile"
   ```

   Gejala kalau lupa: ikon Claude Code tidak muncul di project yang memakai profile tersebut.
3. Tambahkan ke `settings.json` Cursor (dan ke `settings.json` setiap profile di `%APPDATA%\Cursor\User\profiles\<id>\settings.json`):

   ```json
   "claudeCode.disableLoginPrompt": true,
   "claudeCode.selectedModel": "Ollama/qwen3-8b-32k"
   ```

4. Ctrl+Shift+P → **Developer: Reload Window**.
5. Buka panel lewat ikon Claude Code (pojok kanan atas editor saat ada file terbuka), atau Ctrl+Shift+P → **Claude Code: Open**.

## 7. Rutinitas harian

Setelah laptop restart:

```powershell
ccr start
netstat -ano | findstr ":3456 :3457"   # pastikan dua-duanya ada
```

Ollama biasanya auto-start dari tray. Kalau tidak, buka aplikasi Ollama.

## 8. Tips memakai model lokal

- **Pakai `@file`** untuk menyertakan file langsung, misalnya `@README.md ringkas file ini`. Ini paling andal.
- Atau **sebut tool-nya**: *"Gunakan tool Grep untuk cari `func main`"*.
- Gunakan **path relatif** terhadap folder project.
- **Satu perintah, satu tugas kecil.** Jangan minta "baca seluruh project".
- Model 8B bisa mengarang. Selalu cek hasil dan diff sebelum diterima.
- Respons yang membaca file bisa makan **~1–1,5 menit** (qwen3 "berpikir" dulu).

---

## Troubleshooting

| Gejala | Penyebab | Solusi |
|---|---|---|
| `API Error: 502 Core gateway auth token is not initialized` | Core CCR (port 3457) mati, hanya gateway yang hidup | `ccr stop` lalu `ccr start`, tunggu ~10 detik, cek port 3456 + 3457 |
| Connection refused ke `127.0.0.1:3456` | CCR belum jalan | `ccr start` |
| Model jawab "saya tidak bisa membaca file" | Konteks terlalu kecil atau model lemah di tool calling | Pakai model `-32k`, pakai `@file`, atau sebut nama tool secara eksplisit |
| Tool call keluar sebagai teks/JSON mentah | Model/template tidak menghasilkan format tool call yang dikenali Ollama | Pakai `qwen3:8b`. Untuk `qwen2.5-coder` lihat bagian di bawah |
| Ikon Claude Code tidak ada di Cursor | Extension tidak terpasang di profile Cursor yang aktif | Install per profile (langkah 6.2) |
| Sangat lambat | Model tidak muat di VRAM (cek `ollama ps`) | Pastikan env var flash attention + KV q8 aktif, tutup aplikasi berat GPU, atau turunkan `num_ctx` ke 16384 (risiko instruksi terpotong) |
| Cursor minta login Anthropic | Setting belum ada | `claudeCode.disableLoginPrompt: true` |

### Alternatif: qwen2.5-coder:7b (lebih ringan, tool calling lebih lemah)

`qwen2.5-coder:7b` sering mengeluarkan tool call sebagai JSON polos tanpa tag `<tool_call>`, sehingga Ollama tidak mengenalinya.
Triknya: ubah template supaya riwayat tool call dirender **tanpa** tag `<tool_call>`. Ollama lalu mem-parse JSON polos sebagai tool call.

```powershell
ollama pull qwen2.5-coder:7b
ollama show qwen2.5-coder:7b --template > tmpl.txt
```

Lalu jalankan script Node ini (membuat `Modelfile-qwen25`):

```js
// make-modelfile.js  →  node make-modelfile.js
const fs = require("fs");
let t = fs.readFileSync("tmpl.txt", "utf8");
const a = '{{- else if .ToolCalls }}<tool_call>\n{{ range .ToolCalls }}{"name": "{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}}\n{{ end }}</tool_call>';
if (!t.includes(a)) throw new Error("Template berbeda, sesuaikan manual");
t = t.replace(a, '{{- else if .ToolCalls }}{{ range .ToolCalls }}{"name": "{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}}\n{{ end }}');
fs.writeFileSync("Modelfile-qwen25",
  'FROM qwen2.5-coder:7b\nPARAMETER num_ctx 32768\nPARAMETER temperature 0.2\nTEMPLATE """' + t.trim() + '"""\n');
```

```powershell
ollama create qwen2.5-coder-32k -f Modelfile-qwen25
```

Lalu tambahkan `qwen2.5-coder-32k` ke daftar model provider Ollama di CCR dan ganti model profile. Kelemahan model ini: tool sering dipanggil padahal tidak perlu, dan kadang mengarang.

---

## Lokasi file penting

| File | Isi |
|---|---|
| `%APPDATA%\claude-code-router\config.sqlite` | Config CCR v3 (provider, model, gateway, profile) |
| `%APPDATA%\claude-code-router\service.json` | PID dan URL web UI CCR yang sedang jalan |
| `~\.claude\settings.json` | Env Claude Code (base URL CCR, model, apiKeyHelper) |
| `%APPDATA%\Cursor\User\settings.json` | Setting Cursor profile default |
| `%APPDATA%\Cursor\User\profiles\<id>\settings.json` | Setting per profile Cursor |
| `~\.ollama\models` | File model Ollama |
