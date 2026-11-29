"""Structural checks on the skill itself: frontmatter, links, and that every command named in the docs exists."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checks"))
import fcheck  # noqa: E402

LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
MD_FILES = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "runs" not in p.parts]


class SkillFiles(unittest.TestCase):
    def test_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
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
                           "simulate", "calc", "integrity", "verify-report", "preflight", "find", "preview", "apply", "plan", "macros", "formulas"}
        source = (ROOT / "checks" / "fcheck.py").read_text(encoding="utf-8")
        for cmd in parser_commands:
            self.assertIn(f'add_parser("{cmd}"', source, cmd)
        named = set()
        for md in MD_FILES:
            named |= set(re.findall(r"fcheck\.py ([\w-]+)", md.read_text(encoding="utf-8")))
        self.assertEqual(named - parser_commands, set(), "docs mention commands that do not exist")

    def test_skill_copy_is_free_of_measurement_words(self):
        """Files copied into a working agent's workspace must not reveal that it is being measured."""
        words = re.compile(r"(?i)\b(eval|evals|judge|rubric|benchmark|candidate|arena)\b")
        hits = []
        for part in ("SKILL.md", "modules", "references", "checks"):
            path = ROOT / part
            for f in ([path] if path.is_file() else list(path.rglob("*.md")) + list(path.rglob("*.py"))):
                for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    if words.search(line):
                        hits.append(f"{f.relative_to(ROOT)}:{n}")
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()


class ReadmeMatchesEngine(unittest.TestCase):
    """The README's command count and command lists come from the engine, not from memory."""

    def commands(self):
        source = (ROOT / "checks" / "fcheck.py").read_text(encoding="utf-8")
        return set(re.findall(r'add_parser\("([\w-]+)"', source))

    def test_command_count_and_layers(self):
        cmds = self.commands()
        for name in ("README.md", "README.id.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn(f"<h2>{len(cmds)}</h2>", text, f"{name}: command count in the key figures")
            start = text.index("| Layer |") if name == "README.md" else text.index("| Lapisan |")
            table = text[start:text.index("\n\n", start)]
            listed = set(re.findall(r"`([\w-]+)`", table))
            self.assertEqual(listed, cmds, f"{name}: architecture table lists every command once")
