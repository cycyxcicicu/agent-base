import importlib.util
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("convert_docs", ROOT / "scripts" / "convert-docs.py")
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)

try:
    import pymupdf
except ImportError:
    pymupdf = None


def _png(path: Path) -> Path:
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 40, 40), False)
    pix.clear_with(128)
    pix.save(str(path))
    return path


@unittest.skipUnless(cd.HAS_MARKITDOWN and pymupdf, "cần markitdown và pymupdf")
class TestConvertDocs(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.out = self.tmp / "out"
        self.out.mkdir()

    def _assert_images_extracted(self, md: Path) -> None:
        text = md.read_text(encoding="utf-8")
        self.assertNotIn("data:image", text)
        links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
        self.assertTrue(links, text)
        for link in links:
            self.assertGreater((md.parent / link).stat().st_size, 0, link)

    @unittest.skipUnless(shutil.which("pandoc"), "cần pandoc để tạo docx mẫu")
    def test_docx_images_become_files(self) -> None:
        _png(self.tmp / "a.png")
        (self.tmp / "s.md").write_text("# Tieu de\n\n![so do](a.png)\n", encoding="utf-8")
        subprocess.run(["pandoc", "s.md", "-o", "spec.docx"], cwd=self.tmp, check=True)
        cd.convert_single_file(self.tmp / "spec.docx", self.out)
        self._assert_images_extracted(self.out / "spec.md")

    def _pdf(self) -> Path:
        doc = pymupdf.open()
        page = doc.new_page()
        page.insert_text((72, 72), "Noi dung trang mot")
        page.insert_image(pymupdf.Rect(72, 100, 200, 200), filename=str(_png(self.tmp / "a.png")))
        doc.save(str(self.tmp / "spec.pdf"))
        return self.tmp / "spec.pdf"

    def test_pdf_images_become_files(self) -> None:
        cd.convert_single_file(self._pdf(), self.out)
        self.assertIn("Noi dung trang mot", (self.out / "spec.md").read_text(encoding="utf-8"))
        self._assert_images_extracted(self.out / "spec.md")

    def test_xlsx_images_are_extracted_with_cell(self) -> None:
        from openpyxl import Workbook
        from openpyxl.drawing.image import Image

        book = Workbook()
        sheet = book.active
        sheet.title = "Bang"
        sheet["A1"] = "so lieu"
        sheet.add_image(Image(str(_png(self.tmp / "a.png"))), "C3")
        book.save(self.tmp / "bang.xlsx")
        cd.convert_single_file(self.tmp / "bang.xlsx", self.out)
        self._assert_images_extracted(self.out / "bang.md")
        self.assertIn("Sheet Bang, ô C3", (self.out / "bang.md").read_text(encoding="utf-8"))

    def test_pptx_images_become_files(self) -> None:
        from pptx import Presentation

        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.shapes.add_picture(str(_png(self.tmp / "a.png")), 0, 0)
        deck.save(str(self.tmp / "trinh.pptx"))
        cd.convert_single_file(self.tmp / "trinh.pptx", self.out)
        self._assert_images_extracted(self.out / "trinh.md")

    def test_pdf_vector_diagram_is_rendered_as_page(self) -> None:
        doc = pymupdf.open()
        page = doc.new_page()
        for i in range(30):
            page.draw_rect(pymupdf.Rect(10 + i * 5, 10, 14 + i * 5, 60))
        doc.save(str(self.tmp / "sodo.pdf"))
        cd.convert_single_file(self.tmp / "sodo.pdf", self.out)
        self._assert_images_extracted(self.out / "sodo.md")
        self.assertIn("Toàn trang 1", (self.out / "sodo.md").read_text(encoding="utf-8"))

    def test_binary_without_markitdown_writes_nothing(self) -> None:
        pdf = self._pdf()
        cd.HAS_MARKITDOWN = False
        self.addCleanup(setattr, cd, "HAS_MARKITDOWN", True)
        with self.assertRaises(RuntimeError):
            cd.convert_single_file(pdf, self.out)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_same_stem_other_source_is_not_overwritten(self) -> None:
        for folder, body in (("x", "ban x"), ("y", "ban y")):
            (self.tmp / folder).mkdir()
            (self.tmp / folder / "n.txt").write_text(body, encoding="utf-8")
            cd.convert_single_file(self.tmp / folder / "n.txt", self.out)
        bodies = sorted(p.read_text(encoding="utf-8").strip() for p in self.out.glob("*.md") if ".report" not in p.name)
        self.assertEqual(bodies, ["ban x", "ban y"])


if __name__ == "__main__":
    unittest.main()
