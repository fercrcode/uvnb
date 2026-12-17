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
5. Edit `nbs/index.ipynb` (it becomes `README.md` and the docs home page), then commit.
6. When you want to publish to PyPI, do the one-time setup in [Releasing to PyPI](#releasing-to-pypi). Until
   then releases are off: the Release workflow only reports which version it would publish.

## Day-to-day

Write code in `nbs/*.ipynb`. Cells marked `#| export` go to the module named by that notebook's
`#| default_exp`. Every other code cell is documentation and a test.

| Task | Command |
|---|---|
| Add a runtime / dev dependency | `uv add numpy` / `uv add --dev pooch` |
| Notebooks → library | `uv run nbdev-export` |
| Run all notebooks as tests | `uv run nbdev-test` |
| Tests with coverage, as CI runs them | `uv run coverage run -m nbdev.test --n-workers 0 && uv run coverage report` |
| Export + test + clean + README in one go | `uv run nbdev-prepare` |
| Regenerate `README.md` from `nbs/index.ipynb` | `uv run nbdev-readme` |
| Preview the docs locally | `uv run nbdev-preview` |
| Build the docs into `_docs/` | `uv run nbdev-docs` |
| Run every pre-commit check | `uv run pre-commit run --all-files` |
| Bump the version (`__init__.py`) | `uv run nbdev-bump-version` (patch; `--part 1` minor, `--part 0` major) |
| Build the package locally | `uv build` |
| Release to PyPI | bump the version, then merge to `main`: see [Releasing to PyPI](#releasing-to-pypi) |

Use the kernel from `.venv` in Jupyter or VS Code. nbdev must run in the same environment as your notebooks.

## CI, branches and releases

Work on feature branches and merge them into `main` through pull requests. `main` is what gets released.

| Event | What runs |
|---|---|
| Push to any branch | **CI** (`test.yaml`): pre-commit checks, notebook tests on Python 3.11 to 3.14, a coverage table in the run summary and, if you set `fail_under`, a coverage check. Nothing is uploaded. |
| Pull request | CI again, on the merge with the base branch. Into `main`, a **Release preview** check also says whether merging will publish a new version. |
| Push to `main` | **Docs** (`deploy.yaml`) rebuild and redeploy. **Release** (`release.yaml`) checks the version: see below. |

### Releasing to PyPI

Once releases are switched on (see *One-time setup* below), a version is released when `main` holds a
`__version__` that has no `v<version>` git tag yet:

1. On your feature branch, bump the version: `uv run nbdev-bump-version` (`--part 1` for a minor release,
   `--part 0` for a major one), then `uv sync` and commit `<package>/__init__.py`.
2. Open a pull request. Its **Release preview** check says "Merging publishes ... and tags v...".
3. Merge. The Release workflow runs the whole CI again, builds the sdist and wheel, installs the wheel in a clean
   environment to check that it imports with the right version, runs `twine check`, publishes to PyPI, creates the
   tag `v<version>` and a GitHub Release with generated notes and the built files, and uploads coverage to Codecov.

A merge without a version bump runs CI and redeploys the docs, but publishes nothing. Nothing is published unless
every CI job passes.

**One-time setup.** Publishing uses PyPI's [trusted publishing](https://docs.pypi.org/trusted-publishers/): PyPI
accepts the workflow's GitHub identity, so no API token is stored anywhere.

1. On [pypi.org](https://pypi.org/manage/account/publishing/), add a *pending* trusted publisher: your GitHub
   owner and repository, workflow `release.yaml`, environment `pypi`. Do the same on
   [test.pypi.org](https://test.pypi.org/manage/account/publishing/) with environment `testpypi`. A pending
   publisher reserves nothing until the first upload, so check that the name is free on PyPI first.
2. On GitHub, go to **Settings → Environments** and create `pypi` and `testpypi`. If your plan allows it, add
   yourself as a required reviewer of `pypi`: every release then waits for your approval.
3. Optional: sign in to [codecov.io](https://codecov.io) and enable the repository. Uploads use OIDC, so no
   `CODECOV_TOKEN` is needed. Coverage is uploaded only on releases, so the badge shows the released version.
4. Switch releases on. On GitHub, go to **Settings → Secrets and variables → Actions → Variables** and add the
   repository variable `PYPI_RELEASES` with the value `true`. The next push to `main` with an untagged version
   releases it, so first check `__version__`: a new project starts at `0.0.1`. Delete the variable, or set it to
   anything else, to switch releases off again.

**Rehearse on TestPyPI.** Once `release.yaml` is on `main`, run it by hand from any branch: **Actions → Release →
Run workflow**, with *TestPyPI* ticked. It runs CI, builds and publishes to TestPyPI only: no tag, GitHub Release
or Codecov upload. Install the result with
`pip install -i https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ <name>`.

**Things to know about releases:**

- **Don't create `v*` tags by hand.** The workflow treats a tagged version as released. If you tag a version
  that isn't on PyPI, merges will not publish it.
- **Each version can be uploaded only once.** PyPI never accepts the same version twice, even after a deletion.
  Fixes go out as a new version.
- **Failed releases can be re-run.** If a release fails after publishing (say, while creating the tag), re-run
  the workflow: the upload step skips files already on PyPI and the remaining steps complete.
- **Real releases come from `main` only.** A manual run from another branch without *TestPyPI* ticked fails.
- **The Release preview tells you what will happen.** It reports whether the version is already released,
  new but with releases off, or about to be published.
- **The template itself never publishes.** Release skips any package still named `project_name`.

**After the first release**, switch the installation instructions in `nbs/index.ipynb` to `pip install <name>`
and add badges under the title (replace `<owner>/<repo>` and `<name>`), then run `uv run nbdev-readme`:

```markdown
[![PyPI](https://img.shields.io/pypi/v/<name>)](https://pypi.org/project/<name>/)
[![Python versions](https://img.shields.io/pypi/pyversions/<name>)](https://pypi.org/project/<name>/)
[![CI](https://github.com/<owner>/<repo>/actions/workflows/test.yaml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/test.yaml)
[![Coverage](https://codecov.io/gh/<owner>/<repo>/graph/badge.svg)](https://codecov.io/gh/<owner>/<repo>)
```

For a private repository, Codecov's badge URL needs the token shown in the repository's Codecov settings.
Publishing to PyPI makes your source public (the sdist contains it), whatever the repository's visibility.

**Recommended GitHub settings:** under **Settings → Rules**, protect `main`. Require pull requests, and require
the CI checks *Notebooks clean & exported, lint* and *Tests (Python ...)* to pass before merging.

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
  static version in `pyproject.toml`, and nbdev's tools expect `__version__`. The Release workflow reads the
  version from the same place.
- **Coverage only sees code called through the package.** `coverage run -m nbdev.test --n-workers 0` measures
  `<package>/*.py`, but a notebook's own tests call the functions that its `#| export` cells defined in the
  notebook. Those calls don't register. Code counts only when a notebook calls it through an import, such as
  `from my_pkg.core import *` in `index.ipynb`. To make a notebook's tests count, call the exported module in them,
  as at the end of `nbs/00_core.ipynb`. Put the import in its own cell, and hide such tests with `#| hide` if they
  would clutter the docs. Once the number reflects your tests, set `fail_under` in `[tool.coverage.report]`, so that
  CI fails when coverage drops.
- **Hooks run through `uv run`**, so they use the nbdev and ruff versions pinned in `uv.lock`. Ruff
  checks notebooks for errors (e.g. undefined names) but does not reformat code; nbdev's own style is kept.
- **Python versions.** The CI matrix in `test.yaml` and the `Programming Language :: Python :: 3.x` classifiers
  in `pyproject.toml` list the same versions. Change them together, along with `requires-python`.
- **Keeping dependencies current.** Dependabot opens one pull request a month that updates the GitHub Actions
  used by the workflows, and CI tests it like any other. It leaves Python dependencies alone: refresh them with
  `uv lock --upgrade` (then `uv sync` and run the tests), for example before a release. Dependabot alerts and
  security updates are separate repository settings, under **Settings → Advanced Security**.
- **Notebooks that download data** (e.g. with `pooch`) can cache it in CI: see the commented-out
  `actions/cache` step in `test.yaml`.
- **Optional:** `uv run nbdev-install-hooks` adds a git merge driver that resolves most notebook merge
  conflicts, and a Jupyter hook that cleans notebooks on save.

## What's in the box

```
pyproject.toml            project metadata, uv dependency groups, [tool.nbdev], ruff, coverage
uv.lock / .python-version pinned environment (commit both)
nbs/index.ipynb           -> README.md and docs home page
nbs/00_core.ipynb         -> <package>/core.py (example: export, docs, tests, coverage-visible tests)
nbs/octavo.yml            docs site config (title, URL, nav)
<package>/                generated library (+ __init__.py holding __version__)
.pre-commit-config.yaml   nbdev-clean, nbdev-export, ruff, basic file checks
.github/workflows/
  test.yaml               CI on every branch and PR: pre-commit checks, notebook tests on Python 3.11 to 3.14,
                          coverage summary (+ release preview on PRs into main)
  release.yaml            on main, if PYPI_RELEASES is true and __version__ is untagged: CI + build + smoke
                          test + PyPI + tag + GitHub Release + Codecov; manual runs can rehearse on TestPyPI
  deploy.yaml             build docs with uv and deploy to GitHub Pages
.github/actions/
  package-version/        reads __version__ (via pyproject.toml) and whether v<version> is already tagged
.github/dependabot.yml    monthly grouped pull request updating the GitHub Actions used by the workflows
tools/init_project.py     one-off initialiser (delete after use)
```

## Maintaining the template itself

The template is a working project, so it follows the same rules. After changing notebooks, run
`uv run nbdev-prepare` and check that `uv run pre-commit run --all-files` passes before committing.
Before a release, run `uv lock --upgrade`, the checks above, and `tools/init_project.py` on a scratch copy.
Files under `.github/` are not rewritten by `tools/init_project.py`, so they must not name the package: the
workflows read it from `pyproject.toml` at run time. The Release workflow skips the template (package
`project_name`), so pushes here run CI and deploy the docs, but publish nothing.
