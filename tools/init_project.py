# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Turn a fresh copy of the uvnb template into your own project.

Run once, from the repository root, right after creating your repo from the template:

    uv run tools/init_project.py                      # infer everything from git
    uv run tools/init_project.py my-pkg --owner me    # or be explicit

It renames the `project_name` package, fills in pyproject.toml, nbs/octavo.yml and the
notebooks, then (unless --no-uv) relocks and regenerates the library and README.
Delete the `tools/` folder afterwards if you like.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMPL_LIB = "project_name"
TMPL_NAME = "project-name"
TMPL_SLUG = "fercrcode/uvnb"
TMPL_PAGES = "fercrcode.github.io/uvnb"
TMPL_DESC = "A brief description of your project"
TMPL_AUTHORS = 'authors = [{name = "Your Name", email = "you@example.com"}]'


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def github_remote():
    "(owner, repo) from the `origin` remote, if it is a GitHub URL."
    m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", git("remote", "get-url", "origin"))
    return (m.group(1), m.group(2)) if m else (None, None)


def parse_args():
    owner, repo = github_remote()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name", nargs="?", default=repo,
                   help="Distribution name, e.g. my-pkg (default: GitHub repo name). Package becomes my_pkg.")
    p.add_argument("--owner", default=owner, help="GitHub user or organisation (default: from git remote)")
    p.add_argument("--repo", default=repo, help="GitHub repository name (default: from git remote, else NAME)")
    p.add_argument("--author", default=git("config", "user.name"), help="Author name (default: git user.name)")
    p.add_argument("--email", default=git("config", "user.email"), help="Author email (default: git user.email)")
    p.add_argument("--description", default=TMPL_DESC, help="One-line project description")
    p.add_argument("--no-uv", action="store_true", help="Only edit files; skip `uv lock`, nbdev-export, nbdev-readme")
    a = p.parse_args()
    a.repo = a.repo or a.name
    missing = [k for k in ("name", "owner", "author", "email") if not getattr(a, k)]
    if missing: p.error(f"could not infer {', '.join(missing)}; pass them explicitly (see --help)")
    a.lib = a.name.replace("-", "_").lower()
    if not a.lib.isidentifier(): p.error(f"{a.lib!r} is not a valid Python package name")
    return a


def main():
    a = parse_args()
    if not (ROOT / TMPL_LIB).is_dir():
        sys.exit(f"No `{TMPL_LIB}/` folder: this project looks initialised already.")

    def esc(s): return s.replace("\\", "\\\\").replace('"', '\\"')
    subs = [  # order matters: URLs before the bare names
        (TMPL_PAGES, f"{a.owner}.github.io/{a.repo}"),
        (TMPL_SLUG, f"{a.owner}/{a.repo}"),
        (TMPL_AUTHORS, f'authors = [{{name = "{esc(a.author)}", email = "{esc(a.email)}"}}]'),
        (TMPL_DESC, a.description),
        (TMPL_NAME, a.name),
        (TMPL_LIB, a.lib),
    ]
    files = [ROOT / "pyproject.toml", ROOT / "nbs" / "octavo.yml", *(ROOT / TMPL_LIB).glob("*.py"),
             *(ROOT / "nbs").rglob("*.ipynb")]
    for f in files:
        if ".ipynb_checkpoints" in f.parts: continue
        txt = new = f.read_text(encoding="utf-8")
        for old, rep in subs: new = new.replace(old, rep)
        if new != txt:
            f.write_text(new, encoding="utf-8")
            print(f"updated {f.relative_to(ROOT)}")
    (ROOT / TMPL_LIB).rename(ROOT / a.lib)
    print(f"renamed {TMPL_LIB}/ -> {a.lib}/")

    sys.stdout.flush()
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}  # don't leak this script's venv
    steps = [["uv", "lock"], ["uv", "run", "nbdev-export"], ["uv", "run", "nbdev-readme"]]
    if a.no_uv or not shutil.which("uv"):
        print("\nNow run:\n  " + "\n  ".join(" ".join(s) for s in steps))
    else:
        for s in steps:
            print(f"\n$ {' '.join(s)}", flush=True)
            subprocess.run(s, cwd=ROOT, env=env, check=True)
    print(f"""
Done. Next:
  uv run pre-commit install         # clean + export notebooks on every commit
  edit nbs/index.ipynb              # becomes README.md and the docs landing page
  GitHub: Settings -> Pages -> Source: "GitHub Actions"   (for the docs workflow)
  To publish to PyPI later: TEMPLATE.md -> "Releasing to PyPI" (releases stay off until you opt in)
Then commit. See TEMPLATE.md for the day-to-day workflow; `tools/` can be deleted.""")


if __name__ == "__main__":
    main()
