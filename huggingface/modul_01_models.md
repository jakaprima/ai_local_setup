# Modul 1: Models (Lokal via `pipeline`, GPU RTX 4060, & Manajemen Cache)

> Prasyarat: Modul 0 lulus (venv aktif, `hf auth whoami` ✅).
> Laptop: RTX 4060 8 GB VRAM, RAM 16 GB, disk C: ±311 GB kosong.

## 🎯 Tujuan belajar
1. Memasang PyTorch versi **CUDA** dan memastikan GPU terdeteksi.
2. Menjalankan model kecil dengan `pipeline()`: klasifikasi teks (±270 MB) dan chat LLM mini (±1 GB).
3. Memahami cara memperkirakan **apakah model muat** di VRAM/RAM sebelum diunduh.
4. Memantau dan menghapus cache model supaya disk tidak membengkak.
5. (Opsional) Mencoba inferensi di server HF tanpa mengunduh model (`InferenceClient`).

---

## Langkah 1: Install PyTorch CUDA
```powershell
cd C:\Users\feira\Documents\homespace\ai_lessons\huggingface
.\.venv\Scripts\Activate.ps1
uv pip install torch --torch-backend=auto
```
- `--torch-backend=auto` membuat `uv` mendeteksi driver NVIDIA (610.91) dan otomatis memilih build CUDA yang cocok.
- Unduhannya sekitar **2–3 GB**. Kalau koneksi lambat, biarkan saja sampai selesai.
- Kalau ingin versi CPU saja (lebih kecil): `--torch-backend=cpu`.

Cek GPU:
```powershell
python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```
Yang diharapkan: `... True NVIDIA GeForce RTX 4060 Laptop GPU`.

---

## Langkah 2: Model pertama, klasifikasi sentimen (±270 MB)
Buat file `m1_sentimen.py`:
```python
from transformers import pipeline

clf = pipeline(
    "text-classification",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english",
    device=0,          # 0 = GPU pertama (RTX 4060). Pakai -1 untuk CPU
)

print(clf(["I love learning Hugging Face!", "This laptop is too slow."]))
```
Jalankan: `python m1_sentimen.py`

Saat pertama dijalankan, model diunduh ke cache. Jalankan kedua kali, dan model langsung dimuat dari cache tanpa mengunduh lagi.

---

## Langkah 3: LLM mini untuk chat (±1 GB)
Buat file `m1_chat.py`:
```python
import torch
from transformers import pipeline

chat = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-0.5B-Instruct",
    device=0,
    dtype=torch.float16,   # setengah ukuran float32 → hemat VRAM
)

messages = [
    {"role": "system", "content": "Jawab singkat dalam Bahasa Indonesia."},
    {"role": "user", "content": "Apa itu Hugging Face dalam 2 kalimat?"},
]
out = chat(messages, max_new_tokens=120)
print(out[0]["generated_text"][-1]["content"])

print(f"VRAM terpakai: {torch.cuda.max_memory_allocated() / 1e9:.2f} GB")
```
Jalankan: `python m1_chat.py`

> Model 0.5B kemampuannya terbatas, jadi kadang jawabannya kurang tepat. Itu wajar. Fokus modul ini adalah *alur*-nya, bukan kecerdasan modelnya.

### Cara memperkirakan "muat atau tidak"
| Presisi | Kebutuhan memori ≈ | Contoh 0.5B | Contoh 3B | Contoh 7B |
|---|---|---|---|---|
| float32 | params × 4 byte | 2 GB | 12 GB ❌ | 28 GB ❌ |
| float16/bf16 | params × 2 byte | 1 GB | 6 GB ✅ | 14 GB ❌ |
| 4-bit (quantized) | params × ~0.6 byte | 0.3 GB | 1.8 GB | ~4.5 GB ✅ |

Untuk **8 GB VRAM**, sisakan ±1–2 GB untuk aktivasi dan konteks. Batas amannya: **≤3B di fp16** atau **≤8B di 4-bit**. Ukuran file model bisa dilihat di tab **Files and versions** di halaman model sebelum mengunduh.

---

