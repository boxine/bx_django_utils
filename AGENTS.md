# bx_django_utils

Also read `README.md` — don't duplicate its content here.

Reusable Django utility library (`bx_django_utils`), published to PyPI. The Django project used for tests lives
in `bx_django_utils_tests/`. See `.claude/CLAUDE.md` for the package overview.

## Commands

Run `make help` for all targets. Everything runs via `uv`.

- `make test` — run tests (parallel, shuffled)
- `make lint` — `ruff check --fix` (line length 120, single quotes)
- `make ty` — type check
- `make nox` — full matrix of Python and Django versions (see `noxfile.py`)
- `make playwright-tests` — browser tests (run `make playwright-install` once)

## Generated files — do not edit by hand

- `README.md` is partly generated. Run `make update-readme`. A test fails if it is out of date.
- `*.snapshot.*` files are created by the tests. Update them with `make update-test-snapshot-files`.
- Test app migrations are recreated with `make update-test-migrations`. Never write them manually.
- Some snapshots exist per Django version (`_django52_`, `_django60_`, ...). Update all of them via `make nox`.

## Rules

- Library code must work on every Python and Django version in `noxfile.py`. Do not use newer-only APIs
  without a fallback.

## Derived from a vibe-template source template

The `[vibe_template]` table in `pyproject.toml` records the template and the applied revisions. An AI agent
updates this project from the source template via the `update-project` skill —
see `.vibe/skills/update-project/SKILL.md` in the vibe-template clone. Propose it when the template has moved on.
If you improve template-owned tooling (e.g. test matrix, CI, test setup) in a way that also helps other
projects, propose the `update-template` skill — it ports the change back into the source template via the
vibe-template clone (the way back).
