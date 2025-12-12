# Multi-Provider Image Generation Skills

> **Comprehensive example repository demonstrating how to build extensible AI image generation skills with multiple provider integrations**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

A production-ready, educational reference implementation showcasing how to integrate multiple AI image generation providers into a unified skill system. Perfect for developers building AI agents, Claude Code skills, or custom image generation workflows.

## ✨ Features

- **🎯 Multi-Provider Architecture**: Unified interface for multiple image generation APIs
- **✅ Working Implementation**: Fully functional Google Gemini (Nano Banana) provider
- **📚 Educational Templates**: 5 template providers demonstrating different API patterns
- **🔌 Extensible Design**: Router pattern for easy provider addition
- **📊 Telemetry Ready**: Built-in infrastructure for metrics and cost tracking
- **🔧 Production Ready**: Type hints, error handling, comprehensive testing
- **📖 Extensive Documentation**: Step-by-step guides and architectural deep-dives

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/image-gen-skills.git
cd image-gen-skills

# Install with uv
uv venv
uv pip install -e ".[dev]"

# Set up API key (Google Gemini)
export GEMINI_API_KEY="your-key-from-aistudio.google.com"

# Generate your first image
uv run agent skill run imagegen generate_image -p "a cyberpunk robot holding a sign"

# List available providers
uv run agent skill list
```

## 🎨 Provider Comparison

| Provider | Status | Model | Resolution | Editing | Speed | Cost/Image | Notes |
|----------|--------|-------|------------|---------|-------|------------|-------|
| **Google Gemini** | ✅ Working | gemini-2.5-flash-image | 1K | ✅ Yes | Fast | $0.039 | Reference implementation |
| OpenAI DALL-E 3 | 📝 Template | dall-e-3 | 2K | ✅ Yes | Medium | $0.040 | URL-based retrieval pattern |
| Replicate | 📝 Template | flux-schnell | 1K | ❌ No | Very Fast | $0.003 | Async polling pattern |
| Stability AI | 📝 Template | sdxl-1024 | 1K | ✅ Yes | Medium | $0.035 | Advanced parameters |
| Together AI | 📝 Template | FLUX.1-schnell | 1K | ❌ No | Very Fast | $0.0004 | Cost-effective |
| Hugging Face | 📝 Template | sdxl-base | 1K | Varies | Medium | Free tier | Community models |

**Legend:**
- ✅ **Working**: Fully implemented and tested
- 📝 **Template**: Educational example with implementation guide

## 📦 Installation

### As a Claude Code Skill

```bash
# Install dependencies
uv pip install -e .

# The skill is auto-discovered via entry points
uv run agent skill list
```

### Standalone Usage

```python
from skills.imagegen.skill import ImageGenSkill
from pathlib import Path

skill = ImageGenSkill()

# Generate image
await skill.generate_image({
    "prompt": "a sunset over mountains",
    "provider": "google",
    "aspect_ratio": "16:9"
})

# List providers
providers = await skill.list_providers({})
print(providers)
```

## 🏗️ Architecture

```
┌─────────────────┐
│  ImageGenSkill  │ ← Main skill orchestrator
└────────┬────────┘
         │
    ┌────▼─────┐
    │  Router  │ ← Provider selection & factory
    └────┬─────┘
         │
    ┌────▼──────────────────────────────┐
    │         Provider Registry         │
    ├───────────┬──────────┬───────────┤
    │  Google   │  OpenAI  │ Replicate │ ... (7 providers)
    │ (Working) │(Template)│(Template) │
    └───────────┴──────────┴───────────┘
```

### Key Components

- **Router**: Factory pattern for provider selection
- **BaseProvider**: Abstract base class defining provider interface
- **Config System**: YAML + environment variables
- **Telemetry**: Optional metrics collection (future)

## 🛠️ Implementing a New Provider

Want to add a new provider? Follow our step-by-step guide:

1. **Create Provider Class** (inherit from `BaseProvider`)
2. **Implement** `generate()` and `edit()` methods
3. **Register** in router
4. **Add Configuration**
5. **Test** interface compliance

See [Provider Creation Guide](docs/skills/imagegen/providers/creating.md) for detailed instructions.

### Example: Adding a Custom Provider

```python
from skills.imagegen.providers.base import BaseProvider
from pathlib import Path

class MyProvider(BaseProvider):
    """My custom image generation provider."""

    @property
    def supported_aspect_ratios(self) -> list[str]:
        return ["1:1", "16:9"]

    async def generate(self, prompt: str, output_path: Path, **kwargs) -> None:
        # Your implementation here
        pass

    async def edit(self, prompt: str, output_path: Path,
                   input_images: list, **kwargs) -> None:
        # Your implementation here
        pass

