# ImageGen Skill

The ImageGen skill provides AI-powered image generation and editing using Google Gemini (Nano Banana).

## Overview

| Property | Value |
|----------|-------|
| Name | `imagegen` |
| Version | 1.0.0 |
| Provider | Google Gemini |
| Models | Nano Banana, Nano Banana Pro |

## Setup

### API Key

Get a Google AI Studio API key from: https://aistudio.google.com/apikey

Set the environment variable:

```bash
export GEMINI_API_KEY="your-api-key"
```

### Verify Setup

```bash
agent skill run imagegen list_providers
```

Expected output:
```
Available providers:
  - google: gemini-2.0-flash-preview-image-generation (ready)
  - google-pro: gemini-2.0-flash-preview-image-generation (ready)
```

## Tools

### `generate_image`

Generate an image from a text prompt.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `prompt` | string | Yes | Text description of the image |
| `provider` | string | No | Provider: `google` or `google-pro` |
| `output_path` | string | No | Output file or directory |
| `aspect_ratio` | string | No | Aspect ratio (default: `1:1`) |
| `resolution` | string | No | Resolution: `1K`, `2K`, `4K` |

**Aspect Ratios:**
- `1:1` - Square (default)
- `16:9` - Landscape widescreen
- `9:16` - Portrait (mobile)
- `4:3` - Standard landscape
- `3:4` - Standard portrait
- `21:9` - Ultra-wide

**Resolutions:**
- `1K` - Standard (default)
- `2K` - High resolution
- `4K` - Ultra high resolution (google-pro only)

**Examples:**

```bash
# Basic generation
agent skill run imagegen generate_image -p "a sunset over mountains"

# With aspect ratio
agent skill run imagegen generate_image -a '{
  "prompt": "cyberpunk city at night",
  "aspect_ratio": "16:9"
}'

# High resolution
agent skill run imagegen generate_image -a '{
  "prompt": "detailed portrait",
  "provider": "google-pro",
  "resolution": "4K"
}'

# Custom output path
agent skill run imagegen generate_image -a '{
  "prompt": "logo design",
  "output_path": "./images/logo.png"
}'
```

**Via Natural Language:**

```bash
agent run "Generate an image of a sunset over mountains"
agent run "Create a 16:9 cyberpunk cityscape"
agent run "Generate a 4K portrait photo"
```

### `edit_image`

Edit an existing image with a text prompt.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `prompt` | string | Yes | Description of the edit |
| `input_images` | array | Yes | List of input image paths |
| `provider` | string | No | Provider (default: `google-pro`) |
| `output_path` | string | No | Output file or directory |
| `aspect_ratio` | string | No | Output aspect ratio |

**Supported Edits:**

- **Add elements**: "add a rainbow to the sky"
- **Remove elements**: "remove the person in the background"
- **Style transfer**: "make this look like a watercolor painting"
- **Modify attributes**: "change the car color to red"
- **Composite images**: Combine multiple input images

**Examples:**

```bash
# Simple edit
agent skill run imagegen edit_image -a '{
  "prompt": "add a wizard hat",
  "input_images": ["./photo.png"]
}'

# Style transfer
agent skill run imagegen edit_image -a '{
  "prompt": "convert to oil painting style",
  "input_images": ["./landscape.jpg"]
}'

# Remove element
agent skill run imagegen edit_image -a '{
  "prompt": "remove the person in the background",
  "input_images": ["./beach.png"]
}'

# Multiple input images
agent skill run imagegen edit_image -a '{
  "prompt": "combine these into a group photo",
  "input_images": ["./person1.png", "./person2.png", "./person3.png"]
}'
```

**Via Natural Language:**

```bash
agent run "Add sunglasses to the person in ./photo.png"
agent run "Make ./landscape.jpg look like a watercolor painting"
```

### `list_providers`

List available image generation providers.

**Parameters:** None

**Example:**

```bash
agent skill run imagegen list_providers
```

**Output:**
```
Available providers:
  - google: gemini-2.0-flash-preview-image-generation (ready)
  - google-pro: gemini-2.0-flash-preview-image-generation (ready)
```

