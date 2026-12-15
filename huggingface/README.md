# Belajar Hugging Face (Free Tier): Hands-on di Laptop

## Profil laptop (dicek 2026-12-10)

| Item | Nilai | Dampak ke pembelajaran |
|---|---|---|
| OS | Windows 11 Home | Perintah pakai PowerShell |
| CPU | AMD Ryzen 5 8645HS (6 core) | Cukup untuk model kecil di CPU |
| RAM | 16 GB (15.3 GB terbaca) | Muat model sampai ~3B di CPU. Dataset besar **wajib** pakai `streaming=True` |
| GPU | NVIDIA RTX 4060 Laptop, **8 GB VRAM** (driver 610.91) + Radeon 760M (iGPU) | Model ≤3–4B dalam fp16, atau 7–8B dalam 4-bit, aman di GPU |
| Disk | Hanya C:, kosong ±281 GB | Lega, tetapi cache tetap harus dipantau |
| Python | Awalnya tidak ada Python sistem (hanya alias Microsoft Store) | Python 3.12 dipasang via `uv` (v0.13.12), lihat bagian Setup |
| Lain-lain | Ollama sudah terpasang (lihat `../README_claude_local.md`) | Cache Ollama terpisah dari cache HF |

## Setup lingkungan (sudah dikerjakan 2026-12-10)

| Item | Nilai |
|---|---|
| Python | 3.12.16 (dipasang via `uv python install 3.12`) |
| Venv | `C:\Users\feira\Documents\homespace\ai_lessons\huggingface\.venv` |
| Paket | huggingface_hub 2.6.0, transformers 5.27.0, datasets 5.2.0 (torch menyusul di Modul 1) |
| Cache HF | `C:\Users\feira\.cache\huggingface\` (default, `HF_HOME` tidak diubah) |
| Token login | `C:\Users\feira\.cache\huggingface\token`. Di luar venv, jadi berlaku dari folder mana pun |

### Setiap kali mulai belajar
```powershell
cd C:\Users\feira\Documents\homespace\ai_lessons\huggingface
.\.venv\Scripts\Activate.ps1      # prompt berubah jadi (huggingface) / (.venv)
```
Setelah venv aktif, `python`, `hf`, dan `uv pip` otomatis memakai venv ini.

### Path relatif vs path lengkap
`.\.venv\...` itu path **relatif**, dihitung dari folder tempat terminal berada. Kalau terminal ada di folder `huggingface\`, dua perintah ini sama persis:
```powershell
.\.venv\Scripts\hf.exe auth login
C:\Users\feira\Documents\homespace\ai_lessons\huggingface\.venv\Scripts\hf.exe auth login
```
Kalau terminal ada di folder lain, path relatif tidak akan ketemu. Dalam kasus itu, pakai path lengkap atau `cd` dulu.

### Login Hugging Face (sekali saja)
1. Buat token **Read** di https://huggingface.co/settings/tokens
2. Jalankan (dengan venv aktif):
   ```powershell
   hf auth login     # tempel token, jawab n untuk git credential
   hf auth whoami    # cek
   ```
   Dari prompt Claude Code bisa juga: `! .\.venv\Scripts\hf.exe auth login`

### Verifikasi
```powershell
python cek_modul0.py   # semua harus ✅
hf cache list          # "Cache directory not found" = normal kalau belum ada unduhan
```

### Pasang ulang dari nol (kalau `.venv` terhapus)
```powershell
cd C:\Users\feira\Documents\homespace\ai_lessons\huggingface
uv python install 3.12
uv venv --python 3.12
.\.venv\Scripts\Activate.ps1
uv pip install huggingface_hub datasets transformers
```

## Daftar modul

| # | Modul | Status |
|---|---|---|
| 0 | [Persiapan lingkungan lokal & akun HF](modul_00_persiapan.md) | ✅ lulus (login: jakaprima123) |
| 1 | [Models: pipeline lokal, GPU vs CPU, manajemen cache](modul_01_models.md) | ⏳ dikerjakan |
| 2 | Datasets: `load_dataset`, `streaming=True`, preprocessing | 🔒 |
| 3 | Spaces: demo Gradio, ephemeral storage, sleep di free tier | 🔒 |
| 4 | Storage Buckets: data persisten via `huggingface_hub` | 🔒 |
