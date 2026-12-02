"""The installer's layout, version check and update, without touching the real agent folders or the network."""
import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import install  # noqa: E402
import package_skill  # noqa: E402


def quiet(fn, *args, **kwargs):
    out = io.StringIO()
    with redirect_stdout(out):
        code = fn(*args, **kwargs)
    return code, out.getvalue()


class Layout(unittest.TestCase):
    def test_only_the_skill_folder_holds_a_skill_md(self):
        found = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("SKILL.md")
                 if not {".git", "dist", "runs", "catatan-pribadi", "handsoff", "website"} & set(p.parts)]
        self.assertEqual(found, ["skills/fskill/SKILL.md"], "the skills CLI must find exactly one skill folder")

    def test_skill_folder_holds_only_what_an_agent_needs(self):
        names = {p.name for p in install.SKILL.iterdir() if p.name != "__pycache__"}
        self.assertEqual(names, set(install.PARTS))

    def test_skill_version_matches_changelog(self):
        text = (install.SKILL / "SKILL.md").read_text(encoding="utf-8")
        m = re.search(r'(?m)^\s+version:\s*"([\d.]+)"', text)
        self.assertIsNotNone(m, "SKILL.md frontmatter needs metadata.version")
        self.assertEqual(m.group(1), package_skill.version())


class Versions(unittest.TestCase):
    def test_newer(self):
        self.assertTrue(install.newer("0.10.0", "0.9.1"))
        self.assertFalse(install.newer("0.9.0", "0.9.0"))
        self.assertFalse(install.newer("0.8.0", "0.9.0"))

    def test_reads_marker_and_skill_md(self):
        with tempfile.TemporaryDirectory() as d:
            mine = Path(d) / "a" / "fskill"
            install.install(mine)
            self.assertEqual(install.installed_version(mine), (package_skill.version(), "installer"))
            other = Path(d) / "b" / "fskill"
            other.mkdir(parents=True)
            (other / "SKILL.md").write_text('---\nname: fskill\nmetadata:\n  version: "0.8.0"\n---\n', encoding="utf-8")
            self.assertEqual(install.installed_version(other), ("0.8.0", "skills CLI or by hand"))
            empty = Path(d) / "c"
            empty.mkdir()
            self.assertIsNone(install.installed_version(empty))

    def test_unreachable_release_is_none(self):
        self.assertIsNone(install.latest_release("http://127.0.0.1:9/none", timeout=1))


class CheckAndUpdate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.mine = base / "claude" / "fskill"
        install.install(self.mine)
        marker = self.mine / install.MARKER
        data = json.loads(marker.read_text(encoding="utf-8"))
        data["version"] = "0.1.0"
        marker.write_text(json.dumps(data), encoding="utf-8")
        self.npx = base / "agents" / "fskill"
        self.npx.mkdir(parents=True)
        (self.npx / "SKILL.md").write_text('---\nname: fskill\nmetadata:\n  version: "0.1.0"\n---\n', encoding="utf-8")
        self.folders = {self.mine: ["Claude Code"], self.npx: ["Codex", "Pi"]}

    def tearDown(self):
        self.tmp.cleanup()

    def test_check_reports_what_is_behind(self):
        code, out = quiet(install.cmd_check, latest="9.9.9", installs=install.find_installs(self.folders))
        self.assertEqual(code, 0)
        self.assertEqual(out.count("update available"), 2)
        self.assertIn("python tools/install.py update", out)
        self.assertIn("npx skills update", out)

    def test_check_without_connection_still_lists_installs(self):
        _, out = quiet(install.cmd_check, latest="", installs=install.find_installs(self.folders))
        self.assertIn("unknown", out)
        self.assertIn(str(self.mine), out)

    def test_update_refreshes_own_installs_and_leaves_others(self):
        before = (self.npx / "SKILL.md").read_text(encoding="utf-8")
        code, out = quiet(install.cmd_update, pull=False, installs=install.find_installs(self.folders))
        self.assertEqual(code, 0)
        self.assertEqual(install.installed_version(self.mine)[0], package_skill.version())
        self.assertTrue((self.mine / "modules" / "askboss.md").exists())
        self.assertEqual((self.npx / "SKILL.md").read_text(encoding="utf-8"), before)
        self.assertIn("Not touched", out)


if __name__ == "__main__":
    unittest.main()