## Providers

### Google (Nano Banana)

Fast generation for quick iterations.

```bash
agent skill run imagegen generate_image -a '{
  "prompt": "sunset",
  "provider": "google"
}'
```

### Google Pro (Nano Banana Pro)

Advanced features:
- Higher resolution (up to 4K)
- Better quality
- Thinking mode for complex prompts
- Support for up to 14 reference images

```bash
agent skill run imagegen generate_image -a '{
  "prompt": "detailed architectural visualization",
  "provider": "google-pro",
  "resolution": "4K"
}'
```

## Configuration

### Default Configuration

The skill uses sensible defaults:

```yaml
default_provider: google
output_dir: ./attachments
filename_pattern: "{timestamp}_{prompt_slug}"
```

### Custom Configuration

Create `.imagegen.yaml` in your project root:

```yaml
default_provider: google-pro
output_dir: ./images
filename_pattern: "{timestamp}_{prompt_slug}"

providers:
  google:
    model: gemini-2.0-flash-preview-image-generation
    api_key_env: GEMINI_API_KEY
  google-pro:
    model: gemini-2.0-flash-preview-image-generation
    api_key_env: GEMINI_API_KEY
```

## Output

### File Location

Generated images are saved to:
1. Specified `output_path` if provided
2. Or `./attachments/` directory (default)

Filenames follow the pattern: `{timestamp}_{prompt_slug}.png`

Example: `20240115_143052_sunset_over_mountains.png`

### Response Format

```json
{
  "content": [{
    "type": "text",
    "text": "Generated image: ./attachments/20240115_sunset.png\nMarkdown: ![sunset](./attachments/20240115_sunset.png)"
  }],
  "metadata": {
    "image_path": "./attachments/20240115_sunset.png",
    "markdown": "![sunset](./attachments/20240115_sunset.png)",
    "provider": "google"
  }
}
```

## API Usage

### REST API

```bash
# Generate image
curl -X POST http://localhost:8080/skills/imagegen/invoke \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "generate_image",
    "args": {
      "prompt": "a futuristic city",
      "aspect_ratio": "16:9"
    }
  }'

# Edit image
curl -X POST http://localhost:8080/skills/imagegen/invoke \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "edit_image",
    "args": {
      "prompt": "add neon lights",
      "input_images": ["./city.png"]
    }
  }'
```

### Python

```python
from agent.skills.registry import SkillRegistry

registry = SkillRegistry.get_instance()
registry.load_skills()

imagegen = registry.get_skill("imagegen")

# Generate
result = await imagegen.invoke_tool("generate_image", {
    "prompt": "a beautiful landscape",
    "aspect_ratio": "16:9"
})
print(result["metadata"]["image_path"])

# Edit
result = await imagegen.invoke_tool("edit_image", {
    "prompt": "add dramatic clouds",
    "input_images": ["./landscape.png"]
})
```

## Troubleshooting

### "API key not found"

Set the `GEMINI_API_KEY` environment variable:

```bash
export GEMINI_API_KEY="your-key"
```

### "No image returned"

The API might reject certain prompts. Try:
- Rephrasing the prompt
- Using a different aspect ratio
- Using google-pro for complex prompts

### "Image file not found" (edit)

Ensure the input image path is correct and accessible:

```bash
# Check if file exists
ls -la ./photo.png

# Use absolute path if needed
agent skill run imagegen edit_image -a '{
  "prompt": "add hat",
  "input_images": ["/full/path/to/photo.png"]
}'
```

### Slow generation

- 4K images take longer to generate
- Google-pro uses "thinking mode" which adds latency
- Network conditions affect speed

## Limitations

- Maximum 14 input images for editing (google-pro)
- Some prompts may be rejected by content filters
- Large images may take several minutes
- API rate limits apply

## Next Steps

- [Creating Skills](creating.md) - Build your own skill
- [CLI Reference](../cli.md) - Command-line usage
- [API Reference](../api.md) - HTTP API details
