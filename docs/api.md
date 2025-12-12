# HTTP API Reference

Agent provides a REST API and WebSocket endpoint for programmatic access. This is ideal for agent-to-agent communication or building custom interfaces.

## Starting the Server

```bash
agent serve --port 8080
```

The server provides:
- REST endpoints for queries and skill invocation
- SSE (Server-Sent Events) for streaming responses
- WebSocket for real-time bidirectional communication
- OpenAPI documentation at `/docs`

## Base URL

```
http://localhost:8080
```

## Authentication

Currently, the API does not require authentication. For production use, consider adding a reverse proxy with authentication.

---

## REST Endpoints

### Health Check

#### `GET /health`

Check server health and status.

**Response:**

```json
{
  "status": "ok",
  "version": "0.1.0",
  "skills_loaded": 1
}
```

#### `GET /`

Get API information.

**Response:**

```json
{
  "name": "Agent API",
  "version": "0.1.0",
  "docs": "/docs"
}
```

---

### Queries

#### `POST /query`

Send a natural language query to the agent.

**Request Body:**

```json
{
  "prompt": "Generate an image of a sunset",
  "skills": ["imagegen"],       // optional: limit to specific skills
  "stream": true,               // optional: enable SSE streaming (default: true)
  "system_prompt": "..."        // optional: custom system prompt
}
```

**Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `prompt` | string | Yes | Natural language query |
| `skills` | array | No | Skills to enable (null = all) |
| `stream` | boolean | No | Enable SSE streaming (default: true) |
| `system_prompt` | string | No | Custom system prompt |

**Streaming Response (SSE):**

When `stream: true` (default), the response is a stream of Server-Sent Events:

```
event: message
data: {"content": "I'll generate", "done": false}

event: message
data: {"content": " an image", "done": false}

event: message
data: {"content": "", "done": true}
```

**Non-Streaming Response:**

When `stream: false`, returns a single JSON response:

```json
{
  "content": "I'll generate an image of a sunset...",
  "done": true,
  "metadata": {}
}
```

**Examples:**

```bash
# Streaming request
curl -N -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello, what can you do?"}'

# Non-streaming request
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello", "stream": false}'

# With specific skills
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Generate a sunset image", "skills": ["imagegen"]}'
```

**Python Example:**

```python
import httpx

async def query_agent(prompt: str):
    async with httpx.AsyncClient() as client:
        async with client.stream(
            "POST",
            "http://localhost:8080/query",
            json={"prompt": prompt},
        ) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    print(data["content"], end="", flush=True)
                    if data["done"]:
                        break
```

---

### Skills

#### `GET /skills`

List all available skills.

**Response:**

```json
[
  {
    "name": "imagegen",
    "description": "Generate and edit images from text prompts...",
    "version": "1.0.0",
    "tools": ["generate_image", "edit_image", "list_providers"]
  }
]
```

#### `GET /skills/{skill_name}`

Get information about a specific skill.

**Response:**

```json
{
  "name": "imagegen",
  "description": "Generate and edit images from text prompts...",
  "version": "1.0.0",
  "tools": ["generate_image", "edit_image", "list_providers"]
}
```

**Error (404):**

```json
{
  "detail": "Skill not found: unknown_skill"
}
```

#### `GET /skills/{skill_name}/tools`

List tools in a skill with their schemas.

**Response:**

```json
[
  {
    "name": "generate_image",
    "description": "Generate an image from a text prompt.",
    "input_schema": {
      "type": "object",
      "properties": {
        "prompt": {
          "type": "string",
          "description": "Text description of the image to generate"
        },
        "provider": {
          "type": "string",
          "description": "Provider (google, google-pro)"
        },
        "aspect_ratio": {
          "type": "string",
          "description": "Aspect ratio (1:1, 16:9, etc.)"
        },
        "resolution": {
          "type": "string",
          "description": "Resolution (1K, 2K, 4K)"
        }
      },
      "required": ["prompt"]
    }
  }
]
```

#### `POST /skills/{skill_name}/invoke`

Directly invoke a skill tool without going through the LLM.

**Request Body:**

```json
{
  "tool": "generate_image",
  "args": {
    "prompt": "a sunset over mountains",
    "aspect_ratio": "16:9"
  }
}
```

