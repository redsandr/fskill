"""Structural checks on the skill itself: frontmatter, links, and that every command named in the docs exists."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "fskill"
sys.path.insert(0, str(SKILL / "checks"))
import fcheck  # noqa: E402

LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
MD_FILES = list(ROOT.glob("*.md")) + [
    p for folder in ("skills", "docs", "evals", "examples", "templates", "tools", "tests")
    for p in (ROOT / folder).rglob("*.md") if "runs" not in p.relative_to(ROOT).parts
]


class SkillFiles(unittest.TestCase):
    def test_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m, "SKILL.md needs YAML frontmatter")
        fields = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
        self.assertEqual(fields["name"].strip(), "fskill")
        description = fields["description"].strip().strip('"')
        self.assertTrue(50 < len(description) <= 1024, "description length")

    def test_relative_links_resolve(self):
        broken = []
        for md in MD_FILES:
            for target in LINK.findall(md.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                if not (md.parent / target).resolve().exists():
                    broken.append(f"{md.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [])

    def test_commands_named_in_docs_exist(self):
        parser_commands = {"inventory", "balance", "tie", "negative", "dupes", "mask", "evidence", "scale",
                           "simulate", "calc", "integrity", "verify-report", "preflight", "find", "preview", "apply", "plan", "macros", "formulas",
                           "update-check", "workflow-start", "workflow-match", "workflow-group-candidates",
                           "workflow-status", "workflow-finish",
                           "month-start", "month-extend", "month-add", "month-scan", "month-import", "month-import-host",
                           "month-link-exact", "month-link-proposed", "month-status"}
        source = (SKILL / "checks" / "fcheck.py").read_text(encoding="utf-8")
        for cmd in parser_commands:
            self.assertIn(f'add_parser("{cmd}"', source, cmd)
        named = set()
        for md in MD_FILES:
            named |= set(re.findall(r"fcheck\.py ([a-z][\w-]*)", md.read_text(encoding="utf-8")))
        self.assertEqual(named - parser_commands, set(), "docs mention commands that do not exist")

    def test_skill_copy_is_free_of_measurement_words(self):
        """Files copied into a working agent's workspace must not reveal that it is being measured."""
        words = re.compile(r"(?i)\b(eval|evals|judge|rubric|benchmark|candidate|arena)\b")
        hits = []
        for part in ("SKILL.md", "modules", "references", "checks"):
            path = SKILL / part
            for f in ([path] if path.is_file() else list(path.rglob("*.md")) + list(path.rglob("*.py"))):
                for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    if words.search(line):
                        hits.append(f"{f.relative_to(ROOT)}:{n}")
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()


class ArchitectureMatchesEngine(unittest.TestCase):
    """Keep the architecture guides in step with the check engine."""

    def commands(self):
        source = (SKILL / "checks" / "fcheck.py").read_text(encoding="utf-8")
        return set(re.findall(r'add_parser\("([\w-]+)"', source))

    def test_layers_list_every_command_once(self):
        cmds = self.commands()
        for name, header in (("how-it-works.md", "| Layer |"), ("cara-kerja.md", "| Lapisan |")):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            start = text.index(header)
            table = text[start:text.index("\n\n", start)]
            listed = re.findall(r"`([\w-]+)`", table)
            self.assertCountEqual(listed, cmds, f"{name}: architecture table lists every command once")
