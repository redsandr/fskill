"""Exercise the standalone skill package on a fictional workbook."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from openpyxl import Workbook


ROOT = Path(__file__).resolve().parents[1]


class PackagedCli(unittest.TestCase):
    def test_packaged_engine_reads_sheet_and_loads_its_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            archive = subprocess.check_output(
                [sys.executable, str(ROOT / "tools" / "package_skill.py"), str(folder)],
                text=True,
            ).strip()
            with ZipFile(archive) as package:
                package.extractall(folder)
            check = folder / "fskill" / "checks" / "fcheck.py"
            source = folder / "ledger.xlsx"
            workbook = Workbook()
            workbook.active.title = "Other"
            worksheet = workbook.create_sheet("GL")
            worksheet.append(["Journal", "Memo"])
            worksheet.append(["J1", "fictional adjustment"])
            workbook.save(source)
            workbook.close()
            command = [sys.executable, "-B", str(check), "--json", "find", str(source),
                       "--sheet", "GL", "--text", "adjustment", "--cols", "Journal"]
            result = json.loads(subprocess.check_output(command, cwd=folder, text=True))
            self.assertEqual(result, {"sheet": "GL", "matches": 1, "rows": [{"row": 2, "Journal": "J1"}]})
