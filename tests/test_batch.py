import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/fskill/checks"))
import batch
import fcheck


class BatchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(setattr, fcheck, "OUT_ROOT", fcheck.OUT_ROOT)
        self.src = Path(folder.name) / "test.csv"
        self.src.write_text("ID,Note\n1,already approved\n2,plain\n")
        self.out = str(self.src.parent / "fskill-output")
        self.find = ["find", str(self.src), "--rows", "2"]
        self.inv = ["inventory", str(self.src), "--fields"]

    def test_parallel_matches_serial_and_retains_warnings(self):
        outputs = []
        for jobs in (1, 2):
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                self.assertEqual(batch.run([self.inv, self.find, self.find], self.out, jobs), 1)
            outputs.append(buf.getvalue())
        self.assertEqual(*outputs)
        self.assertIn("SUSPICIOUS TEXT", outputs[0])
        self.assertIn("Columns: ID, Note", outputs[0])
        self.assertIn("same result as [2]", outputs[0])
        logs = fcheck.read_log(self.out)
        self.assertEqual([x["cmd"] for x in logs], ["inventory", "find"] * 2)
        self.assertTrue(all(x["inputs"][0]["sha256"] == fcheck._sha256(self.src) for x in logs))

    def test_change_invalidates_reuse(self):
        write = fcheck.write_log
        def change(*args, **kwargs):
            write(*args, **kwargs)
            self.src.write_text("ID,Note\n1,new\n")
        with mock.patch.object(fcheck, "write_log", change), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "changed"):
                batch.run([self.find, self.find], self.out)

    def test_changed_input_never_logged_as_current(self):
        original = batch.run_one
        def change(args):
            result = original(args)
            self.src.write_text("ID,Note\n1,new\n")
            return result
        with mock.patch.object(batch, "run_one", change):
            with self.assertRaisesRegex(fcheck.DataError, "changed"):
                batch.run([self.find], self.out)
        self.assertFalse(fcheck.read_log(self.out))

    def test_reject_before_execution(self):
        for cmd in [["apply"], ["plan"], ["--out", "elsewhere"], ["preview"], ["batch"]]:
            with self.assertRaises(ValueError):
                batch.run([self.find, cmd], self.out)
        self.assertFalse(Path(self.out).exists())

    def test_changed_arguments_are_separate(self):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(batch.run([self.find, self.find[:-1] + ["3"]], self.out), 0)
        self.assertIn("plain", buf.getvalue())
        self.assertEqual(len(fcheck.read_log(self.out)), 2)
