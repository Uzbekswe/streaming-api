#!/bin/bash

echo "=== Test 1: Health check ==="
curl -s http://localhost:8000/ | python3 -m json.tool

echo ""
echo "=== Test 2: Streaming response (watch it arrive chunk by chunk) ==="
curl -s -N \
  -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "explain what a transformer is in 4 sentences"}'

echo ""
echo "=== Test 3: Full (non-streaming) response ==="
curl -s \
  -X POST http://localhost:8000/chat/full \
  -H "Content-Type: application/json" \
  -d '{"message": "what is gradient descent?"}' | python3 -m json.tool

echo ""
echo "=== Test 4: Multi-turn with history ==="
curl -s -N \
  -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "message": "what was the first thing i asked you?",
    "history": [
      {"role": "user", "content": "my name is Muhammad"},
      {"role": "assistant", "content": "Nice to meet you Muhammad!"}
    ]
  }'
