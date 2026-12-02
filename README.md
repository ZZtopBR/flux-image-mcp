# FLUX Image Generator — MCP Tool for Claude

[![tests](https://github.com/ZZtopBR/flux-image-mcp/actions/workflows/tests.yml/badge.svg)](https://github.com/ZZtopBR/flux-image-mcp/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

Generate images directly inside Claude using [FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) — one of the best open-source image models available today.

Claude doesn't generate images natively. This tool bridges that gap: install it once and Claude will be able to create images on demand from any conversation.

---

## How it works

This is an **MCP server** (Model Context Protocol — Anthropic's open standard for extending Claude with external tools). Once installed, Claude detects image requests automatically and calls this server in the background. You just talk to Claude normally.

```
You: "Generate a photo of a futuristic city at night, 16:9"
Claude: [calls generate_image tool] → saves the image locally and confirms
```

---

## Prerequisites

- **Python 3.10+** — check with `python3 --version`
- **Claude Desktop** or **Claude Code CLI**
- **HuggingFace account** (free) — for your API token

---

## Installation

### 1. Nothing to clone

With [uv](https://docs.astral.sh/uv/) installed, Claude starts the server straight from GitHub (step 3). If you prefer pip:

```bash
pip install git+https://github.com/ZZtopBR/flux-image-mcp
```

That gives two commands: `flux-image-mcp` (the server) and `flux-image` (the standalone CLI).

### 2. Get your HuggingFace token

1. Create a free account at [huggingface.co](https://huggingface.co)
2. Go to [Settings → Tokens](https://huggingface.co/settings/tokens)
3. Create a **Read** token and copy it
4. Accept the [FLUX.1-schnell license](https://huggingface.co/black-forest-labs/FLUX.1-schnell)

### 3. Connect to Claude

#### Claude Code CLI

```bash
claude mcp add flux-image-generator -s user -e HF_TOKEN=hf_your_token_here \
  -- uvx --from git+https://github.com/ZZtopBR/flux-image-mcp flux-image-mcp
```

#### Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "flux-image-generator": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/ZZtopBR/flux-image-mcp", "flux-image-mcp"],
      "env": { "HF_TOKEN": "hf_your_token_here" }
    }
  }
}
```

Restart Claude Desktop. A hammer icon confirms the tool is connected. Older setups that run `python /path/to/flux-image-mcp/server.py` keep working.

---

## Usage

Just ask Claude naturally:

```
"Generate an image of an astronaut riding a horse on Mars"
"Create a 16:9 wallpaper of a Japanese temple in autumn"
"Draw a minimalist logo for a coffee shop"
```

### Aspect ratios

| Option | Resolution  | Best for                        |
|--------|-------------|---------------------------------|
| `1:1`  | 1024 × 1024 | Social media, general use       |
| `16:9` | 1360 × 768  | Wallpapers, YouTube thumbnails  |
| `9:16` | 768 × 1360  | Phone wallpapers, Stories       |
| `4:3`  | 1024 × 768  | Presentations, classic photos   |
| `3:4`  | 768 × 1024  | Portraits, book covers          |

Images are saved to `~/generated_images/`.

---

## Standalone CLI

Works without Claude too:

```bash
flux-image "a futuristic city" --size 16:9 --count 2
```

(`python generate_image.py ...` from a clone does the same.)

---

## Tests

Hugging Face is replaced by a fake, so the tests need no token and no network:

```bash
pip install .
python -m unittest discover -s tests -v
```

They run on every push in GitHub Actions (Python 3.10 and 3.12).

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Tool not in Claude Code | Run from inside repo folder; check `echo $HF_TOKEN` |
| No hammer in Desktop | Quit + relaunch; verify absolute paths; check JSON syntax |
| `HF_TOKEN is not set` | Export token or add to Desktop config `env` block |
| 403 from HuggingFace | Accept the model license on the HF model page |
| Slow generation | 10–30s is normal for the free API |

---

## License

MIT

---

*Built with [FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) by Black Forest Labs and [MCP](https://modelcontextprotocol.io) by Anthropic.*
