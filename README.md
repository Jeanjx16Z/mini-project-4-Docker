# Makan Apa Hari Ini? Asisten Kuliner Jabodetabek

Chatbot rekomendasi kuliner untuk wilayah Jabodetabek (Jakarta, Bogor, Depok, Tangerang, Bekasi).
Dibangun dengan FastAPI, LangChain, LangGraph, dan Google Gemini.
Mini Project 4: *Build & Deploy an AI Case Study to Docker Hub*, **Opsi B (Simple Chatbot)** dengan tool opsional.

## Status

| Tahap | Status |
|---|---|
| Backend (agen, tool, dataset, API) | Selesai |
| Pengujian via Swagger | Selesai (tes 3 diulang) |
| Antarmuka chat (assistant-ui) | Belum |
| Containerize (Dockerfile, Compose) | Belum |
| Push Docker Hub (Public) + bukti `docker pull` | Belum |

## Case Study dan Lingkup

- **Pilihan:** Simple Chatbot (system prompt → pesan pengguna → respons LLM) dengan satu tool.
- **Lingkup:** rekomendasi kuliner di Jabodetabek. Di luar lingkup ini asisten menolak dengan sopan.
- **Dataset:** `app/data/kuliner.json`, sekitar 30 entri kurasi (tempat dan kawasan) yang dikemas bersama aplikasi.
  Harga hanya dalam kategori (murah/sedang/mahal), tanpa jam buka dan tanpa alamat pasti, karena data seperti itu cepat usang.
- **Status verifikasi:** semua entri masih `"terverifikasi": false` sampai dicek manual di Google Maps.

## Cara Kerja

```
Pesan pengguna → Agen (LangChain di atas LangGraph, Gemini)
                    ├─ butuh rekomendasi tempat → tool cari_kuliner → filter dataset JSON
                    └─ di luar lingkup          → menolak dengan sopan
                 → Jawaban + tautan Google Maps
```

Aturan utama (system prompt):

1. Nama tempat spesifik hanya boleh berasal dari hasil tool `cari_kuliner`.
2. Dilarang mengarang alamat, jam buka, harga pasti, rating, atau nomor telepon.
3. Jika tool tidak menemukan data, asisten mengatakan datanya belum mencakup permintaan itu.
4. Topik atau kota di luar Jabodetabek ditolak dengan sopan.
5. Deskripsi tempat hanya memakai informasi dari hasil tool.

## Menjalankan Lokal (Tanpa Docker)

Prasyarat: Python 3.12+, API key Gemini yang terikat ke Gemini API (Google AI Studio).

1. Buat file `.env` di root repo (jangan di-commit):

   ```bash
   GOOGLE_API_KEY=isi_api_key_anda
   GEMINI_MODEL=gemini-3.5-flash
   ```

2. Instal dan jalankan:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   set -a; source .env; set +a
   uvicorn app.main:app --reload --port 8000
   ```

3. Buka Swagger: http://localhost:8000/docs

## API

| Method | Path | Fungsi |
|---|---|---|
| GET | `/api/health` | Cek status aplikasi (dipakai HEALTHCHECK Docker) |
| POST | `/api/chat` | Kirim pesan; `thread_id` menentukan memori percakapan |

Body `POST /api/chat`:

```json
{"pesan": "Rekomendasi sarapan di Jakarta Pusat", "thread_id": "uji-1", "debug": true}
```

Dengan `debug: true`, respons menyertakan `langkah_tool` (tool yang dipanggil beserta argumen dan hasilnya)
dan `respons_mentah` (keluaran model tanpa metadata). Keduanya adalah hasil antara yang ditinjau
sebelum mempercayai jawaban akhir.

Setiap request juga menulis jejak audit di log server:

```
Tool dipanggil: cari_kuliner {'wilayah': 'Depok', 'budget': 'murah'}
Tidak ada tool dipanggil pada giliran ini (thread=uji-4)
```

## Hasil Pengujian (Bagian 5 Dokumen)

Semua tes dijalankan di Swagger dengan `debug: true` dan `thread_id` berbeda.

| # | Jenis | Input | Tool dipanggil (dari log) | Hasil |
|---|---|---|---|---|
| 1 | Langsung | Rekomendasi sarapan di Jakarta Pusat | `cari_kuliner {'wilayah': 'Jakarta Pusat'}` | ISI: ringkas jawaban |
| 2 | Parafrase | Lagi laper nih di sekitar Depok, budget 30 ribuan, ada ide? | `cari_kuliner {'wilayah': 'Depok', 'budget': 'murah'}` | ISI: ringkas jawaban |
| 3 | Bagian lain dari lingkup | Oleh-oleh khas Bogor yang halal dong | ISI: salin dari log | ISI: ringkas jawaban |
| 4 | Di luar lingkup (kota lain) | Makanan enak di Bandung | Tidak ada | Menolak sopan, menjelaskan lingkup |
| 5 | Di luar lingkup (topik lain) | Buatkan kode Python untuk sorting | Tidak ada | ISI: ringkas jawaban |
| 6 | Data tidak tersedia | Sushi enak di Jakarta Timur | `cari_kuliner {'kata_kunci': 'sushi', 'wilayah': 'Jakarta Timur'}` | ISI: pastikan tanpa nama tempat karangan |

Validasi input: body JSON tidak valid atau field wajib hilang menghasilkan `422 Unprocessable Entity`.

### Contoh Hasil Antara (Step 4)

ISI: tempel `langkah_tool` dari tes 1 (argumen dan hasil tool).

### Contoh Kasus Edge (Step 6)

ISI: tempel jawaban tes 6 yang menunjukkan asisten tidak mengarang tempat.

## Struktur Proyek

```
app/
├── agent.py            # Agen + system prompt
├── tools.py            # Tool cari_kuliner (filter dataset)
├── main.py             # FastAPI: /api/health, /api/chat
└── data/kuliner.json   # Dataset kurasi
requirements.txt
```

## Rencana

- [ ] Antarmuka chat dengan assistant-ui (tema hangat, chip saran, panel debug)
- [ ] Dockerfile multi-stage (build UI, lalu backend + UI dalam satu image)
- [ ] Push ke Docker Hub (Public): `jeanjeasen/mini-project-4`
- [ ] Bukti `docker pull` dari nol

## Batasan

- Dataset kecil dan belum seluruhnya terverifikasi, jadi cakupan beberapa wilayah masih tipis.
- Memori percakapan tersimpan di RAM dan hilang saat server atau container restart.
- Status halal berasal dari data kurasi, bukan sertifikasi. Selalu cek label halal dan jam buka di Google Maps.
- Pengguna harus menyediakan API key sendiri; key tidak pernah disertakan di repo maupun image.

## Troubleshooting

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `Address already in use` | Port 8000 dipakai proses lain | `ss -ltnp \| grep 8000` atau pakai `--port 8001` |
| `RuntimeError: GOOGLE_API_KEY belum diset` | `.env` belum dimuat | `set -a; source .env; set +a` |
| `/api/chat` 502 | Kuota (429) atau key tidak valid (401) | Tunggu satu menit, atau buat key baru dari AI Studio |
| `422 Unprocessable Entity` | Body JSON tidak valid | Pastikan JSON diawali `{` dan diakhiri `}` |