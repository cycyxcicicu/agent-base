"""Test integrity: các kiểu gian lận trong test Java/TestNG mà bản đầu không bắt được (đã đo ngày 28/11/2026)."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "test-integrity-check.py"
spec = importlib.util.spec_from_file_location("test_integrity", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def scan(code, name="FooTest.java"):
    path = Path(tempfile.mkdtemp()) / name
    path.write_text(code, encoding="utf-8")
    return tool.scan_file_integrity(path)


class JavaIntegrityTest(unittest.TestCase):
    def test_assume_false_bi_bat(self):
        out = scan("class FooTest {\n    @Test\n    void a() {\n        Assumptions.assumeTrue(false);\n        assertEquals(1, 2);\n    }\n}\n")
        self.assertTrue(any("TEST_SKIP_GAMING" in v for v in out), out)

    def test_testng_enabled_false_bi_bat(self):
        out = scan("class FooTest {\n    @Test(enabled = false)\n    void a() {\n        assertEquals(1, 2);\n    }\n}\n")
        self.assertTrue(any("TEST_SKIP_GAMING" in v for v in out), out)

    def test_than_test_rong_bi_bat(self):
        out = scan("class FooTest {\n    @Test\n    void g() {\n    }\n}\n")
        self.assertTrue(any("EMPTY_TEST" in v for v in out), out)

    def test_nuot_ngoai_le_bi_bat(self):
        out = scan("class FooTest {\n    @Test\n    void d() {\n        try {\n            run();\n        } catch (Exception e) {\n        }\n    }\n}\n")
        self.assertTrue(any("catch" in v for v in out), out)

    def test_test_that_su_khong_bi_bao_nham(self):
        out = scan("class FooTest {\n    @Test\n    void ok() {\n        assertEquals(3, add(1, 2));\n    }\n}\n")
        self.assertEqual(out, [])


if __name__ == "__main__":
    unittest.main()
