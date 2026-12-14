"""API chat asisten kuliner Jabodetabek."""
import logging

from fastapi import FastAPI, HTTPException
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import BaseModel, Field

from app.agent import MODEL, agent

logger = logging.getLogger("kuliner")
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
    langkah_tool: list[LangkahTool] | None = None  # hanya saat debug=true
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
    respons = ChatResponse(jawaban=pesan[-1].text, model=MODEL)
    if req.debug:
        idx = max(i for i, m in enumerate(pesan) if isinstance(m, HumanMessage))
        respons.langkah_tool = _ekstrak_langkah(pesan[idx + 1:])
        respons.respons_mentah = str(pesan[-1].content)
    return respons
