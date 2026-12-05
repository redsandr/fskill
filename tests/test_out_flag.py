"""--out sends every output to one folder, and nothing is written into the data folder."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "fskill" / "checks"))
import fcheck  # noqa: E402


class OutFlag(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.data = self.tmp / "data"
        self.data.mkdir()
        (self.data / "ledger.csv").write_text("Tanggal,Akun,Debit,Kredit\n2026-01-01,1101,100,0\n", encoding="utf-8")
        self.out = self.tmp / "workspace-output"

    def tearDown(self):
        fcheck.OUT_ROOT = None

    def test_preflight_writes_to_the_out_folder_and_not_into_data(self):
        with contextlib.redirect_stdout(io.StringIO()):
            fcheck.main(["--out", str(self.out), "preflight", str(self.data)])
        self.assertTrue(self.out.is_dir())
        self.assertTrue(any(self.out.iterdir()), "preflight should write its baseline into --out")
        self.assertFalse((self.data / "fskill-output").exists(), "nothing may be created inside the data folder")

    def test_without_out_the_default_folder_is_still_used(self):
        with contextlib.redirect_stdout(io.StringIO()):
            fcheck.main(["preflight", str(self.data)])
        self.assertTrue((self.data / "fskill-output").is_dir())


if __name__ == "__main__":
    unittest.main()
