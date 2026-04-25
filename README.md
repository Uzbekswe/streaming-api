# 🚀 Streaming LLM API

A lightweight **FastAPI** server that exposes a local [Ollama](https://ollama.com/) model over HTTP with real-time **Server-Sent Events (SSE)** streaming — plus a standard blocking endpoint for comparison.

---

## ✨ Features

| Feature | Details |
|---|---|
| **Streaming endpoint** | Token-by-token SSE stream via `POST /chat/stream` |
| **Full response endpoint** | Blocking, returns full reply + token usage via `POST /chat/full` |
| **Multi-turn conversations** | Pass `history` in any request to maintain context |
| **OpenAI-compatible client** | Talks to Ollama through its OpenAI-compatible REST API |
| **Nginx-friendly** | Sets `X-Accel-Buffering: no` so proxies don't swallow the stream |

---

## 🧱 Tech Stack

- **[FastAPI](https://fastapi.tiangolo.com/)** — async web framework
- **[Uvicorn](https://www.uvicorn.org/)** — ASGI server
- **[Ollama](https://ollama.com/)** — local LLM runtime (model: `llama3.2:3b`)
- **[OpenAI Python SDK](https://github.com/openai/openai-python)** — used as the HTTP client against Ollama's OpenAI-compatible endpoint
- **[Pydantic](https://docs.pydantic.dev/)** — request validation

---

## 📋 Prerequisites

1. **Python 3.11+**
2. **Ollama** installed and running locally
   ```
   # Install Ollama: https://ollama.com/download
   ollama serve          # starts the Ollama daemon on port 11434
   ollama pull llama3.2:3b   # download the model used by this API
   ```

---

## ⚙️ Setup

```
# 1. Clone the repo
git clone https://github.com/Uzbekswe/streaming-api.git
cd streaming-api

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the API server
uvicorn main:app --reload
```

The server will be available at `http://localhost:8000`.

---

## 🔌 API Reference

### `GET /`
Health check — confirms the server is alive and shows the active model.

**Response**
```
{ "status": "ok", "model": "llama3.2:3b" }
```

---

### `POST /chat/stream`
Streams the model's reply token-by-token using **Server-Sent Events**.

**Request body**
```
{
  "message": "string",       // required — the user's message
  "history": [               // optional — prior conversation turns
    { "role": "user",      "content": "..." },
    { "role": "assistant", "content": "..." }
  ]
}
```

**SSE response format** — each event looks like:
```
data: {"token": "Hello"}

data: {"token": " there"}

data: [DONE]
```

**Example (curl)**
```
curl -s -N \
  -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "explain what a transformer is in 4 sentences"}'
```

---

### `POST /chat/full`
Waits for the complete response and returns it in a single JSON object, along with token usage stats.

**Request body** — same as `/chat/stream`.

**Response**
```
{
  "response": "Gradient descent is ...",
  "tokens": {
    "input": 42,
    "output": 118,
    "total": 160
  }
}
```

**Example (curl)**
```
curl -s \
  -X POST http://localhost:8000/chat/full \
  -H "Content-Type: application/json" \
  -d '{"message": "what is gradient descent?"}' | python3 -m json.tool
```

---

## 🧪 Running the Test Suite

A shell script (`test.sh`) covers all four major scenarios:

```
chmod +x test.sh
./test.sh
```

| Test | What it checks |
|---|---|
| **Test 1** | Health check (`GET /`) |
| **Test 2** | Streaming response, visible chunk-by-chunk |
| **Test 3** | Full (non-streaming) response with token counts |
| **Test 4** | Multi-turn conversation via the `history` field |

> Make sure the API server is running before executing the tests.

---

## 🗂️ Project Structure

```
streaming-api/
├── main.py           # FastAPI app — all endpoints and stream logic
├── requirements.txt  # Pinned Python dependencies
├── test.sh           # curl-based integration tests
└── README.md         # You are here
```

---

## ⚙️ Configuration

All tuneable constants live at the top of `main.py`:

| Constant | Default | Description |
|---|---|---|
| `MODEL` | `llama3.2:3b` | Ollama model to use |
| `BASE_URL` | `http://localhost:11434/v1` | Ollama's OpenAI-compatible base URL |
| `SYSTEM_PROMPT` | `"You are a helpful assistant..."` | Default system instruction |

---

## 💡 Why Streaming?

Streaming via SSE lets the client **start rendering tokens immediately** instead of waiting for the full generation to finish. This dramatically improves perceived latency — especially for longer answers. The `/chat/full` endpoint exists purely for comparison so you can feel the difference.

---

## 📄 License

MIT — do whatever you want with it.