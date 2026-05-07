# aeronetpy

`aeronetpy` is a Python library for reading, processing and plotting AERONET data
files. It was migrated from the historical `gfatpy.aeronet` submodule into an
independent package.

## Installation

For development with `uv`:

```powershell
uv pip install -e ".[dev]"
```

For runtime use:

```powershell
pip install -e .
```

## Minimal Usage

```python
from aeronetpy.reader import reader
from aeronetpy import utils

header, df = reader("path/to/aeronet_file.lev15")
df = utils.add_interpol_aod(header, df, target_wavelength=532)
```

## Migration Status

The package now uses a standard `src/aeronetpy` layout and no longer imports
`gfatpy` internally. The small utilities that the old submodule used from
`gfatpy` were copied or replaced locally:

- YAML loading
- datetime coercion
- plotting color generation

The public module names from the copied submodule are preserved:

- `aeronetpy.reader`
- `aeronetpy.utils`
- `aeronetpy.typing`
- `aeronetpy.plot`
- `aeronetpy.aeronet4lidar`

## Tests

Run:

```powershell
pytest --basetemp=.pytest_tmp
```

The initial test suite combines small synthetic fixtures with the Granada sample
files in `tests/aeronet`.
