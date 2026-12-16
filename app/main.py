"""API chat asisten kuliner Jabodetabek."""
import json
import logging

from fastapi import FastAPI, HTTPException
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import BaseModel, Field

from app.agent import MODEL, agent
from pathlib import Path

from fastapi.staticfiles import StaticFiles

# Logger uvicorn agar pesan INFO tampil bersama access log di terminal
logger = logging.getLogger("uvicorn.error")
app = FastAPI(title="Asisten Kuliner Jabodetabek")


class ChatRequest(BaseModel):
    pesan: str = Field(min_length=1, max_length=2000)
    thread_id: str = Field(default="default", min_length=1, max_length=64)
    debug: bool = False


class LangkahTool(BaseModel):
    nama: str
    argumen: dict
    hasil: str | None = None


class ChatResponse(BaseModel):
    jawaban: str
    model: str
    langkah_tool: list[LangkahTool] | None = None  # hanya saat debug=true (giliran ini saja)
    respons_mentah: str | None = None  # hanya saat debug=true


def _ekstrak_langkah(pesan_baru: list) -> list[LangkahTool]:
    """Pasangkan setiap pemanggilan tool dengan hasilnya (hasil antara untuk ditinjau)."""
    langkah: dict[str, LangkahTool] = {}
    for m in pesan_baru:
        if isinstance(m, AIMessage):
            for tc in m.tool_calls:
                langkah[tc["id"]] = LangkahTool(nama=tc["name"], argumen=tc["args"])
        elif isinstance(m, ToolMessage) and m.tool_call_id in langkah:
            langkah[m.tool_call_id].hasil = str(m.content)
    return list(langkah.values())


def _bersihkan_konten(konten) -> str:
    """Tampilkan konten mentah tanpa blob 'extras' (signature) agar mudah dibaca."""
    if isinstance(konten, str):
        return konten
    blok = [
        {k: v for k, v in b.items() if k != "extras"} if isinstance(b, dict) else b
        for b in konten
    ]
    return json.dumps(blok, ensure_ascii=False, indent=2, default=str)


@app.get("/api/health")
def health() -> dict:
    """Dipakai HEALTHCHECK Docker."""
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    """Proses satu giliran percakapan; thread_id menentukan memori."""
    try:
        hasil = agent.invoke(
            {"messages": [HumanMessage(content=req.pesan)]},
            config={"configurable": {"thread_id": req.thread_id}},
        )
    except Exception as exc:  # error upstream: kuota, key, jaringan
        logger.exception("Gagal memanggil agen")
        raise HTTPException(status_code=502, detail=f"Gagal memanggil LLM ({type(exc).__name__})") from exc

    pesan = hasil["messages"]
    idx = max(i for i, m in enumerate(pesan) if isinstance(m, HumanMessage))
    langkah = _ekstrak_langkah(pesan[idx + 1:])

    # Jejak audit di log server untuk setiap request, bukan hanya saat debug
    for l in langkah:
        logger.info("Tool dipanggil: %s %s", l.nama, l.argumen)
    if not langkah:
        logger.info("Tidak ada tool dipanggil pada giliran ini (thread=%s)", req.thread_id)

    respons = ChatResponse(jawaban=pesan[-1].text, model=MODEL)
    if req.debug:
        respons.langkah_tool = langkah
        respons.respons_mentah = _bersihkan_konten(pesan[-1].content)
    return respons

# UI hasil build Vite, disajikan satu port dengan API. Hanya dipasang jika folder ada
# (saat pengembangan UI memakai server Vite sendiri).
STATIC_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if STATIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="ui")
else:
    logger.warning("Folder UI tidak ditemukan: %s (hanya API yang aktif)", STATIC_DIR)