import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import leak_check  # noqa: E402

# Sample identifiers are assembled at run time so this file itself stays clean.
PHONE = "08" + "12" + "3456" + "7890"
NIK = "32" * 8
AMOUNT = "7" + "481" + "236"
EMAIL = "someone" + "@" + "company.co.id"


def run(root, blocklist):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
        args = ["--root", str(root)] + (["--blocklist", str(blocklist)] if blocklist else [])
        code = leak_check.main(args)
    return code, out.getvalue()


class LeakCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.repo = base / "repo"
        self.repo.mkdir()
        self.block = base / "private.txt"
        self.block.write_text(f"# private\nterm Acme Sentosa\nterm ZQX\nnum {AMOUNT}\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_missing_blocklist_fails_loudly(self):
        self.write("a.md", "clean")
        code, _ = run(self.repo, None)
        self.assertEqual(code, 2)
        code, _ = run(self.repo, self.repo / "nope.txt")
        self.assertEqual(code, 2)

    def test_patterns_only_mode_still_catches_generic_data(self):
        self.write("a.md", "Prepared for acme sentosa")
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            code = leak_check.main(["--root", str(self.repo), "--patterns-only"])
        self.assertEqual(code, 0)
        self.assertIn("NOT checked", err.getvalue())
        self.write("b.md", f"call {PHONE}")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = leak_check.main(["--root", str(self.repo), "--patterns-only"])
        self.assertEqual(code, 1)

    def test_clean_repo_passes(self):
        self.write("a.md", "Fictional shop Lembah Hijau sold 875.000 on 2026-03-02. Contact: owner@example.com")
        code, out = run(self.repo, self.block)
        self.assertEqual(code, 0, out)

    def test_blocked_term_any_case_and_word_boundary(self):
        self.write("a.md", "Prepared for acme sentosa branch")
        self.write("b.md", "ZQXY is a different word")
        code, out = run(self.repo, self.block)
        self.assertEqual(code, 1)
        self.assertIn("a.md:1", out)
        self.assertNotIn("b.md", out)

    def test_real_amount_in_any_format(self):
        for i, form in enumerate(["7.481.236", "7,481,236", "7_481_236", AMOUNT]):
            self.write(f"n{i}.md", f"total {form}")
        code, out = run(self.repo, self.block)
        self.assertEqual(code, 1)
        self.assertEqual(out.count("real amount"), 4)

    def test_generic_patterns(self):
        self.write("p.md", f"call {PHONE}\nid {NIK}\nmail {EMAIL}\nno. rek: 123 456 7890")
        code, out = run(self.repo, self.block)
        self.assertEqual(code, 1)
        for label in ("phone", "16-digit", "email", "bank account"):
            self.assertIn(label, out)

    def test_public_license_match_is_narrowly_exempted(self):
        term = "BS" + "D"
        self.block.write_text(self.block.read_text(encoding="utf-8") + f"term {term}\n", encoding="utf-8")
        self.write("website/package-lock.json", f'  "license": "{term}-3-Clause",\n')
        code, out = run(self.repo, self.block)
        self.assertEqual(code, 0, out)
        self.write("website/notes.md", f"{term} is a customer code here")
        code, out = run(self.repo, self.block)
        self.assertEqual(code, 1)
        self.assertIn("website/notes.md", out)

    def test_binary_and_file_names(self):
        (self.repo / "data.xlsx").write_bytes(b"PK\x03\x04")
        self.write("notes/acme sentosa.md", "x")
        code, out = run(self.repo, self.block)
        self.assertEqual(code, 1)
        self.assertIn("binary", out)
        self.assertIn("file name contains", out)


if __name__ == "__main__":
    unittest.main()
