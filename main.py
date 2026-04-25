import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from openai import OpenAI
from pydantic import BaseModel

# ── config ──────────────────────────────────────────────
MODEL = "llama3.2:3b"
BASE_URL = "http://localhost:11434/v1"
SYSTEM_PROMPT = "You are a helpful assistant. Be concise and clear."

# ── setup ───────────────────────────────────────────────
app = FastAPI(title="Streaming LLM API")
client = OpenAI(base_url=BASE_URL, api_key="ollama")


# ── request schema ──────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []  # optional — caller can send conversation history


# ── stream generator ────────────────────────────────────
def stream_generator(messages: list[dict]):
    """
    Calls Ollama with stream=True and yields chunks in
    Server-Sent Events (SSE) format — the standard protocol
    browsers and curl use to consume streaming HTTP responses.
    """
    stream = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,
        timeout=30,
    )

    for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        if delta:
            # SSE format: each event is "data: ...\n\n"
            payload = json.dumps({"token": delta})
            yield f"data: {payload}\n\n"

    # signal the client that the stream is finished
    yield "data: [DONE]\n\n"


# ── endpoints ───────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "model": MODEL}


@app.post("/chat/stream")
def chat_stream(request: ChatRequest):
    messages = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + request.history
        + [{"role": "user", "content": request.message}]
    )

    return StreamingResponse(
        stream_generator(messages),
        media_type="text/event-stream",  # ← tells client this is SSE
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # ← prevents nginx from buffering
        },
    )


@app.post("/chat/full")
def chat_full(request: ChatRequest):
    """
    Non-streaming version — same endpoint, waits for full response.
    Good to have for comparison — shows why streaming feels faster to users.
    """
    messages = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + request.history
        + [{"role": "user", "content": request.message}]
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        timeout=30,
    )

    return {
        "response": response.choices[0].message.content,
        "tokens": {
            "input": response.usage.prompt_tokens,
            "output": response.usage.completion_tokens,
            "total": response.usage.total_tokens,
        },
    }
