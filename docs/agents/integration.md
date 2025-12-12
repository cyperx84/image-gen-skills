# Agent-to-Agent Integration

This guide covers how other AI agents can interact with the Agent system programmatically.

## Overview

Agent provides multiple interfaces for programmatic access:

| Interface | Best For |
|-----------|----------|
| REST API | Simple request-response patterns |
| SSE Streaming | Real-time response streaming |
| WebSocket | Bidirectional, multi-turn conversations |
| Direct Invocation | Bypass LLM for known tool calls |

## Quick Start

### Start the Server

```bash
agent serve --port 8080
```

### Make a Request

```bash
curl -X POST http://localhost:8080/skills/imagegen/invoke \
  -H "Content-Type: application/json" \
  -d '{"tool": "generate_image", "args": {"prompt": "sunset"}}'
```

---

## Direct Skill Invocation

The most efficient method for agent-to-agent communication. Bypasses the LLM entirely.

### REST API

```python
import httpx
import asyncio

async def invoke_skill(skill: str, tool: str, args: dict) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"http://localhost:8080/skills/{skill}/invoke",
            json={"tool": tool, "args": args}
        )
        return response.json()

# Generate image
result = asyncio.run(invoke_skill(
    "imagegen",
    "generate_image",
    {"prompt": "a sunset over mountains", "aspect_ratio": "16:9"}
))

print(result["result"]["metadata"]["image_path"])
```

### JavaScript/TypeScript

```typescript
async function invokeSkill(skill: string, tool: string, args: object) {
  const response = await fetch(`http://localhost:8080/skills/${skill}/invoke`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ tool, args })
  });
  return response.json();
}

// Generate image
const result = await invokeSkill('imagegen', 'generate_image', {
  prompt: 'cyberpunk city',
  aspect_ratio: '16:9'
});

console.log(result.result.metadata.image_path);
```

---

## Natural Language Queries

For complex tasks where the LLM should decide which tools to use.

### Streaming with SSE

```python
import httpx
import json

async def query_agent(prompt: str, skills: list[str] = None):
    async with httpx.AsyncClient() as client:
        async with client.stream(
            "POST",
            "http://localhost:8080/query",
            json={"prompt": prompt, "skills": skills}
        ) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    event = json.loads(line[6:])
                    yield event

# Use it
async for event in query_agent("Generate an image of a sunset"):
    if event.get("content"):
        print(event["content"], end="", flush=True)
    if event.get("done"):
        print("\n--- Done ---")
```

### Non-Streaming

```python
import httpx

async def query_agent_sync(prompt: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8080/query",
            json={"prompt": prompt, "stream": False}
        )
        return response.json()["content"]

result = await query_agent_sync("What skills do you have?")
print(result)
```

---

## WebSocket for Multi-Turn

Best for maintaining conversation context.

### Python Client

```python
import asyncio
import websockets
import json

async def chat_session():
    async with websockets.connect('ws://localhost:8080/ws') as ws:
        # First message
        await ws.send(json.dumps({
            'type': 'query',
            'prompt': 'Generate an image of a sunset'
        }))

        # Receive response
        content = ""
        while True:
            msg = json.loads(await ws.recv())
            if msg['type'] == 'content':
                content += msg['data']
            elif msg['type'] == 'done':
                break

        print(f"Response: {content}")

        # Follow-up (context preserved)
        await ws.send(json.dumps({
            'type': 'query',
            'prompt': 'Now make it more dramatic'
        }))

        # Receive follow-up response
        while True:
            msg = json.loads(await ws.recv())
            if msg['type'] == 'content':
                print(msg['data'], end='')
            elif msg['type'] == 'done':
                break

asyncio.run(chat_session())
```

### JavaScript Client

```javascript
class AgentClient {
  constructor(url = 'ws://localhost:8080/ws') {
    this.ws = new WebSocket(url);
    this.responseHandlers = [];
  }

  async connect() {
    return new Promise((resolve, reject) => {
      this.ws.onopen = () => resolve();
      this.ws.onerror = (err) => reject(err);

      this.ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        for (const handler of this.responseHandlers) {
          handler(msg);
        }
      };
    });
  }

  async query(prompt, skills = null) {
    return new Promise((resolve) => {
      let content = '';

      const handler = (msg) => {
        if (msg.type === 'content') {
          content += msg.data;
        } else if (msg.type === 'done') {
          this.responseHandlers = this.responseHandlers.filter(h => h !== handler);
          resolve(content);
        }
      };

      this.responseHandlers.push(handler);

      this.ws.send(JSON.stringify({
        type: 'query',
        prompt,
        skills
      }));
    });
  }

  newSession() {
    this.ws.send(JSON.stringify({ type: 'new_session' }));
  }

  close() {
    this.ws.close();
  }
}

// Usage
const client = new AgentClient();
await client.connect();

const response1 = await client.query('Generate an image of a cat');
console.log(response1);

