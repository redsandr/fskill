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

BASELINE_LIMIT = 21700  # characters of SKILL.md plus core.md in 1.1.1: 21685


class Context(unittest.TestCase):
    def test_every_rule_anchor_is_still_in_the_skill(self):
        self.assertEqual(context_size.missing_anchors(context_size.tree_text), {})

    def test_the_method_does_not_grow_past_the_baseline(self):
        text = "\n".join(context_size.tree_text(n) for n in context_size.CORE)
        self.assertLessEqual(len(text), BASELINE_LIMIT)

    def test_step_five_stays_whole_in_core(self):
        core = context_size.tree_text("modules/core.md")
        step5 = core[core.index("### 5. Propose"):core.index("### 6. After approval")]
        for phrase in ("fskill-output/proposal-<topic>.csv", "fcheck.py simulate", "fcheck.py preview",
                       "Jurnal,Tanggal,Akun,Cabang,Debit,Kredit,Keterangan", "never show a proposal that fails", "Stop."):
            self.assertIn(phrase, step5)


if __name__ == "__main__":
    unittest.main()
