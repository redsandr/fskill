import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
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


if __name__ == "__main__":
    unittest.main()
