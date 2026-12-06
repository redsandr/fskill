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
            case = folder / "case"
            case.mkdir()
            source.replace(case / source.name)
            start = subprocess.check_output([sys.executable, "-B", str(check), "workflow-start", str(case),
                                             "--goal", "review the fictional ledger"], cwd=folder, text=True)
            self.assertIn("1 source file(s), 2 table(s)", start)
            self.assertEqual(len(list((case / "fskill-output" / ".fskill-work").glob("*/run.json"))), 1)

            month_case = folder / "month-case"
            month_case.mkdir()
            (month_case / "bank.csv").write_text("Ref,Amount\nA-1,100\n", encoding="utf-8")
            expected = folder / "expected.json"
            expected.write_text(json.dumps({"sources": [
                {"id": "bank", "owner": "Treasury", "entities": ["Fictional-A"]}
            ]}), encoding="utf-8")
            start = subprocess.check_output([sys.executable, "-B", str(check), "month-start",
                                             str(month_case), "--period", "2026-11", "--goal",
                                             "fictional monthly close", "--requirements", str(expected)],
                                            cwd=folder, text=True)
            self.assertIn("1 expected source type(s)", start)
            run = next((month_case / "fskill-output" / ".fskill-work").glob("*/run.json"))
            added = subprocess.check_output([sys.executable, "-B", str(check), "month-add", "--run",
                                             str(run), "--slot", "bank", "--entity", "Fictional-A",
                                             "--file", str(month_case / "bank.csv")], cwd=folder, text=True)
            self.assertIn("Registered", added)