const response2 = await client.query('Now add a hat to it');
console.log(response2);

client.close();
```

---

## Discovering Capabilities

Before invoking skills, discover what's available.

### List Skills

```python
async def get_skills():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8080/skills")
        return response.json()

skills = await get_skills()
for skill in skills:
    print(f"{skill['name']}: {skill['description']}")
    print(f"  Tools: {', '.join(skill['tools'])}")
```

### Get Tool Schema

```python
async def get_tool_schema(skill: str, tool: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://localhost:8080/skills/{skill}/tools")
        tools = response.json()
        for t in tools:
            if t['name'] == tool:
                return t['input_schema']
        return None

schema = await get_tool_schema("imagegen", "generate_image")
print(json.dumps(schema, indent=2))
```

---

## Error Handling

### HTTP Errors

```python
async def safe_invoke(skill: str, tool: str, args: dict):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"http://localhost:8080/skills/{skill}/invoke",
                json={"tool": tool, "args": args},
                timeout=60.0
            )

            if response.status_code == 404:
                return {"error": "Skill or tool not found"}
            if response.status_code == 400:
                return {"error": "Invalid arguments"}
            if response.status_code != 200:
                return {"error": f"HTTP {response.status_code}"}

            result = response.json()
            if result.get("is_error"):
                return {"error": result["result"]["content"][0]["text"]}

            return result["result"]

        except httpx.TimeoutException:
            return {"error": "Request timeout"}
        except Exception as e:
            return {"error": str(e)}
```

### WebSocket Errors

```python
async def resilient_chat():
    while True:
        try:
            async with websockets.connect('ws://localhost:8080/ws') as ws:
                # ... chat logic ...
                pass
        except websockets.ConnectionClosed:
            print("Connection lost, reconnecting...")
            await asyncio.sleep(1)
        except Exception as e:
            print(f"Error: {e}")
            break
```

---

## Patterns for AI Agents

### Tool Selection Pattern

Let your agent decide which tool to use based on capability discovery.

```python
class SmartAgent:
    def __init__(self, base_url="http://localhost:8080"):
        self.base_url = base_url
        self.skills_cache = None

    async def discover_skills(self):
        if self.skills_cache is None:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}/skills")
                self.skills_cache = response.json()
        return self.skills_cache

    async def find_tool_for_task(self, task_description: str) -> tuple[str, str] | None:
        """Find appropriate skill and tool for a task."""
        skills = await self.discover_skills()

        # Simple keyword matching (your agent would use LLM)
        if "image" in task_description.lower():
            if "edit" in task_description.lower():
                return ("imagegen", "edit_image")
            return ("imagegen", "generate_image")

        return None

    async def execute_task(self, task: str, args: dict) -> dict:
        tool_info = await self.find_tool_for_task(task)
        if not tool_info:
            return {"error": "No suitable tool found"}

        skill, tool = tool_info

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/skills/{skill}/invoke",
                json={"tool": tool, "args": args}
            )
            return response.json()
```

### Pipeline Pattern

Chain multiple operations.

```python
async def image_pipeline(prompt: str, style: str) -> str:
    """Generate image then apply style."""

    # Step 1: Generate base image
    result1 = await invoke_skill("imagegen", "generate_image", {
        "prompt": prompt
    })
    image_path = result1["result"]["metadata"]["image_path"]

    # Step 2: Apply style
    result2 = await invoke_skill("imagegen", "edit_image", {
        "prompt": f"apply {style} style",
        "input_images": [image_path]
    })

    return result2["result"]["metadata"]["image_path"]

# Use it
final_image = await image_pipeline(
    "a landscape with mountains",
    "watercolor painting"
)
```

### Retry Pattern

Handle transient failures.

```python
import asyncio
from functools import wraps

def with_retry(max_attempts=3, delay=1.0):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay * (attempt + 1))
            raise last_error
        return wrapper
    return decorator

@with_retry(max_attempts=3, delay=2.0)
async def reliable_generate(prompt: str):
    return await invoke_skill("imagegen", "generate_image", {"prompt": prompt})
```

---

## Performance Tips

1. **Use Direct Invocation** - Skip the LLM when you know which tool to call
2. **Reuse Connections** - Use connection pooling for HTTP clients
3. **WebSocket for Multi-Turn** - Avoid HTTP overhead for conversations
4. **Batch When Possible** - Group related operations
5. **Cache Skill Discovery** - Don't fetch skill list on every request

---

## Security Considerations

1. **Network Isolation** - Don't expose the API publicly without auth
2. **Input Validation** - Sanitize all inputs before sending
3. **Rate Limiting** - Implement client-side rate limiting
4. **Timeout Handling** - Set appropriate timeouts
5. **Error Logging** - Log errors for debugging

---

## Next Steps

- [HTTP API Reference](../api.md) - Complete API documentation
- [Creating Skills](../skills/creating.md) - Build custom skills
- [Architecture](../architecture.md) - System design
