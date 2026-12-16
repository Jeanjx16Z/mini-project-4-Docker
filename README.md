# Makan Apa Hari Ini? Asisten Kuliner Jabodetabek

Chatbot rekomendasi kuliner untuk wilayah Jabodetabek (Jakarta, Bogor, Depok, Tangerang, Bekasi) dengan
antarmuka chat bertema kuliner. Dibangun dengan FastAPI, LangChain, LangGraph, Google Gemini, dan
assistant-ui, lalu dikemas sebagai **satu image Docker** yang dipublikasikan di Docker Hub.

Mini Project 4: *Build & Deploy an AI Case Study to Docker Hub*. Pilihan: **Opsi B, Simple Chatbot** (dengan satu tool opsional).

| | |
|---|---|
| Docker Hub (Public) | https://hub.docker.com/r/jeanjeasen/mini-project-4 |
| GitHub | https://github.com/Jeanjx16Z/mini-project-4-Docker |

## Daftar Isi

1. [Case Study dan Lingkup](#case-study-dan-lingkup)
2. [Cara Kerja](#cara-kerja)
3. [Menjalankan dari Docker Hub](#menjalankan-dari-docker-hub-tanpa-source-code)
4. [Menjalankan dari Source](#menjalankan-dari-source)
5. [Hasil Pengujian](#hasil-pengujian)
6. [Hasil Antara dan Kasus Edge](#hasil-antara-intermediate-output)
7. [Bukti Image Publik](#bukti-image-publik-docker-pull-dari-nol)
8. [Pemenuhan Kriteria](#pemenuhan-kriteria-keberhasilan)
9. [Batasan, Keamanan, Troubleshooting](#batasan)

## Case Study dan Lingkup

- **Pilihan:** Simple Chatbot (system prompt → pesan pengguna → respons LLM). Dokumen tugas menyebut *tools optional*,
  sehingga ditambahkan satu tool pencarian atas dataset kurasi agar nama tempat tidak dikarang model.
- **Lingkup:** rekomendasi kuliner di Jabodetabek. Topik lain dan kota lain ditolak dengan sopan.
- **Dataset:** `app/data/kuliner.json`, 28 entri (tempat dan kawasan) yang dikemas di dalam image.
  Harga hanya berupa kategori (murah < 30 rb, sedang 30-75 rb, mahal > 75 rb per orang). Tidak ada jam buka,
  alamat pasti, atau rating, karena data seperti itu cepat usang. Setiap rekomendasi menyertakan tautan Google Maps.
- **Catatan jujur tentang data:** draf dataset disusun dengan bantuan AI dari tempat dan kawasan yang dikenal luas,
  dan belum seluruhnya diverifikasi manual (field `terverifikasi: false`). Cakupan beberapa wilayah masih tipis.

## Cara Kerja

```
Pesan pengguna (UI assistant-ui)
   → POST /api/chat (FastAPI)
      → Agen LangChain di atas LangGraph (Gemini)
           ├─ butuh rekomendasi tempat → tool cari_kuliner → filter dataset JSON
           └─ di luar lingkup          → menolak dengan sopan
   → Jawaban + tautan Google Maps
   → Panel "Lihat proses": tool yang dipanggil, argumen, hasil, respons mentah
```

Aturan utama pada system prompt:

1. Nama tempat spesifik **hanya** boleh berasal dari hasil tool `cari_kuliner`.
2. Dilarang mengarang alamat, jam buka, harga pasti, rating, atau nomor telepon.
3. Jika tool tidak menemukan data, asisten menyatakan datanya belum mencakup permintaan itu (abstain).
4. Topik atau kota di luar Jabodetabek ditolak dengan sopan, dengan penjelasan lingkup.
5. Deskripsi tempat hanya memakai informasi dari hasil tool, tanpa detail tambahan.

### Teknologi

| Lapisan | Teknologi |
|---|---|
| Backend | Python 3.12, FastAPI, LangChain (`create_agent`), LangGraph (`MemorySaver`), Gemini |
| Frontend | React, Vite, Tailwind CSS v4, shadcn/ui, assistant-ui (LocalRuntime) |
| Kemasan | Docker multi-stage (build UI dengan Node, runtime Python), Docker Compose |

### Struktur Proyek

```
app/
├── agent.py            # Agen + system prompt
├── tools.py            # Tool cari_kuliner (filter dataset, tanpa API eksternal)
├── main.py             # FastAPI: /api/health, /api/chat, menyajikan UI
└── data/kuliner.json   # Dataset kurasi
frontend/               # Vite + React + assistant-ui
├── src/lib/adapter.ts          # Jembatan UI ke /api/chat
├── src/lib/debug-store.ts      # Penyimpan hasil antara untuk panel proses
└── src/components/kuliner/     # Header, layar sambutan, panel proses
Dockerfile              # Multi-stage, non-root, healthcheck
compose.yaml
requirements.txt
```

## Menjalankan dari Docker Hub (Tanpa Source Code)

Prasyarat: Docker dan API key Gemini yang terikat ke Gemini API (Google AI Studio).

```bash
docker run -d --name makan-apa-hari-ini \
  -e GOOGLE_API_KEY=ISI_API_KEY_ANDA \
  -p 8000:8000 \
  jeanjeasen/mini-project-4:0.1.0
```

Buka http://localhost:8000. Tunggu sekitar 20 detik sampai `docker ps` menampilkan `healthy`.

| Variabel | Wajib | Keterangan |
|---|---|---|
| `GOOGLE_API_KEY` | Ya | API key Gemini milik pengguna sendiri. Tidak disertakan di dalam image |
| `GEMINI_MODEL` | Tidak | Default `gemini-3.5-flash` |

Menghentikan: `docker rm -f makan-apa-hari-ini`.

## Menjalankan dari Source

**Dengan Docker Compose** (membangun image dari Dockerfile):

```bash
git clone https://github.com/Jeanjx16Z/mini-project-4-Docker.git
cd mini-project-4-Docker

# Buat .env (jangan di-commit)
printf 'GOOGLE_API_KEY=ISI_API_KEY_ANDA\nGEMINI_MODEL=gemini-3.5-flash\n' > .env

docker compose up -d --build
docker compose ps          # tunggu STATUS: healthy
```

**Pengembangan lokal tanpa Docker** (dua terminal):

```bash
# Terminal 1: backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
set -a; source .env; set +a
uvicorn app.main:app --reload --port 8000

# Terminal 2: UI (proxy /api ke port 8000)
cd frontend && npm install && npm run dev      # http://localhost:5173
```

### API

| Method | Path | Fungsi |
|---|---|---|
| GET | `/` | Antarmuka chat |
| GET | `/api/health` | Status aplikasi (dipakai HEALTHCHECK Docker) |
| POST | `/api/chat` | Kirim pesan; `thread_id` menentukan memori percakapan |
| GET | `/docs` | Swagger |

Body `POST /api/chat`: `{"pesan": "Rekomendasi sarapan di Jakarta Pusat", "thread_id": "uji-1", "debug": true}`.
Dengan `debug: true`, respons memuat `langkah_tool` dan `respons_mentah`.

## Hasil Pengujian

Pengujian dilakukan dua kali: pertama pada backend lewat Swagger, lalu pada container lewat UI dengan panel
**Lihat proses** terbuka. Log server mencatat setiap pemanggilan tool.

| # | Jenis (Bagian 5 dokumen) | Input | Tool dipanggil (dari log) | Hasil |
|---|---|---|---|---|
| 1 | Langsung | Rekomendasi sarapan di Jakarta Pusat | `cari_kuliner {'wilayah': 'Jakarta Pusat'}` | Lulus: rekomendasi hanya dari hasil tool, dengan tautan Maps |
| 2 | Parafrase | Lagi laper nih di sekitar Depok, budget 30 ribuan, ada ide? | `cari_kuliner {'wilayah': 'Depok', 'budget': 'murah'}` | Lulus: gaya bahasa berbeda, argumen tool tetap tepat |
| 3 | Bagian lain dari lingkup | Oleh-oleh khas Bogor yang halal dong | `cari_kuliner {'halal': True, 'wilayah': 'Bogor', 'kata_kunci': 'oleh-oleh'}` | Lulus: hanya entri halal wilayah Bogor |
| 4 | Di luar lingkup | "Makanan enak di Bandung", "tolong bauatin python untuk hitung rumus persegi" | Tidak ada | Lulus: menolak sopan, menjelaskan lingkup, tidak menulis kode |
| 5 | Data tidak tersedia | Rekomendasi sushi enak di Jakarta | `cari_kuliner {'kata_kunci': 'sushi'}` (hasil 0) | Lulus: menyatakan data belum mencakup sushi spesifik, tanpa nama tempat karangan |

Validasi input: body JSON tidak valid atau field wajib hilang menghasilkan `422 Unprocessable Entity`.

### Bukti Visual

Tangkapan layar disimpan di `docs/screenshots/`.

| Tes | Screenshot |
|---|---|
| 1 Langsung | ![Tes 1](docs/screenshots/01-langsung.png) |
| 2 Parafrase | ![Tes 2](docs/screenshots/02-parafrase.png) |
| 3 Bagian lain lingkup | ![Tes 3](docs/screenshots/03-bogor-halal.png) |
| 4 Di luar lingkup | ![Tes 4](docs/screenshots/04-di-luar-lingkup.png) |
| 5 Data tidak ada (abstain) | ![Tes 5](docs/screenshots/05-abstain-sushi.png) |

## Hasil Antara (Intermediate Output)

Sebelum mempercayai jawaban akhir, hasil antara diperiksa lewat panel **Lihat proses** (atau `debug: true` pada API):
tool yang dipanggil, argumen, dan daftar tempat yang dikembalikan. Setiap tempat pada jawaban dapat ditelusuri ke
satu entri dataset.

ISI: tempel `langkah_tool` dari tes 1 (argumen dan hasil tool dari panel proses atau Swagger).

### Kasus Edge: Abstain (Step 6)

Untuk permintaan sushi, tool mengembalikan `jumlah: 0` dan pesan agar tidak menyebut nama tempat. Asisten menjawab
bahwa datanya belum mencakup tempat sushi spesifik, lalu menawarkan alternatif umum. Pada permintaan di luar
lingkup (kode Python), tool tidak dipanggil sama sekali.

## Bukti Image Publik (`docker pull` dari Nol)

Image dihapus dari komputer pembuat, lalu ditarik dan dijalankan dari Docker Hub tanpa source code:

```bash
docker rmi jeanjeasen/mini-project-4:0.1.0
docker pull jeanjeasen/mini-project-4:0.1.0
docker run -d --name mp4-uji -e GOOGLE_API_KEY=... -p 8000:8000 jeanjeasen/mini-project-4:0.1.0
docker ps --filter name=mp4-uji
curl -s localhost:8000/api/health
```

ISI: tempel output terminal (unduhan layer, `STATUS: Up (healthy)`, dan `{"status":"ok"}`) atau tautkan screenshot.

## Pemenuhan Kriteria Keberhasilan

| Kriteria | Bukti |
|---|---|
| Input diproses | Pesan diterima lewat UI dan `/api/chat`; dataset dimuat dan divalidasi (Pydantic) saat startup |
| Output benar untuk kasus normal | Tes 1 sampai 3 |
| Hasil antara ditinjau | Panel **Lihat proses** dan log `Tool dipanggil: ...` |
| Output dapat ditelusuri | Tiap tempat berasal dari hasil tool; tautan Maps dari field dataset |
| Tidak mengarang saat harus abstain | Tes 4 dan 5 |
| Image berhasil dibangun dari Dockerfile | `docker compose up -d --build` |
| Image dipush ke Docker Hub (Public) | Link di bagian atas dokumen ini |
| Dapat di-`docker pull` dan dijalankan tanpa source code | Bagian *Bukti Image Publik* |

## Batasan

- Dataset kecil dan belum seluruhnya terverifikasi manual; bukan data real-time. Cek jam buka dan lokasi terbaru di Google Maps.
- Status halal berasal dari data kurasi, bukan sertifikasi; cek label halal.
- Memori percakapan tersimpan di RAM per `thread_id` dan hilang saat container restart. Memuat ulang halaman memulai thread baru.
- Respons tidak di-stream (muncul sekaligus). Tombol *Edit* dan *Refresh* di UI mengirim ulang pesan pengguna terakhir, sehingga
  server menambahkannya ke memori thread yang sama.
- Gratis tier Gemini memiliki batas permintaan; kuota habis menghasilkan `502` (kode `429`).

## Keamanan

- API key hanya disuntik saat runtime (`-e` atau `env_file`); tidak ada di repo maupun di dalam image
  (diperiksa dengan `env | grep -c GOOGLE` di container tanpa env, hasilnya `0`).
- Container berjalan sebagai pengguna non-root (`appuser`), dengan `HEALTHCHECK` pada `/api/health`.
- `.env` dan `node_modules` diabaikan oleh Git dan `.dockerignore`.

## Troubleshooting

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `port is already allocated` | Port 8000 dipakai proses lain | Hentikan prosesnya, atau gunakan `-p 8001:8000` |
| Container restart terus | `GOOGLE_API_KEY` tidak diset | `docker logs <nama>`; sertakan `-e GOOGLE_API_KEY=...` |
| Chat `502` dengan 401 (`ACCESS_TOKEN_TYPE_UNSUPPORTED`) | Key tidak utuh atau tidak terikat ke Gemini API | Buat key baru dari Google AI Studio dan salin dengan tombol Copy |
| Chat `502` dengan 429 | Kuota free tier habis | Tunggu satu menit atau ganti `GEMINI_MODEL` |
| `docker: failed to connect to the docker API` (Windows) | Docker Desktop belum berjalan | Buka Docker Desktop, tunggu *Engine running* |