# uvnb: nbdev 3 + uv project template

A Python package template where code, docs and tests live in Jupyter notebooks
([nbdev 3](https://nbdev.fast.ai/)) and the environment is managed by [uv](https://docs.astral.sh/uv/).
It ships fully scaffolded and tested. You don't need to run `nbdev-new`.

## Start a new project

1. On GitHub, click **Use this template** → create your repo, then clone it.
2. Initialise it (needs only [uv](https://docs.astral.sh/uv/getting-started/installation/)):

   ```bash
   uv run tools/init_project.py --description "What my package does"
   ```

   With no arguments, it reads the package name and GitHub owner from the `origin` remote and the author from
   `git config`. Pass them explicitly if needed (`uv run tools/init_project.py my-pkg --owner my-org`).
   It renames `project_name/`, fills in `pyproject.toml`, `nbs/octavo.yml` and the notebooks, relocks, and
   regenerates the library and `README.md`.
3. Install the git hooks: `uv run pre-commit install`
4. On GitHub, go to **Settings → Pages → Source** and choose **GitHub Actions** so the docs workflow can publish.
5. Optional: add a `CODECOV_TOKEN` repository secret to upload coverage. Without one, that step is skipped.
6. Edit `nbs/index.ipynb` (it becomes `README.md` and the docs home page), then commit.

## Day-to-day

Write code in `nbs/*.ipynb`. Cells marked `#| export` go to the module named by that notebook's
`#| default_exp`. Every other code cell is documentation and a test.

| Task | Command |
|---|---|
| Add a runtime / dev dependency | `uv add numpy` / `uv add --dev pooch` |
| Notebooks → library | `uv run nbdev-export` |
| Run all notebooks as tests | `uv run nbdev-test` |
| Export + test + clean + README in one go | `uv run nbdev-prepare` |
| Regenerate `README.md` from `nbs/index.ipynb` | `uv run nbdev-readme` |
| Preview the docs locally | `uv run nbdev-preview` |
| Build the docs into `_docs/` | `uv run nbdev-docs` |
| Run every pre-commit check | `uv run pre-commit run --all-files` |
| Bump the version (`__init__.py`) | `uv run nbdev-bump-version` (`--part 1` for minor) |
| Build / publish to PyPI | `uv build` / `uv publish` |

Use the kernel from `.venv` in Jupyter or VS Code. nbdev must run in the same environment as your notebooks.

## Things worth knowing

- **Never edit the generated files.** `<package>/*.py` and `_modidx.py` come from the notebooks and
  `README.md` comes from `nbs/index.ipynb`. Edit the notebook and re-export. The pre-commit hook and CI fail
  if they are out of sync.
- **Docs and README mostly show saved outputs.** Run a notebook in Jupyter before committing if you want its
  outputs to appear. `nbdev-clean` keeps outputs and strips only noisy metadata. One exception: in notebooks that
  call `show_doc`, `nbdev-docs` re-runs exported cells, `show_doc` cells and **every cell containing an import**.
  So keep imports in their own cell(s) at the top. A cell that both imports and uses variables from earlier cells
  breaks the docs build with a `NameError`.
- **nbdev 3 conventions.** All settings live in `pyproject.toml`; there is no `settings.ini`. nbdev reads
  name, description, authors and `[project.urls]` from `[project]`. `[tool.nbdev]` only holds overrides of
  nbdev's defaults. CLI commands and flags use hyphens (`nbdev-export`, `--n-workers`). The version lives in
  `<package>/__init__.py` and setuptools reads it from there. Keep the `[project.entry-points.nbdev]` entry,
  which nbdev uses to resolve doc links.
- **Docs engine.** `nbs/octavo.yml` selects [Octavo](https://github.com/AnswerDotAI/octavo), nbdev's current
  default. It is pure Python, so it needs no Quarto install. To use Quarto instead, delete `octavo.yml`: nbdev
  then generates `nbs/_quarto.yml`/`nbdev.yml` and needs `uv run nbdev-install-quarto`.
- **Version: one source of truth.** `__version__` in `<package>/__init__.py` is the only place the version is
  written. `pyproject.toml` reads it from there (`dynamic = ["version"]`), and `[tool.uv] cache-keys` makes `uv sync`
  rebuild the installed metadata when it changes. A hidden test in `nbs/index.ipynb` fails if the installed version
  ever disagrees. Bump with `uv run nbdev-bump-version`. `uv version --bump` doesn't apply: it only handles a
  static version in `pyproject.toml`, and nbdev's tools expect `__version__`.
- **Coverage** (`coverage run -m nbdev.test --n-workers 0`) only counts package code that the notebooks
  call through imports such as `from my_pkg.core import *`. Functions defined and tested inside the notebook
  itself do not register, so treat the number as a rough indicator.
- **Hooks run through `uv run`**, so they use the nbdev and ruff versions pinned in `uv.lock`. Ruff
  checks notebooks for errors (e.g. undefined names) but does not reformat code; nbdev's own style is kept.
- **Optional:** `uv run nbdev-install-hooks` adds a git merge driver that resolves most notebook merge
  conflicts, and a Jupyter hook that cleans notebooks on save.

## What's in the box

```
pyproject.toml            project metadata, uv dependency groups, [tool.nbdev], ruff, coverage
uv.lock / .python-version pinned environment (commit both)
nbs/index.ipynb           -> README.md and docs home page
nbs/00_core.ipynb         -> <package>/core.py (example: export, docs, tests)
nbs/octavo.yml            docs site config (title, URL, nav)
<package>/                generated library (+ __init__.py holding __version__)
.pre-commit-config.yaml   nbdev-clean, nbdev-export, ruff, basic file checks
.github/workflows/
  test.yaml               pre-commit checks + notebook tests on Python 3.11 to 3.14 (+ optional Codecov)
  deploy.yaml             build docs with uv and deploy to GitHub Pages
tools/init_project.py     one-off initialiser (delete after use)
```

## Maintaining the template itself

The template is a working project, so it follows the same rules. After changing notebooks, run
`uv run nbdev-prepare` and check that `uv run pre-commit run --all-files` passes before committing.
Before a release, run `uv lock --upgrade`, the checks above, and `tools/init_project.py` on a scratch copy.
