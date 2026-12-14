"""Tool pencarian kuliner berbasis dataset kurasi (tanpa API eksternal)."""
import json
from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import quote_plus

from langchain_core.tools import tool
from pydantic import BaseModel, Field

DATA_PATH = Path(__file__).parent / "data" / "kuliner.json"
BATAS_HASIL = 5

Wilayah = Literal[
    "Jakarta Pusat", "Jakarta Selatan", "Jakarta Barat", "Jakarta Timur",
    "Jakarta Utara", "Bogor", "Depok", "Tangerang", "Tangerang Selatan", "Bekasi",
]
Budget = Literal["murah", "sedang", "mahal"]


class Tempat(BaseModel):
    """Skema satu entri dataset; divalidasi saat dimuat agar data rusak gagal lebih awal."""

    id: str
    nama: str
    tipe: Literal["tempat", "kawasan"]
    wilayah: list[str]
    area: str
    jenis_masakan: list[str]
    hidangan: list[str]
    harga: Budget
    halal: Literal["ya", "unknown"]
    maps_query: str
    catatan: str
    terverifikasi: bool = False

    def teks_cari(self) -> str:
        """Teks gabungan huruf kecil untuk pencocokan kata kunci (catatan sengaja tidak ikut)."""
        return " ".join([self.nama, self.area, *self.jenis_masakan, *self.hidangan]).casefold()


@lru_cache(maxsize=1)
def _indeks() -> tuple[tuple[Tempat, str], ...]:
    """Muat dataset sekali dan simpan teks pencarian yang sudah dihitung (cache)."""
    mentah = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return tuple((t, t.teks_cari()) for t in (Tempat.model_validate(x) for x in mentah))


def _format(t: Tempat) -> dict:
    """Ubah entri menjadi dict hasil tool, lengkap dengan tautan Google Maps."""
    data = t.model_dump(exclude={"maps_query"})
    data["maps_url"] = "https://www.google.com/maps/search/?api=1&query=" + quote_plus(t.maps_query)
    return data


def cari(
    wilayah: str | None = None,
    kata_kunci: str | None = None,
    budget: str | None = None,
    halal: bool = False,
    batas: int = BATAS_HASIL,
) -> dict:
    """Filter dataset (AND antar kriteria). Fungsi murni agar mudah diuji tanpa LLM."""
    token = kata_kunci.casefold().split() if kata_kunci else []
    cocok: list[Tempat] = []
    for t, teks in _indeks():
        if wilayah and "Semua" not in t.wilayah and wilayah not in t.wilayah:
            continue
        if budget and t.harga != budget:
            continue
        if halal and t.halal != "ya":
            continue
        if token and not all(k in teks for k in token):
            continue
        cocok.append(t)

    cocok.sort(key=lambda t: t.tipe != "tempat")  # tempat spesifik lebih dulu, urutan lain stabil
    if not cocok:
        return {
            "jumlah": 0,
            "hasil": [],
            "pesan": "Tidak ada data yang cocok. Jangan menyebut nama tempat spesifik; "
                     "katakan bahwa data belum mencakup permintaan ini.",
        }
    terpilih = cocok[:batas]
    return {
        "jumlah": len(cocok),
        "hasil": [_format(t) for t in terpilih],
        "pesan": f"Menampilkan {len(terpilih)} dari {len(cocok)} data yang cocok.",
    }


class CariKulinerInput(BaseModel):
    """Argumen tool; deskripsi field dibaca LLM untuk menentukan cara memanggil."""

    wilayah: Wilayah | None = Field(
        default=None, description="Wilayah Jabodetabek. Kosongkan jika pengguna tidak menyebutnya."
    )
    kata_kunci: str | None = Field(
        default=None,
        description="Satu atau dua kata: jenis masakan atau hidangan (mis. 'soto', 'seafood', 'oleh-oleh'). Bukan kalimat.",
    )
    budget: Budget | None = Field(
        default=None, description="murah (<30 rb), sedang (30-75 rb), mahal (>75 rb) per orang."
    )
    halal: bool = Field(default=False, description="True jika pengguna meminta makanan halal.")


@tool("cari_kuliner", args_schema=CariKulinerInput)
def cari_kuliner(
    wilayah: str | None = None,
    kata_kunci: str | None = None,
    budget: str | None = None,
    halal: bool = False,
) -> dict:
    """Cari tempat atau kawasan kuliner di Jabodetabek dari dataset kurasi.
    Satu-satunya sumber yang sah untuk nama tempat spesifik."""
    return cari(wilayah=wilayah, kata_kunci=kata_kunci, budget=budget, halal=halal)