# Register with router
from skills.imagegen.router import ProviderRouter
ProviderRouter.register_provider("myprovider", MyProvider)
```

## 📖 Documentation

- **[Architecture Overview](docs/skills/imagegen/architecture.md)**: System design and patterns
- **[Provider Creation Guide](docs/skills/imagegen/providers/creating.md)**: Step-by-step tutorial
- **[Provider Comparison](docs/skills/imagegen/providers/overview.md)**: Detailed feature comparison
- **[Usage Guide](docs/skills/imagegen/usage.md)**: Common workflows and examples
- **[Contributing](skills/imagegen/CONTRIBUTING.md)**: How to contribute

### Provider-Specific Guides

- [Google Gemini](docs/skills/imagegen/providers/google.md) - Working reference implementation
- [OpenAI DALL-E](docs/skills/imagegen/providers/openai.md) - URL-based retrieval pattern
- [Replicate](docs/skills/imagegen/providers/replicate.md) - Async polling pattern
- [Stability AI](docs/skills/imagegen/providers/stability.md) - Advanced parameters
- [Together AI](docs/skills/imagegen/providers/together.md) - Cost-effective FLUX
- [Hugging Face](docs/skills/imagegen/providers/huggingface.md) - Community models

## 🎯 Use Cases

### For Developers
- **Learn** how to integrate multiple AI APIs
- **Reference** implementation for similar projects
- **Template** for building custom image generation tools
- **Understand** design patterns (Factory, Strategy, Template Method)

### For AI Agents
- **Claude Code Skills**: Drop-in image generation capability
- **Custom Agents**: Unified interface for any provider
- **Workflow Automation**: Generate images programmatically

### For Researchers
- **Compare** different models and providers
- **Track** costs and performance metrics
- **Experiment** with different prompting strategies

## 🧪 Examples

```bash
# Generate with specific provider
uv run agent skill run imagegen generate_image \
    -p "a futuristic city" \
    --provider google-pro \
    --aspect_ratio 16:9 \
    --resolution 4K

# Edit existing image
uv run agent skill run imagegen edit_image \
    -p "add a rainbow" \
    --input_images ./photo.png

# List all providers and their status
uv run agent skill run imagegen list_providers
```

See [skills/imagegen/examples/](skills/imagegen/examples/) for more examples:
- `basic_generation.py` - Simple image generation
- `batch_generation.py` - Generate multiple images
- `provider_comparison.py` - Compare outputs across providers
- `cost_tracking.py` - Track costs with telemetry
- `custom_provider.py` - Template for custom providers

## 🧪 Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=skills/imagegen

# Lint and format
uv run ruff check .
uv run ruff format .
```

## 🌟 Design Patterns Demonstrated

This repository showcases several important software design patterns:

1. **Factory Pattern** (Router): Runtime provider selection
2. **Template Method** (BaseProvider): Defining algorithm skeleton
3. **Strategy Pattern** (Providers): Interchangeable algorithms
4. **Decorator Pattern** (Telemetry): Optional feature addition
5. **Configuration Pattern**: YAML + env vars + defaults

Perfect for learning how to build extensible, maintainable systems!

## 🤝 Contributing

We welcome contributions! Whether it's:

- ✅ Implementing a template provider
- 📝 Improving documentation
- 🐛 Fixing bugs
- ✨ Adding new features
- 📊 Adding tests

See [CONTRIBUTING.md](skills/imagegen/CONTRIBUTING.md) for guidelines.

### Implementing a Template Provider

The template providers in this repo are intentionally unimplemented - they serve as educational examples. If you'd like to implement one:

1. Fork the repository
2. Implement the provider following the template
3. Add tests
4. Submit a PR

We especially welcome:
- OpenAI DALL-E 3 implementation
- Replicate FLUX implementation
- Stability AI SD3 implementation

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini** for the excellent Nano Banana image generation models
- **OpenAI**, **Replicate**, **Stability AI**, **Together AI**, **Hugging Face** for their APIs
- The **Claude Code** team for the agent skill framework

## 📬 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/image-gen-skills/issues)
- **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/image-gen-skills/discussions)

---

**Built with ❤️ as an educational reference for the AI developer community**

*This repository is designed to be both a working tool and a learning resource. Whether you're building your first AI integration or your hundredth, we hope it helps!*

🤖 *Generated with [Claude Code](https://claude.com/claude-code)*
