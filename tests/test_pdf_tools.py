import os
import tempfile
import unittest

from pypdf import PdfReader, PdfWriter

from core import pdf_tools


def _make_pdf(path: str, pages: int = 3):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=200, height=200)
    with open(path, "wb") as f:
        writer.write(f)


class PdfToolsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_page_count(self):
        src = os.path.join(self.dir, "src.pdf")
        _make_pdf(src, 4)
        self.assertEqual(pdf_tools.page_count(src), 4)

    def test_split_and_merge(self):
        src = os.path.join(self.dir, "src.pdf")
        _make_pdf(src, 2)
        out_dir = os.path.join(self.dir, "split")
        pdf_tools.split_pdf(src, out_dir)
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "page_1.pdf")))
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "page_2.pdf")))

        merged = os.path.join(self.dir, "merged.pdf")
        pdf_tools.merge_pdfs(
            [os.path.join(out_dir, "page_1.pdf"), os.path.join(out_dir, "page_2.pdf")],
            merged,
        )
        self.assertEqual(len(PdfReader(merged).pages), 2)

    def test_extract_delete_rotate(self):
        src = os.path.join(self.dir, "src.pdf")
        _make_pdf(src, 5)

        extracted = os.path.join(self.dir, "extracted.pdf")
        pdf_tools.extract_pages(src, extracted, [1, 3])
        self.assertEqual(len(PdfReader(extracted).pages), 2)

        deleted = os.path.join(self.dir, "deleted.pdf")
        pdf_tools.delete_pages(src, deleted, [2, 4])
        self.assertEqual(len(PdfReader(deleted).pages), 3)

        rotated = os.path.join(self.dir, "rotated.pdf")
        pdf_tools.rotate_pages(src, rotated, direction="right")
        self.assertTrue(os.path.isfile(rotated))

    def test_reorder_pages(self):
        src = os.path.join(self.dir, "src.pdf")
        _make_pdf(src, 3)
        out = os.path.join(self.dir, "reordered.pdf")
        pdf_tools.reorder_pages(src, out, [3, 1, 2])
        self.assertEqual(len(PdfReader(out).pages), 3)

    def test_merge_requires_output(self):
        with self.assertRaises(ValueError):
            pdf_tools.merge_pdfs([], "")


if __name__ == "__main__":
    unittest.main()
