"""Kept so `python generate_image.py ...` keeps working. Same as the `flux-image` command."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from flux_image_mcp.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())