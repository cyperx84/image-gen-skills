---
name: imagegen
description: Generate and edit images from text prompts using multiple AI providers (Google Gemini/Nano Banana, Replicate FLUX, Together AI). Use when user requests image generation, editing existing images, creating visuals for notes, or asks to generate/edit and embed images in markdown files. Supports provider routing, image editing, prompt refinement, and automatic vault embedding.
---

# Image Generation & Editing Skill

Generate and edit images via configurable providers, embed results in markdown notes.

## Quick Start

```bash
# Generate with Nano Banana (fast)
python scripts/generate.py generate "a sunset over mountains"

# Generate with Nano Banana Pro (4K, thinking)
python scripts/generate.py generate "cyberpunk city" --provider google-pro --resolution 4K

# Edit an image
python scripts/generate.py edit "add a wizard hat" --input photo.png

# Edit with multiple reference images (Nano Banana Pro supports up to 14)
python scripts/generate.py edit "combine these into a group photo" --input person1.png --input person2.png
```

## Workflow

### Generation
1. **Parse request** - Extract prompt, provider preference, output location
2. **Route to provider** - Use configured or specified provider
3. **Generate image** - Call provider API
4. **Save to vault** - Save image to attachments folder
5. **Return markdown** - Output embed syntax: `![alt](./attachments/filename.png)`

### Editing
1. **Parse request** - Extract prompt, input images, output location
2. **Load input images** - Read and encode images as base64
3. **Route to provider** - Use google or google-pro (editing supported)
4. **Edit image** - Call provider API with images + prompt
5. **Save result** - Save edited image to attachments
6. **Return markdown** - Output embed syntax

## Provider Configuration

Read `.imagegen.yaml` in vault root or use defaults:

```yaml
default_provider: google
output_dir: ./attachments
filename_pattern: "{timestamp}_{prompt_slug}"

providers:
  google:
    model: gemini-2.5-flash-image  # Nano Banana (fast)
    api_key_env: GEMINI_API_KEY
  google-pro:
    model: gemini-3-pro-image-preview  # Nano Banana Pro (advanced)
    api_key_env: GEMINI_API_KEY
  replicate:
    model: black-forest-labs/flux-schnell
    api_key_env: REPLICATE_API_TOKEN
  together:
    model: black-forest-labs/FLUX.1-schnell
    api_key_env: TOGETHER_API_KEY
```

## Google Gemini Models (Nano Banana)

| Model | Codename | Features |
|-------|----------|----------|
| `gemini-2.5-flash-image` | Nano Banana | Fast generation, editing |
| `gemini-3-pro-image-preview` | Nano Banana Pro | Thinking mode, 4K output, Google Search grounding, up to 14 reference images, advanced editing |

### Aspect Ratios
`1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`

### Resolutions (Nano Banana Pro only)
`1K`, `2K`, `4K`

## Editing Capabilities

Nano Banana supports various editing operations:

- **Add elements**: "add a rainbow to the sky"
- **Remove elements**: "remove the person in the background"  
- **Style transfer**: "make this look like a watercolor painting"
- **Modify attributes**: "change the car color to red"
- **Composite images**: Use multiple input images to create new scenes
- **Character consistency**: Use reference images to maintain character appearance

## CLI Commands

```bash
# Generate
python scripts/generate.py generate "prompt" [options]
python scripts/generate.py gen "prompt"  # alias
python scripts/generate.py g "prompt"    # short alias

# Edit
python scripts/generate.py edit "prompt" --input image.png [options]
python scripts/generate.py e "prompt" -i image.png  # short alias

# Config
python scripts/generate.py config         # show current config
python scripts/generate.py config --init  # create .imagegen.yaml
```

## MCP Integration

When MCP server is available, use tools:

```json
// Generate
{
  "tool": "generate_image",
  "params": {
    "prompt": "sunset over mountains",
    "provider": "google-pro",
    "resolution": "4K"
  }
}

// Edit
{
  "tool": "edit_image",
  "params": {
    "prompt": "add a wizard hat",
    "input_images": ["./photo.png"],
    "provider": "google-pro"
  }
}
```

## Error Handling

- Missing API key → Prompt user to set environment variable
- Rate limit → Suggest waiting or switching provider
- Invalid prompt → Return validation error with suggestions
- Input image not found → Return file path error
