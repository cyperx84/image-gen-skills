# Installation

This guide covers installing Agent and configuring it for use.

## Prerequisites

- **Python 3.11+** - Required for modern type hints and async features
- **uv** (recommended) or pip - Package manager
- **API Keys** - Claude API key, optionally Gemini for image generation

## Installation Methods

### Using uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package manager.

```bash
# Clone repository
git clone <repository-url>
cd agent

# Create virtual environment and install
uv venv
uv pip install -e .

# Install with development dependencies
uv pip install -e ".[dev]"
```

### Using pip

```bash
# Clone repository
git clone <repository-url>
cd agent

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or: .venv\Scripts\activate  # Windows

# Install
pip install -e .

# With development dependencies
pip install -e ".[dev]"
```

### From PyPI (Future)

```bash
pip install agent-cli
```

## Configuration

### Environment Variables

Agent uses environment variables for configuration. Create a `.env` file in your project root or export them directly.

```bash
# Required: Claude API key
export AGENT_ANTHROPIC_API_KEY="sk-ant-..."

# Optional: Image generation
export GEMINI_API_KEY="..."

# Optional: Server settings
export AGENT_API_HOST="127.0.0.1"
export AGENT_API_PORT="8080"

# Optional: Logging
export AGENT_LOG_LEVEL="INFO"  # DEBUG, INFO, WARNING, ERROR
```

### Configuration File

You can also use a `.env` file:

```bash
# .env
AGENT_ANTHROPIC_API_KEY=sk-ant-...
GEMINI_API_KEY=...
AGENT_API_PORT=8080
```

### Available Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `AGENT_ANTHROPIC_API_KEY` | None | Claude API key (required for agent queries) |
| `AGENT_API_HOST` | `127.0.0.1` | HTTP API bind host |
| `AGENT_API_PORT` | `8080` | HTTP API bind port |
| `AGENT_LOG_LEVEL` | `INFO` | Logging verbosity |
| `AGENT_USER_SKILLS_DIR` | `~/.agent/skills` | User-level skills directory |
| `AGENT_LOCAL_SKILLS_DIR` | `./skills` | Project-level skills directory |
| `AGENT_DEFAULT_MODEL` | `claude-sonnet-4-20250514` | Default Claude model |

### Skill-Specific Configuration

Each skill may have its own configuration. For example, the imagegen skill:

```bash
# Google Gemini (for image generation)
export GEMINI_API_KEY="..."

# Or create .imagegen.yaml in project root
```

## Verifying Installation

```bash
# Check CLI is working
uv run agent --help

# Check version
uv run agent version

# List available skills
uv run agent skill list

# Test with a simple query (requires API key)
uv run agent run "Hello, what skills do you have?"
```

## Directory Structure

After installation, you'll have:

```
your-project/
├── .env                    # Your configuration
├── .venv/                  # Virtual environment
├── skills/                 # Project-level skills
│   └── imagegen/          # Built-in image generation
└── ...
```

User-level skills go in:

```
~/.agent/
└── skills/                 # User skills (available to all projects)
    └── your-skill/
        ├── SKILL.md
        └── skill.py
```

## Troubleshooting

### "API key not set"

Ensure `AGENT_ANTHROPIC_API_KEY` is set:

```bash
# Check if set
echo $AGENT_ANTHROPIC_API_KEY

# Set it
export AGENT_ANTHROPIC_API_KEY="sk-ant-..."
```

### "No skills found"

Check that skills directory exists and contains valid skills:

```bash
# List skills directory
ls -la ./skills/

# Each skill needs SKILL.md and skill.py
ls ./skills/imagegen/
```

### Import errors

Ensure you're in the virtual environment:

```bash
# Activate venv
source .venv/bin/activate

# Or use uv run
uv run agent ...
```

### Module not found

Reinstall with editable mode:

```bash
uv pip install -e .
```

## Updating

```bash
# Pull latest changes
git pull

# Reinstall
uv pip install -e ".[dev]"
```

## Uninstalling

```bash
# Remove package
pip uninstall agent

# Remove virtual environment
rm -rf .venv

# Remove user configuration
rm -rf ~/.agent
```

## Next Steps

- [Learn the CLI](cli.md)
- [Explore the TUI](tui.md)
- [Create your own skill](skills/creating.md)
