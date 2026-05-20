import os
import tempfile
import unittest

from pypdf import PdfReader, PdfWriter

from core import pdf_tools


def _make_pdf(path: str):
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with open(path, "wb") as f:
        writer.write(f)


class EncryptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_encrypt_decrypt_roundtrip(self):
        src = os.path.join(self.dir, "src.pdf")
        enc = os.path.join(self.dir, "enc.pdf")
        dec = os.path.join(self.dir, "dec.pdf")
        _make_pdf(src)
        pdf_tools.encrypt_pdf(src, enc, "pass123")
        reader = PdfReader(enc)
        self.assertTrue(reader.is_encrypted)
        pdf_tools.decrypt_pdf(enc, dec, "pass123")
        self.assertFalse(PdfReader(dec).is_encrypted)


if __name__ == "__main__":
    unittest.main()
