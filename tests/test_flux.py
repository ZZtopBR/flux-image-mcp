"""Offline tests: Hugging Face is replaced by a fake that returns a small image.

Run: python -m unittest discover -s tests -v
"""

import asyncio
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from flux_image_mcp import cli, server  # noqa: E402


class FakeClient:
    calls = []

    def __init__(self, provider=None, api_key=None):
        self.provider, self.api_key = provider, api_key

    def text_to_image(self, prompt, model, width, height):
        FakeClient.calls.append((prompt, model, width, height))
        return Image.new("RGB", (8, 8), "red")


@mock.patch.dict(os.environ, {"HF_TOKEN": "hf_test"})
class FluxTest(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp(prefix="flux_"))
        FakeClient.calls = []
        self.patches = [
            mock.patch.object(server, "InferenceClient", FakeClient),
            mock.patch.object(cli, "InferenceClient", FakeClient),
            mock.patch.object(server, "OUTPUT_DIR", self.out),
            mock.patch.object(cli, "OUTPUT_DIR", self.out),
            mock.patch.object(server, "_open_file", lambda p: None),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.out, ignore_errors=True)

    def test_tool_saves_png_with_size(self):
        result = server.generate_image("a red square", "16:9")
        saved = Path(result[0].text.split("Image saved to: ")[1])
        self.assertTrue(saved.is_file())
        self.assertEqual(FakeClient.calls[0][2:], (1360, 768))
        self.assertEqual(FakeClient.calls[0][1], server.MODEL_NAME)

    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            server.generate_image("x", "2:1")
        self.assertEqual(FakeClient.calls, [])

    def test_missing_token(self):
        with mock.patch.dict(os.environ, {"HF_TOKEN": ""}):
            with self.assertRaises(RuntimeError):
                server.generate_image("x")

    def test_cli_count_and_output(self):
        self.assertEqual(cli.main(["a cat", "--count", "2", "--size", "9:16"]), 0)
        self.assertEqual(len(list(self.out.glob("*.png"))), 2)
        self.assertEqual(cli.main(["a dog", "-o", "dog.png"]), 0)
        self.assertTrue((self.out / "dog.png").is_file())

    def test_cli_and_server_share_settings(self):
        self.assertIs(cli._SIZE_DIMS, server._SIZE_DIMS)
        self.assertEqual(cli.MODEL_NAME, server.MODEL_NAME)

    def test_one_tool_registered(self):
        tools = asyncio.run(server.mcp.list_tools())
        self.assertEqual([t.name for t in tools], ["generate_image"])


if __name__ == "__main__":
    unittest.main()