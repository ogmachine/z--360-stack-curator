# Repository instructions

## Project purpose and sources of truth

This is a data-driven portfolio/stack-curation project for classifying and
comparing starred repositories, tools, capabilities, and agent runtimes.
Treat `README.md` and the tracked governance documents under `docs/` as
context; verify every referenced path exists before relying on it.

The canonical data model is defined by `schema/`; curated source data is under
`data/`; portfolio-specific policy is in `config/portfolio-rules.json`.
Inspect these before changing classifiers, schemas, or generated summaries.
Keep generated outputs reproducible and distinguish source data from exports.

## Commands and validation

- Install Python dependency when required: `python -m pip install requests`
- Fetch starred repositories: `python scripts/fetch_stars.py --user <user> --output data/repos.json`
- Build stack summary: `python scripts/build_stack.py --repos data/repos.json --output data/stack-summary.json`
- Static Python check: `python -m compileall -q scripts`

No automated test runner or package-manager manifest is present. The fetch
script makes network requests and writes data; run it only when requested.
Prefer the local build/classification scripts for offline changes and inspect
their output before replacing tracked data.

## Boundaries

- Do not overwrite user-curated `data/`, `config/`, or `exports/` without
  checking the diff and preserving recoverable inputs.
- Do not add credentials or private repository metadata to tracked outputs.
- Confirm before broadening a network fetch, changing the taxonomy/schema, or
  replacing portfolio-wide standards.
- README links may be stale; inspect the actual tracked tree rather than
  creating guessed files to satisfy a reference.
- Report whether validation was static, local, or network-backed.
