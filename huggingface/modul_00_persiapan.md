# Modul 0: Persiapan Lingkungan Lokal & Akun Hugging Face

> Disesuaikan untuk laptop ini: Windows 11, 16 GB RAM, RTX 4060 8 GB, Python **belum ada**, `uv` sudah ada.

## 🎯 Tujuan belajar
1. Python 3.12 terpasang lewat `uv`, beserta virtual environment khusus untuk belajar.
2. Paket inti HF terpasang: `huggingface_hub`, `transformers`, `datasets`.
3. Paham **di mana** cache HF disimpan, dan sudah bisa memantaunya.
4. Akun HF dan token sudah dibuat, dan laptop sudah login.
5. Lulus skrip verifikasi `cek_modul0.py`.

---

## Langkah 1: Install Python via `uv`
`uv` adalah pengelola Python/paket yang sangat cepat, dan sudah terpasang di laptop ini.

```powershell
uv python install 3.12
uv python list --only-installed
```

> Kenapa 3.12? Library ML (torch, transformers) paling stabil di versi ini.
> Error `Python was not found ... Microsoft Store` itu normal. Yang muncul adalah alias Windows, bukan Python sungguhan. Kita tidak memakainya.

## Langkah 2: Buat virtual environment
```powershell
cd C:\Users\feira\Documents\homespace\ai_lessons\huggingface
uv venv --python 3.12
.\.venv\Scripts\Activate.ps1
python --version   # harus Python 3.12.x
```
Kalau muncul error *"running scripts is disabled"*:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
Kalau berhasil, prompt diawali `(huggingface)` atau `(.venv)`.

## Langkah 3: Install paket inti (ringan dulu)
```powershell
uv pip install huggingface_hub datasets transformers
```
> ⚠️ **PyTorch belum diinstal.** Di Modul 1 kita pasang versi **CUDA** untuk RTX 4060 (unduhan ±2–3 GB). Sengaja dipisah supaya kamu paham pilihan CPU vs GPU.

## Langkah 4: Lokasi cache HF
Laptop ini hanya punya drive C: dengan ruang kosong ±281 GB, jadi **lokasi default aman dipakai**:

```
C:\Users\feira\.cache\huggingface\
├── hub\        ← model & file repo (bisa membengkak puluhan GB!)
├── datasets\   ← cache dataset hasil olahan (Arrow)
└── token       ← token login (JANGAN dibagikan)
```

Kalau suatu saat ingin memindahkannya (misalnya setelah menambah SSD):
```powershell
setx HF_HOME "D:\hf_cache"   # lalu buka ulang PowerShell
```

Opsional: aktifkan **Developer Mode** (Settings → System → For developers). Dengan ini cache HF bisa memakai *symlink*, sehingga file tidak tersimpan dobel dan peringatan symlink hilang.

## Langkah 5: Akun & token Hugging Face
1. Daftar di **https://huggingface.co/join**, lalu **verifikasi email**. Tanpa verifikasi, Spaces tidak bisa dibuat.
2. Buka **Settings → Access Tokens → Create new token**, pilih tipe **Read**.
   (Token **Write** atau *fine-grained* baru dibuat nanti di modul Spaces/Buckets.)
3. Login:
   ```powershell
   hf auth login
   ```
   Tempel token, lalu jawab `n` untuk *"Add token as git credential?"*.
4. Cek:
   ```powershell
   hf auth whoami
   ```

---

## ✅ Verifikasi
Simpan sebagai `cek_modul0.py` di folder `huggingface\`:

```python
import os, sys, shutil
import huggingface_hub, transformers, datasets
from huggingface_hub import whoami, constants

print("Python       :", sys.version.split()[0], "| venv:", sys.prefix)
print("hub          :", huggingface_hub.__version__)
print("transformers :", transformers.__version__)
print("datasets     :", datasets.__version__)
print("HF_HOME      :", os.environ.get("HF_HOME", "(default)"))
print("Cache hub    :", constants.HF_HUB_CACHE)

total, used, free = shutil.disk_usage("C:\\")
print(f"Disk C: free : {free/1e9:.1f} GB")

try:
    print("Login sebagai:", whoami()["name"], "✅")
except Exception as e:
    print("Belum login ❌ ->", e)
```

Jalankan:
```powershell
python cek_modul0.py
hf cache list
```

**Kamu lulus Modul 0 kalau:**
- [ ] Python 3.12.x, dan `venv` menunjuk ke folder `.venv` di proyek
- [ ] Ketiga paket tercetak versinya. Pesan `[transformers] PyTorch was not found` itu **normal** di modul ini (torch dipasang di Modul 1)
- [ ] `Login sebagai: <username> ✅`
- [ ] `hf cache list` jalan. Sebelum ada unduhan pertama, error `Cache directory not found` itu **normal**

---

## 🪤 Jebakan umum
| Jebakan | Akibat | Pencegahan |
|---|---|---|
| Menjalankan `python` tanpa venv aktif | Yang terpanggil alias Microsoft Store, atau paket masuk ke tempat yang salah | Selalu `.\.venv\Scripts\Activate.ps1` dulu |
| Token di dalam kode atau ter-commit ke Git | Token bocor | Pakai `hf auth login`. Kalau bocor, *revoke* di Settings |
| Cache HF tidak pernah dicek | Puluhan GB terpakai diam-diam | Biasakan `hf cache list`. Hapus dengan `hf cache rm` / `hf cache prune` (Modul 1) |
| Lupa cache `uv` | `uv` juga menyimpan cache paket (torch bisa GB-an) | Cek `uv cache dir`, bersihkan `uv cache clean` bila perlu |
| Model Ollama ≠ model HF | Mengira model sudah ada, padahal format/cache-nya beda | Ollama punya cache sendiri (`~/.ollama`), terpisah dari `~/.cache/huggingface` |
| Langsung install torch tanpa index CUDA | Yang terpasang versi CPU, GPU tidak terpakai | Ikuti perintah khusus di Modul 1 |

---

## 📌 Rangkuman perintah
| Perintah | Fungsi |
|---|---|
| `uv python install 3.12` | Install Python |
| `uv venv --python 3.12` | Buat venv |
| `.\.venv\Scripts\Activate.ps1` | Aktifkan venv |
| `uv pip install ...` | Install paket |
| `hf auth login` / `hf auth whoami` | Login / cek akun |
| `hf cache list` | Lihat isi & ukuran cache HF |

**Selanjutnya → Modul 1: Models** (install torch CUDA, menjalankan pipeline model kecil di GPU 4060, dan mengelola cache).