**Response:**

```json
{
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Generated image: ./attachments/20240115_sunset_over.png\nMarkdown: ![a sunset over mountains](./attachments/20240115_sunset_over.png)"
      }
    ],
    "metadata": {
      "image_path": "./attachments/20240115_sunset_over.png",
      "markdown": "![a sunset over mountains](./attachments/20240115_sunset_over.png)",
      "provider": "google"
    }
  },
  "is_error": false
}
```

**Error Response:**

```json
{
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Error: API key not found..."
      }
    ],
    "is_error": true
  },
  "is_error": true
}
```

**Examples:**

```bash
# Generate image
curl -X POST http://localhost:8080/skills/imagegen/invoke \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "generate_image",
    "args": {"prompt": "a cyberpunk city"}
  }'

# Edit image
curl -X POST http://localhost:8080/skills/imagegen/invoke \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "edit_image",
    "args": {
      "prompt": "add a rainbow",
      "input_images": ["./photo.png"]
    }
  }'

# List providers
curl -X POST http://localhost:8080/skills/imagegen/invoke \
  -H "Content-Type: application/json" \
  -d '{"tool": "list_providers", "args": {}}'
```

---

## WebSocket

### `WebSocket /ws`

Real-time bidirectional communication.

**Connection:**

```javascript
const ws = new WebSocket('ws://localhost:8080/ws');
```

**Client Messages:**

```json
// Query
{
  "type": "query",
  "prompt": "Hello, what can you do?",
  "skills": ["imagegen"]  // optional
}

// Ping
{
  "type": "ping"
}

// New session
{
  "type": "new_session"
}
```

**Server Messages:**

```json
// Content chunk
{
  "type": "content",
  "data": "I can help you with..."
}

// Tool call
{
  "type": "tool_call",
  "data": {
    "name": "mcp__imagegen__generate_image",
    "args": {"prompt": "sunset"}
  }
}

// Query complete
{
  "type": "done"
}

// Error
{
  "type": "error",
  "data": "Error message"
}

// Pong response
{
  "type": "pong"
}

// Session cleared
{
  "type": "session_cleared",
  "data": "session-uuid"
}
```

**JavaScript Example:**

```javascript
const ws = new WebSocket('ws://localhost:8080/ws');

ws.onopen = () => {
  console.log('Connected');
  ws.send(JSON.stringify({
    type: 'query',
    prompt: 'Generate an image of a sunset'
  }));
};

ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);

  switch (msg.type) {
    case 'content':
      process.stdout.write(msg.data);
      break;
    case 'tool_call':
      console.log('Tool called:', msg.data.name);
      break;
    case 'done':
      console.log('\nComplete');
      break;
    case 'error':
      console.error('Error:', msg.data);
      break;
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};
```

**Python Example:**

```python
import asyncio
import websockets
import json

async def chat():
    async with websockets.connect('ws://localhost:8080/ws') as ws:
        # Send query
        await ws.send(json.dumps({
            'type': 'query',
            'prompt': 'Generate an image of a sunset'
        }))

        # Receive responses
        while True:
            msg = json.loads(await ws.recv())

            if msg['type'] == 'content':
                print(msg['data'], end='', flush=True)
            elif msg['type'] == 'done':
                print('\nComplete')
                break
            elif msg['type'] == 'error':
                print(f"Error: {msg['data']}")
                break

asyncio.run(chat())
```

---

## OpenAPI Documentation

Interactive API documentation is available at:

- **Swagger UI**: `http://localhost:8080/docs`
- **ReDoc**: `http://localhost:8080/redoc`

---

## Error Handling

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad request (invalid arguments) |
| 404 | Resource not found |
| 500 | Internal server error |

### Error Response Format

```json
{
  "detail": "Error message"
}
```

---

## Rate Limiting

The API does not implement rate limiting. For production deployments, use a reverse proxy like nginx or Caddy with rate limiting configured.

---

## CORS

CORS is enabled for all origins by default. For production, configure allowed origins appropriately.

---

## Next Steps

- [TUI Guide](tui.md) - Interactive terminal interface
- [Agent Integration](agents/integration.md) - Agent-to-agent communication patterns
- [Creating Skills](skills/creating.md) - Build custom skills
