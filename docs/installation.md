# Installation

`aeronetpy` uses a standard `src/` Python package layout and can be installed in
editable mode during development.

## Development install with uv

```powershell
uv venv
uv pip install -e ".[dev,docs]"
```

Run the basic checks:

```powershell
python -c "import aeronetpy"
pytest --basetemp=.pytest_tmp
python scripts/build_docs.py
```

## Runtime install

```powershell
pip install -e .
```

## Runtime dependencies

- `numpy`
- `pandas`
- `scipy`
- `matplotlib`
- `pyyaml`
- `loguru`

The package does not require `gfatpy` at runtime.
