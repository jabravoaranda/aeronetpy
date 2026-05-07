# Examples

The examples are regular Python scripts under `examples/`. They use only the
files included in `tests/aeronet`.

## Read and inspect AERONET data

```powershell
python examples/read_aeronet.py
```

This script prints product metadata, DataFrame dimensions, time coverage and the
available AOD wavelengths.

## Basic processing

```powershell
python examples/basic_processing.py
```

This script adds aerosol typing, lidar wavelengths, log-AOD columns and a number
concentration column from the bundled `*.all` file.

## Plot AOD

```powershell
python examples/plot_aod.py
```

This script writes a compact AOD plot to `examples/output/`.

Generated outputs are intentionally kept outside the fixture data directory.
