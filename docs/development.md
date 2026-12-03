# Development Notes

IronSleuth is an experimental learning project. Keep changes small enough to understand, review, and test.

## Local setup

The project targets Python 3.11 or newer in the initial scaffold. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
pip install -e ".[dev]"
```

## Quality checks

Use the configured tools as implementation begins:

```bash
ruff check .
pytest
```

These commands may have little to test until functional code and tests are added.

## Working approach

- Read the relevant architecture and security notes before implementing a feature.
- Work on one small task at a time.
- Understand the proposed approach before accepting generated code.
- Add tests alongside behavior.
- Record important architectural choices in `docs/adr/`.
- Update documentation when implementation and decisions change.
