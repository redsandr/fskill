"""The method text keeps every rule and does not grow past its 1.1.1 size.

These checks are cheap and deterministic: they keep the rule anchors, the step 5 commands and the size budget
in place whenever the method text is edited.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import context_size  # noqa: E402

# Characters of SKILL.md plus core.md: 21685 in 1.1.1. Raised to 22000 for the 1.3.0 candidate because the
# UX rules (one question with a default before changing the user's file, revisions edit the same preview,
# one final output file, short plain replies) need about 300 more characters. Raise again only for a rule
# users need, and keep the wording short.
# Raised to 22700 on 4 Dec 2026: the per-case proposal paragraph (1.1.1 step 5) had been dropped in 1.3.0,
# and agent runs stopped without a proposal when a fact was missing. The paragraph is restored verbatim,
# which adds about 700 characters.
# Raised to 22900 on 4 Dec 2026: a short rule (about 200 characters) asks the agent to run the once-a-day
# update check and mention a newer release in one line.
# Raised to 23200 for the --out rule: agents wrote outputs into the data folder and failed the output-location
# check, so the writing commands now name one output folder with a single line (about 260 characters).
# Raised to 23350 on 19 Dec 2026: Haiku runs on the petty-cash case skipped the evidence sheet, once calling the
# question "one-result work" and once holding the sheet until a fact was confirmed. One sentence defines
# one-result work, one says a short reply never replaces the sheet, and step 5 says a pending fact never holds
# back the proposal, its preview or the sheet (about 150 characters).
# Raised to 23950 on 19 Dec 2026: Haiku runs skipped every check (no run log) and held the preview back.
# Following Anthropic's skill and Haiku 5.5 prompting guides, the
# rules now say what to do and why (build the preview in the same reply; get figures from logged checks), and
# step 7 lists what must hold before replying, with fix-and-rerun (about 590 characters).
# Raised to 24250 on 20 Dec 2026: in the brutal Haiku test the skill arm read the method, then answered from its own
# scripts (0 of 3 migration runs ran a check; 2 of 9 runs had a passing evidence sheet). A short "Before you reply"
# gate in SKILL.md and two routing rows in step 4 replace the step 7 list; net about 260 characters.
BASELINE_LIMIT = 24250


class Context(unittest.TestCase):
    def test_every_rule_anchor_is_still_in_the_skill(self):
        self.assertEqual(context_size.missing_anchors(context_size.tree_text), {})

    def test_the_method_does_not_grow_past_the_baseline(self):
        text = "\n".join(context_size.tree_text(n) for n in context_size.CORE)
        self.assertLessEqual(len(text), BASELINE_LIMIT)

    def test_full_workflow_instructions_are_conditional_and_bounded(self):
        regular = "\n".join(context_size.tree_text(n) for n in context_size.CORE)
        workflow = "\n".join(context_size.tree_text(n) for n in context_size.ROUTES["single result workflow"])
        # Both routes load core.md; raised with BASELINE_LIMIT on 19 Dec 2026 (about 590 characters).
        self.assertLessEqual(len(workflow), 26900)
        self.assertNotIn("workflow-finish", regular)

    def test_monthly_instructions_are_conditional_and_bounded(self):
        regular = "\n".join(context_size.tree_text(n) for n in context_size.CORE)
        monthly = "\n".join(context_size.tree_text(n) for n in context_size.ROUTES["month-long close"])
        self.assertNotIn("month-start", regular)
        self.assertLessEqual(len(monthly), 29950)

    def test_step_five_stays_whole_in_core(self):
        core = context_size.tree_text("modules/core.md")
        step5 = core[core.index("### 5. Propose"):core.index("### 6. After approval")]
        for phrase in ("fskill-output/proposal-<topic>.csv", "fcheck.py simulate", "fcheck.py preview",
                       "Jurnal,Tanggal,Akun,Cabang,Debit,Kredit,Keterangan", "never show a proposal that fails", "Stop."):
            self.assertIn(phrase, step5)


if __name__ == "__main__":
    unittest.main()
