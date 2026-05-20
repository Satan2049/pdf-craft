import os
import tempfile
import unittest

import fitz
from pypdf import PdfWriter

from core import compress
from core.document import PdfDocument
from core.settings import AppSettings, load_settings, save_settings


def _make_pdf(path: str, pages: int = 3):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=200, height=200)
    with open(path, "wb") as f:
        writer.write(f)


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_move_and_delete(self):
        src = os.path.join(self.dir, "src.pdf")
        _make_pdf(src, 4)
        doc = PdfDocument()
        doc.open(src)
        doc.move_page(3, 0)
        doc.delete_pages([1])
        out = os.path.join(self.dir, "out.pdf")
        doc.save(out)
        doc.close()
        self.assertEqual(fitz.open(out).page_count, 3)

    def test_rotate_and_crop(self):
        src = os.path.join(self.dir, "src.pdf")
        _make_pdf(src, 1)
        doc = PdfDocument()
        doc.open(src)
        page = doc.get_page(0)
        doc.rotate_pages([0], "right")
        r = page.rect
        inner = fitz.Rect(r.x0 + 10, r.y0 + 10, r.x1 - 10, r.y1 - 10)
        doc.crop_page(0, inner)
        out = os.path.join(self.dir, "cropped.pdf")
        doc.save(out)
        doc.close()
        self.assertTrue(os.path.isfile(out))

    def test_fit_zoom(self):
        z = PdfDocument.fit_zoom(612, 792, 400, 300)
        self.assertGreater(z, 0.25)
        self.assertLessEqual(z, 3.0)

    def test_compress(self):
        src = os.path.join(self.dir, "src.pdf")
        _make_pdf(src, 2)
        out = os.path.join(self.dir, "small.pdf")
        compress.compress_pdf(src, out, preset="medium")
        self.assertGreater(os.path.getsize(out), 0)


class SettingsTests(unittest.TestCase):
    def test_roundtrip(self):
        import core.settings as mod
        from pathlib import Path

        with tempfile.TemporaryDirectory() as d:
            old_file, old_dir = mod.CONFIG_FILE, mod.CONFIG_DIR
            mod.CONFIG_DIR = Path(d)
            mod.CONFIG_FILE = Path(d) / "settings.json"
            try:
                s = AppSettings(appearance="dark", last_directory="/tmp", default_zoom=1.25)
                save_settings(s)
                loaded = load_settings()
                self.assertEqual(loaded.appearance, "dark")
                self.assertEqual(loaded.default_zoom, 1.25)
            finally:
                mod.CONFIG_FILE, mod.CONFIG_DIR = old_file, old_dir


if __name__ == "__main__":
    unittest.main()
