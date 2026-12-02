#!/usr/bin/env python3
"""
Standalone CLI — generate images with FLUX.1-schnell without Claude.
Usage: flux-image "a mountain at sunrise" --output photo.png
   or: python generate_image.py "a mountain at sunrise" --output photo.png
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from huggingface_hub import InferenceClient

# One place for the model, provider and sizes: the MCP server and this CLI share them.
from flux_image_mcp import server as _server

OUTPUT_DIR = _server.OUTPUT_DIR
MODEL_NAME = _server.MODEL_NAME
PROVIDER   = _server.PROVIDER
_SIZE_DIMS = _server._SIZE_DIMS


def get_api_key() -> str:
    key = os.environ.get("HF_TOKEN", "").strip()
    if not key:
        print(
            "Error: HF_TOKEN environment variable is not set.\n"
            "Get your token at https://huggingface.co/settings/tokens\n"
            "Then: export HF_TOKEN=hf_your_token_here",
            file=sys.stderr,
        )
        sys.exit(1)
    return key


def generate(prompt: str, output: str | None, count: int, size: str) -> list[str]:
    OUTPUT_DIR.mkdir(exist_ok=True)
    client = InferenceClient(provider=PROVIDER, api_key=get_api_key())
    width, height = _SIZE_DIMS[size]

    print(f"Generating {count} image(s) with {MODEL_NAME}...")
    saved = []
    for i in range(count):
        img = client.text_to_image(prompt, model=MODEL_NAME, width=width, height=height)
        if output and count == 1:
            filename = OUTPUT_DIR / output
        else:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = OUTPUT_DIR / f"image_{ts}_{i + 1}.png"
        img.save(str(filename))
        saved.append(str(filename))
        print(f"Saved: {filename}")
    return saved


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="flux-image", description="Generate images with FLUX.1-schnell")
    parser.add_argument("prompt", help="Image description")
    parser.add_argument("--output", "-o", help="Output filename")
    parser.add_argument("--count", "-n", type=int, default=1, choices=[1, 2, 3, 4])
    parser.add_argument("--size", "-s", default="1:1",
                        choices=list(_SIZE_DIMS),
                        help="Image aspect ratio")
    args = parser.parse_args(argv)
    paths = generate(args.prompt, args.output, args.count, args.size)
    return 0 if paths else 1


if __name__ == "__main__":
    sys.exit(main())
