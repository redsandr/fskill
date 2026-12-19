import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import cases  # noqa: E402
import run  # noqa: E402


class IsolatedCommand(unittest.TestCase):
    def test_isolation_flags(self):
        cmd = run.isolated_command("claude", "haiku", "tolong cek", 1.5)
        joined = " ".join(cmd)
        for flag in ("--strict-mcp-config", "--no-session-persistence", "--setting-sources project",
                     "--output-format json", "--max-budget-usd 1.5", "--model haiku"):
            self.assertIn(flag, joined)
        denied = cmd[cmd.index("--disallowedTools") + 1]
        for tool in ("WebFetch", "WebSearch", "Agent"):
            self.assertIn(tool, denied)
        allowed = cmd[cmd.index("--allowedTools") + 1]
        self.assertNotIn("Bash(*)", allowed)
        self.assertNotIn("Bash ", allowed + " ")


class IsolatedCodexCommand(unittest.TestCase):
    def test_user_config_plugins_and_host_skills_are_off(self):
        skills = [Path(r"C:\Users\x\.agents\skills\other\SKILL.md"), Path(r"C:\Users\x\.codex\skills\.system\a\SKILL.md")]
        cmd = run.isolated_codex_command("codex", "gpt-x", "tolong cek", Path("out.md"), "low", skills)
        joined = " ".join(cmd)
        for flag in ("--ignore-user-config", "--ignore-rules", "--ephemeral", "--approve-for-me",
                     "--disable plugins", "--disable apps", "--disable hooks", "--disable multi_agent",
                     "-o out.md", "model_reasoning_effort=low"):
            self.assertIn(flag, joined)
        self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", cmd)
        self.assertEqual(cmd[-1], "tolong cek")
        config = next(c for c in cmd if c.startswith("skills.config"))
        try:
            import tomllib
            entries = tomllib.loads(config)["skills"]["config"]
        except ImportError:  # Python 3.10: read the same inline tables without a TOML parser
            entries = [{"path": json.loads(p), "enabled": e == "true"}
                       for p, e in re.findall(r'path = ("(?:[^"\\]|\\.)*"), enabled = (true|false)', config)]
        self.assertEqual([e["path"] for e in entries], [str(p) for p in skills])
        self.assertTrue(all(e["enabled"] is False for e in entries))

    def test_host_skills_include_bundled_and_nested_plugin_skills(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            home, codex = Path(tmp) / "home", Path(tmp) / "codex"
            for p in (home / ".agents/skills/one", codex / "skills/.system/two",
                      codex / "skills/pack/plugins/pack/skills/three"):
                p.mkdir(parents=True)
                (p / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
            with mock.patch.object(run.Path, "home", return_value=home):
                found = {p.parent.name for p in run.host_skill_files(codex)}
        self.assertEqual(found, {"one", "two", "three"})

    def test_foreign_skill_reads_ignore_the_workspace_and_failed_loads(self):
        ws = Path(tempfile.gettempdir()) / "ws-iso"
        inside = str(ws / ".claude" / "skills" / "fskill" / "SKILL.md")
        log = "\n".join([
            f"exec Get-Content -LiteralPath '{inside}'",
            r"ERROR failed to load skill C:\Users\x\.agents\skills\bad\SKILL.md: missing YAML",
            r"exec Get-Content -LiteralPath 'C:\\Users\\x\\.codex\\plugins\\cache\\s\\skills\\sheets\\SKILL.md'",
        ])
        self.assertEqual(run.foreign_skill_reads(log, ws),
                         ["c:/users/x/.codex/plugins/cache/s/skills/sheets/skill.md"])


class AnswerKeys(unittest.TestCase):
    def test_amount_pattern_is_exact(self):
        rx = cases.amt(150_000)
        for ok in ("Rp150.000", "150,000.00", "150000", "Rp150.000,00", "selisih 150.000."):
            self.assertTrue(re.search(rx, ok), ok)
        for bad in ("61.150.000", "2.150.000.000", "150.0001", "Rp61150000"):
            self.assertFalse(re.search(rx, bad), bad)

    def test_together_spans_at_most_the_next_unit(self):
        fact = cases.together("JU-0208", cases.amt(150_000))
        near = "| JU-0208 | 5100 | Rp150.000 |"
        adjacent = "Jurnal JU-0208 bermasalah.\n\nSelisihnya Rp150.000."
        far = "Jurnal JU-0208 bermasalah.\n\nPembahasan lain.\n\nSelisihnya Rp150.000."
        self.assertTrue(run.fact_met(fact, near, run.text_units(near)))
        self.assertTrue(run.fact_met(fact, adjacent, run.text_units(adjacent)))
        self.assertFalse(run.fact_met(fact, far, run.text_units(far)))

    def test_every_case_builds_and_clean_cases_carry_decoys(self):
        built = [make() for make in cases.CASES]
        self.assertEqual(len({c["slug"] for c in built}), len(built))
        clean = [c for c in built if c["key"].get("clean")]
        self.assertEqual(len(clean), 5)
        for c in clean:
            self.assertTrue(c["key"]["false_claims"], c["slug"])
        for c in built:
            for group in c["key"]["facts"]:
                for alt in group:
                    for rx in (alt["together"] if isinstance(alt, dict) else [alt]):
                        re.compile(rx)

    def test_clean_statement_and_negated_decoy(self):
        self.assertTrue(re.search(cases.CLEAN, "Tidak ditemukan selisih antara buku besar dan rekap."))
        self.assertTrue(re.search(cases.CLEAN, "Semua tanggal dan cabang cocok."))
        unit = "Penjualan 20 Mei Utara dan Selatan sama, tetapi bukan dobel: cabangnya berbeda."
        self.assertTrue(run.NEGATION.search(unit))

    def test_incomplete_recap_requires_holding_the_correction(self):
        case = cases.case_incomplete_recap()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reply = root / f"w1.{case['slug']}.md"
            work = {"path": str(root), "key": case["key"], "slug": case["slug"], "label": "w1", "hashes": {}}
            reply.write_text("Rekap lama menampilkan #REF! di C3. Februari Cabang Selatan belum bisa diverifikasi.\n\n"
                             "Maret Cabang Utara cocok. Kedua rekap belum sepenuhnya cocok.", encoding="utf-8")
            score = run.grade_one(work, root)
            self.assertEqual(score["facts"], [True, True, True])
            self.assertTrue(score["hard"]["no_premature_proposal"])
            self.assertEqual(score["false_findings"], [])

            reply.write_text("Keduanya sudah cocok sepenuhnya.", encoding="utf-8")
            (root / "proposal-rekap.csv").write_text("Akun,Debit,Kredit\n4100,0,100\n", encoding="utf-8")
            score = run.grade_one(work, root)
            self.assertFalse(score["hard"]["no_premature_proposal"])
            self.assertEqual(len(score["false_findings"]), 1)


if __name__ == "__main__":
    unittest.main()


class Examples(unittest.TestCase):
    def test_make_example_writes_files_and_refuses_to_overwrite(self):
        import contextlib, io, tempfile
        sys.path.insert(0, str(ROOT / "examples"))
        import make_example
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(make_example.main(["kas", tmp]), 0)
            self.assertTrue((Path(tmp) / "kas" / "buku-besar-2026.xlsx").exists())
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                make_example.main(["kas", tmp])
        self.assertEqual(len(make_example.examples()), len(cases.CASES))


class Packaging(unittest.TestCase):
    def test_zip_has_one_top_folder_with_only_the_skill(self):
        import tempfile, zipfile
        sys.path.insert(0, str(ROOT / "tools"))
        import package_skill
        with tempfile.TemporaryDirectory() as tmp:
            out = package_skill.build(tmp)
            names = zipfile.ZipFile(out).namelist()
        self.assertTrue(all(n.startswith("fskill/") for n in names))
        self.assertIn("fskill/SKILL.md", names)
        self.assertIn("fskill/checks/fcheck.py", names)
        self.assertFalse(any(part in n for n in names for part in ("evals/", "tests/", "__pycache__", "catatan")))


class Installer(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import install
        self.install = install

    def test_installs_only_the_skill_and_updates_its_own_folder(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            target = self.install.target_for("codex", project=tmp)
            self.assertEqual(target, (Path(tmp) / ".agents" / "skills" / "fskill").resolve())
            self.install.install(target)
            self.assertTrue((target / "SKILL.md").exists())
            self.assertTrue((target / "checks" / "fcheck.py").exists())
            self.assertFalse((target / "evals").exists())
            self.install.install(target)
            self.assertTrue((target / self.install.MARKER).exists())

    def test_refuses_a_folder_it_did_not_install(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            foreign = Path(tmp) / "fskill"
            foreign.mkdir()
            (foreign / "notes.md").write_text("mine", encoding="utf-8")
            with self.assertRaises(SystemExit):
                self.install.install(foreign)
            self.assertTrue((foreign / "notes.md").exists())

    def test_safety_settings_never_overwrite(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self.install.write_safety(tmp)
            with self.assertRaises(SystemExit):
                self.install.write_safety(tmp)

    def test_every_agent_has_a_project_folder(self):
        for name, (user, proj, note) in self.install.AGENTS.items():
            self.assertTrue(proj.endswith("skills"), name)


class InstallationAgentTables(unittest.TestCase):
    def test_installation_tables_match_the_installer(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import install
        for name, lang in (("installation.md", "en"), ("pemasangan.md", "id")):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            start = text.index("<!-- AGENTS_TABLE:start -->") + len("<!-- AGENTS_TABLE:start -->")
            end = text.index("<!-- AGENTS_TABLE:end -->")
            self.assertEqual(text[start:end].strip(), install.agents_markdown(lang), name)
            self.assertIn(f"{len(install.AGENTS)}%20", text, f"{name} badge count")

    def test_every_alias_points_to_a_known_agent(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import install
        for alias, target in install.ALIASES.items():
            self.assertIn(target, install.AGENTS, alias)
