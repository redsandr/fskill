"""Tell the user when a newer fskill release exists, checking GitHub at most once a day.

    fcheck.py update-check            (prints one line when a newer release exists; prints nothing otherwise)
    fcheck.py update-check --quiet    (the same, for a session-start hook: silent when up to date or offline)

Privacy: the request carries only a generic User-Agent and the repository name. No file, name or
personal data is sent. Set FSKILL_NO_UPDATE_CHECK=1 to make no network request at all.
"""
import json
import os
import re
import time
import urllib.request
from pathlib import Path

REPO = "redsandr/fskill"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
DAY = 24 * 3600
SKILL_ROOT = Path(__file__).resolve().parents[1]


def cache_path():
    return Path.home() / ".fskill" / "update-check.json"


def installed_version(skill_root=SKILL_ROOT):
    text = (Path(skill_root) / "SKILL.md").read_text(encoding="utf-8", errors="replace")
    m = re.search(r'(?m)^\s+version:\s*"?([\d.]+)"?', text)
    return m.group(1) if m else None


def newer(a, b):
    def parts(v):
        return tuple(int(x) for x in re.findall(r"\d+", v or "0"))[:3]
    return parts(a) > parts(b)


def fetch_latest(url=LATEST_URL, timeout=3):
    req = urllib.request.Request(url, headers={"User-Agent": "fskill-update-check",
                                               "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r).get("tag_name", "").lstrip("v") or None
    except (OSError, ValueError):
        return None


def latest_version(cache=None, now=None, fetch=fetch_latest):
    """The newest known release. Refreshes the cache when it is older than a day; keeps the old value if offline."""
    cache = cache_path() if cache is None else Path(cache)
    now = time.time() if now is None else now
    data = {}
    if cache.exists():
        try:
            data = json.loads(cache.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
    if now - data.get("checked_at", 0) >= DAY:
        found = fetch()
        if found:
            data = {"checked_at": now, "latest": found}
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(data), encoding="utf-8")
    return data.get("latest")


def notice(skill_root=SKILL_ROOT, cache=None, now=None, fetch=fetch_latest):
    """The one line to show, or None when there is nothing to say."""
    if os.environ.get("FSKILL_NO_UPDATE_CHECK") == "1":
        return None
    here = installed_version(skill_root)
    latest = latest_version(cache=cache, now=now, fetch=fetch)
    if not here or not latest or not newer(latest, here):
        return None
    return (f"fskill {latest} is out (this copy is {here}). Update: python tools/install.py update, "
            f"or npx skills update -g, or download the new zip from the releases page.")


def main(quiet=False):
    # quiet changes nothing on purpose: "nothing to say" already prints nothing.
    line = notice()
    if line:
        print(line)
    return 0
