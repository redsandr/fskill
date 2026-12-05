import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import openpyxl
from openpyxl.worksheet._read_only import ReadOnlyWorksheet

CHECKS = Path(__file__).resolve().parents[1] / "skills" / "fskill" / "checks"
sys.path.insert(0, str(CHECKS))
import fcheck


class ExcelReaders(unittest.TestCase):
    def test_selects_sheet_before_reading_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ledger.xlsx"
            workbook = openpyxl.Workbook()
            workbook.active.title = "Other"
            workbook.active.append(["Unneeded"])
            workbook.create_sheet("Ledger").append(["Journal", "Amount"])
            workbook.save(path)
            workbook.close()

            read_sheets = []
            original = ReadOnlyWorksheet.iter_rows

            def record_read(sheet, *args, **kwargs):
                read_sheets.append(sheet.title)
                return original(sheet, *args, **kwargs)

            with patch.object(ReadOnlyWorksheet, "iter_rows", record_read):
                with self.assertRaisesRegex(fcheck.DataError, "Pick one with --sheet"):
                    fcheck.load_rows(path)
                with self.assertRaisesRegex(fcheck.DataError, "Sheets: Other, Ledger"):
                    fcheck.load_rows(path, "Missing")
                name, rows = fcheck.load_rows(path, " ledger ")

            self.assertEqual((name, rows), ("Ledger", [["Journal", "Amount"]]))
            self.assertEqual(read_sheets, ["Ledger"])
