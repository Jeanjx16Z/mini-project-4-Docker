# ---------- Stage 1: build UI (Node), tidak ikut ke image akhir ----------
FROM node:22-slim AS ui
WORKDIR /ui

# Salin manifest dulu agar layer dependency ter-cache selama lockfile tidak berubah
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# ---------- Stage 2: runtime (Python) ----------
FROM python:3.12-slim

# Log langsung tampil, tanpa file .pyc dan cache pip
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Jalankan sebagai non-root
RUN useradd --create-home --uid 10001 appuser

COPY requirements.txt .
RUN pip install -r requirements.txt

# Kode backend (termasuk app/data/kuliner.json) dan hasil build UI
COPY app ./app
COPY --from=ui /ui/dist ./frontend/dist

USER appuser
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]