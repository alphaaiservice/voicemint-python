# Releasing voicemint (Python)

Releases are cut by pushing a tag. `.github/workflows/release.yml` then checks
the version, runs CI, builds the sdist and wheel, publishes them to
[PyPI](https://pypi.org/project/voicemint/) with trusted publishing and creates
the GitHub Release. No one uploads from a laptop and there is no PyPI token.

## Cut a release

1. Bump the version in **both** places (the workflow fails if they differ):
   - `pyproject.toml` → `[project] version`
   - `src/voicemint/_version.py` → `__version__`

   While the major version is 0, a breaking change bumps the minor version.
   Use plain `X.Y.Z`: PyPI rewrites a semver suffix such as `-rc.1` to `rc1`,
   so the built file names would not match the check in the workflow.
2. Add a `## X.Y.Z` section at the top of `CHANGELOG.md`. It becomes the
   GitHub Release notes, and the release fails without it.
3. Check locally, then merge to `main` through a pull request:

   ```bash
   .github/scripts/release-verify.sh X.Y.Z   # prints the release notes
   python -m build && python -m twine check --strict dist/*
   ```
4. Tag the merged commit on `main` and push the tag:

   ```bash
   git switch main && git pull
   git tag -a vX.Y.Z -m "voicemint X.Y.Z"
   git push origin vX.Y.Z
   ```
5. Approve the `pypi` environment deployment in the Actions run if the
   environment has required reviewers.

The tag must be exactly `v` + the package version. A mismatch fails the run
before anything is built.

### Dry run

Actions → **Release** → Run workflow, leave **dry_run** ticked. It runs every
check and builds the distributions (downloadable as the `release-dist`
artifact) but publishes nothing. A manual run on a tag with **dry_run**
unticked publishes, which is how a failed release is retried.

## One-time setup

### GitHub (repository settings)

- **Environments → New environment → `pypi`**. Recommended: required
  reviewers, and deployment tags limited to `v*`.
- No secrets are needed.

### PyPI (trusted publisher)

The project `voicemint` does not exist on PyPI yet, so add a **pending
publisher** from the `alphaaiservice` organization account (Your organizations
→ alphaaiservice → Publishing → Add a new pending publisher → GitHub):

| field | value |
|---|---|
| PyPI project name | `voicemint` |
| Owner | `alphaaiservice` |
| Repository name | `voicemint-python` |
| Workflow name | `release.yml` |
| Environment name | `pypi` |

The first tag push then creates the project, owned by the organization. After
that the publisher is listed under the project's **Publishing** settings.

## What the workflow checks

- tag == `v` + `pyproject.toml` version == `_version.py` version;
- `CHANGELOG.md` has a non-empty section for the version;
- `ci.yml` (ruff, pytest on Python 3.9–3.13, build, wheel install);
- `twine check --strict` and the expected file names in `dist/`.
