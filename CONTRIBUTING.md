# Contributing to fskill

Thank you for helping. fskill is used on real books, so every change is held to the same standard as the method itself: proven before it is shown.

## Ground rules

- **No real data, ever.** Examples, tests and issues use fictional companies only. The leak checker blocks commits that contain real names, codes or amounts.
- **Rules over reminders.** If a change matters, add a check or a test that fails without it, not only a sentence in the method.
- **Plain language.** The skill is read by finance staff. Keep replies and documents free of tool jargon.

## Set up

```bash
git clone https://github.com/redsandr/fskill.git
cd fskill
pip install openpyxl
python -m unittest discover -s tests
```

## Before every commit

```bash
python -m unittest discover -s tests
python tools/leak_check.py --blocklist <your private blocklist>
```

Keep your blocklist outside the repository. CI runs the tests on Windows and Ubuntu with Python 3.10 and 3.12, and the generic leak patterns on every push.

## Kinds of change

| Change | What it needs |
|---|---|
| A fix to a check in `skills/fskill/checks/fcheck.py` | A unit test that fails before the fix and passes after |
| A change to the method in `skills/fskill/modules/core.md` | A test case in `evals/` that shows the behaviour, and a line in `evals/RESULTS.md` once it has run |
| A new module | A real problem that was solved, rewritten with fictional data, with its own test cases that pass on Claude Haiku |
| A new agent in the installer | The agent's skills folder from its official documentation, added to `tools/install.py`; then refresh the README tables |
| Diagrams or demos | Edit the SVG in `assets/` or the relevant renderer under `tools/`, then render again |

Refresh the installation guide tables after changing `tools/install.py`:

```bash
python tools/install.py --markdown en
python tools/install.py --markdown id
```

Paste each output between the `AGENTS_TABLE` markers in `docs/installation.md` and `docs/pemasangan.md`. A unit test compares the tables with the installer output.

## Pull requests

- One topic per pull request, with a short description of the problem and how the change was proven.
- Update `CHANGELOG.md` under a new version heading.
- Commits are written in the imperative, for example "Add a check for unbalanced period totals".

## Reporting problems

Open an issue with the fictional example that shows the problem, what the agent did, and what it should have done. For structured feedback on a whole case, use [docs/umpan-balik.md](docs/umpan-balik.md). For security issues, see [SECURITY.md](SECURITY.md).

## Repository navigation

See the [repository map](docs/repository-map.md) for source, tests, evaluations,
packaging and local handoff locations. Local handoff notes preserve context;
they do not replace the user's current scope or approve proposed work.
