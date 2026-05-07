# Contributing

## Local setup

```powershell
uv venv
uv pip install -e ".[dev,docs]"
```

## Checks

```powershell
python -c "import aeronetpy"
pytest --basetemp=.pytest_tmp
ruff check .
python scripts/build_docs.py
```

## Documentation

- Edit narrative pages in `docs/`.
- Edit public API documentation in Python docstrings.
- Build the static site with `python scripts/build_docs.py`.
- Preview locally with:

```powershell
python -m http.server 8000 --directory site
```

## Data policy

Keep examples reproducible with compact fixture files. Generated plots and other
outputs should go to ignored output directories, not into tracked fixture data.
