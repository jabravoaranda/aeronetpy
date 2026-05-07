# Read, process and inspect AERONET aerosol products

`aeronetpy` is a lightweight scientific Python package for AERONET text files.
It provides a small API to read AERONET products, inspect metadata and time
series, interpolate AOD to target wavelengths, derive basic aerosol descriptors,
and generate quick diagnostic plots.

[Quick start](quickstart.html) [API reference](api/aeronetpy.html)

## What the package does

- Read AERONET `*.all`, `*.lev15`, `*.ONEILL_lev15` and related text products.
- Return a metadata dictionary and a `pandas.DataFrame` indexed by measurement time.
- Detect available AOD wavelengths and interpolate AOD to scientific target wavelengths.
- Add lidar-oriented AOD columns at 355, 532 and 1064 nm.
- Compute fine-mode fraction, log-AOD columns and size-distribution concentration summaries.
- Apply compact aerosol typing helpers based on Angstrom exponent, SSA and depolarization ratio.
- Create quick AOD and particle-size distribution plots.

## Typical workflow

```python
from pathlib import Path

from aeronetpy.reader import reader
from aeronetpy.aeronet4lidar import aod_lidar_wavelengths_all

data_path = Path("tests/aeronet/20200701_20200801_Granada.all")
header, df = reader(str(data_path))

df = aod_lidar_wavelengths_all(header, df)
print(header["aeronet_station"], df["AOD_Coincident_Input[532nm]"].head())
```

## Documentation map

- [Installation](installation.html): local and development installation.
- [Quickstart](quickstart.html): first reproducible workflow with bundled data.
- [Processing workflow](workflow.html): module boundaries and common operations.
- [Examples](examples.html): small scripts using files in `tests/aeronet`.
- [API reference](api/aeronetpy.html): generated from docstrings with `pdoc`.
- [Modules](modules.html): public module index.
- [Contributing](contributing.html): development and documentation workflow.
- [License](license.html): MIT license.

## Migration status

`aeronetpy` was migrated from the historical `gfatpy.aeronet` submodule. The
package is now standalone: internal imports no longer depend on `gfatpy`, while
the public module names are preserved where practical.