## Langkah 4: Manajemen cache
```powershell
hf cache list                    # daftar repo yang tersimpan + ukurannya
```
Hapus model yang tidak dipakai lagi:
```powershell
hf cache rm model/distilbert/distilbert-base-uncased-finetuned-sst-2-english --dry-run   # preview dulu
hf cache rm model/distilbert/distilbert-base-uncased-finetuned-sst-2-english             # hapus
hf cache prune                   # bersihkan revisi lama & unduhan yang gagal setengah jalan
```

Unduh **hanya file yang perlu** (misalnya cuma `.safetensors`, tanpa duplikat `.bin`):
```powershell
hf download Qwen/Qwen2.5-0.5B-Instruct --include "*.safetensors" "*.json" --dry-run
```
`--dry-run` menampilkan file apa saja yang *akan* diunduh, tanpa benar-benar mengunduh.

---

## Langkah 5 (opsional): Inferensi di server HF, tanpa unduh
Cocok untuk mencoba model besar yang tidak muat di laptop.
```python
from huggingface_hub import InferenceClient

client = InferenceClient()   # otomatis memakai token dari hf auth login
resp = client.chat_completion(
    model="Qwen/Qwen2.5-7B-Instruct",
    messages=[{"role": "user", "content": "Sebutkan 3 manfaat Hugging Face."}],
    max_tokens=150,
)
print(resp.choices[0].message.content)
```
- Akun gratis hanya dapat **kredit bulanan kecil** untuk Inference Providers. Pakai seperlunya, lalu cek sisa kredit di Settings → Billing.
- Kalau muncul error bahwa model tidak tersedia, cari model lain yang punya panel **"Inference Providers"** di halaman modelnya.

---

## ✅ Verifikasi
- [ ] `torch.cuda.is_available()` → `True`, nama GPU RTX 4060
- [ ] `m1_sentimen.py` mengeluarkan label `POSITIVE` / `NEGATIVE` beserta skornya
- [ ] `m1_chat.py` menjawab, dan VRAM yang terpakai ±1–1.5 GB
- [ ] `hf cache list` menampilkan 2 repo, total ±1.3 GB
- [ ] Bisa menghapus satu repo dengan `hf cache rm`, dan ukurannya berkurang di `hf cache list`

---

## 🪤 Jebakan umum
| Jebakan | Gejala | Solusi |
|---|---|---|
| Terpasang torch versi CPU | `cuda.is_available()` = `False` | Install ulang: `uv pip install torch --torch-backend=auto --reinstall` |
| Model terlalu besar untuk VRAM | `CUDA out of memory` | Pakai model yang lebih kecil, `dtype=torch.float16`, atau quantization 4-bit (modul lanjutan) |
| Model dimuat di CPU dengan float32 | RAM 16 GB habis, laptop hang | Hitung dulu memakai tabel di atas. Model ≥3B jangan dijalankan di CPU |
| Cache menumpuk diam-diam | Disk C: terus berkurang | `hf cache list` rutin, lalu `hf cache rm` dan `hf cache prune` |
| Unduhan terputus | File `.incomplete` tertinggal di cache | Jalankan ulang (unduhan akan dilanjutkan), atau `hf cache prune` |
| Model dari repo yang tidak dikenal + `trust_remote_code=True` | Menjalankan kode orang lain di laptopmu | Hindari, kecuali dari organisasi resmi dan kodenya sudah dibaca |
| Kredit Inference habis | Error 402 / quota | Tunggu reset bulanan, atau jalankan model secara lokal |

---

## 📌 Rangkuman perintah
| Perintah | Fungsi |
|---|---|
| `uv pip install torch --torch-backend=auto` | Install torch versi CUDA yang cocok |
| `pipeline(task, model=..., device=0)` | Menjalankan model di GPU |
| `dtype=torch.float16` | Hemat memori 2× |
| `hf cache list` / `hf cache rm` / `hf cache prune` | Pantau / hapus / bersihkan cache |
| `hf download repo --include ... --dry-run` | Preview unduhan selektif |
| `InferenceClient().chat_completion(...)` | Inferensi di server HF (kredit gratis terbatas) |

**Selanjutnya → Modul 2: Datasets** (`load_dataset`, `streaming=True`, preprocessing dasar).
