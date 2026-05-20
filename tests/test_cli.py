import os
import tempfile
import unittest
from unittest.mock import patch

from pypdf import PdfReader, PdfWriter

from cli import build_parser, run


def _make_pdf(path: str, pages: int = 2):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=200, height=200)
    with open(path, "wb") as f:
        writer.write(f)


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_merge_cli(self):
        a = os.path.join(self.dir, "a.pdf")
        b = os.path.join(self.dir, "b.pdf")
        out = os.path.join(self.dir, "out.pdf")
        _make_pdf(a, 1)
        _make_pdf(b, 1)
        args = build_parser().parse_args(["merge", a, b, "-o", out])
        self.assertEqual(run(args), 0)
        self.assertEqual(len(PdfReader(out).pages), 2)

    def test_encrypt_decrypt_cli(self):
        src = os.path.join(self.dir, "src.pdf")
        enc = os.path.join(self.dir, "enc.pdf")
        dec = os.path.join(self.dir, "dec.pdf")
        _make_pdf(src, 1)
        run(build_parser().parse_args(["encrypt", "-i", src, "-o", enc, "--password", "secret"]))
        self.assertTrue(PdfReader(enc).is_encrypted)
        run(build_parser().parse_args(["decrypt", "-i", enc, "-o", dec, "--password", "secret"]))
        self.assertFalse(PdfReader(dec).is_encrypted)

    @patch("core.ocr.tesseract_available", return_value=False)
    def test_ocr_missing_tesseract(self, _mock):
        src = os.path.join(self.dir, "src.pdf")
        out = os.path.join(self.dir, "out.pdf")
        _make_pdf(src, 1)
        args = build_parser().parse_args(["ocr", "-i", src, "-o", out])
        with self.assertRaises(RuntimeError):
            run(args)


class PluginTests(unittest.TestCase):
    def test_load_example_plugin(self):
        from core.plugins import PluginRegistry, load_plugins
        from pathlib import Path
        import core.plugins as plugins_mod

        with tempfile.TemporaryDirectory() as d:
            plugin_dir = Path(d)
            (plugin_dir / "sample.py").write_text(
                """
def register(registry):
    registry.add_tool("Test", "desc", lambda: None)
""",
                encoding="utf-8",
            )
            old = plugins_mod.PLUGIN_DIR
            plugins_mod.PLUGIN_DIR = plugin_dir
            try:
                reg = PluginRegistry()
                errors = load_plugins(reg)
                self.assertEqual(errors, [])
                self.assertEqual(len(reg.tools), 1)
                self.assertEqual(reg.tools[0].name, "Test")
            finally:
                plugins_mod.PLUGIN_DIR = old


if __name__ == "__main__":
    unittest.main()
