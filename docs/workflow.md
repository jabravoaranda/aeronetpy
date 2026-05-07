# Processing Workflow

`aeronetpy` keeps the migrated AERONET submodule as a set of small, explicit
modules. The workflow is DataFrame-oriented and intentionally simple.

## 1. Read AERONET files

Use `aeronetpy.reader.reader` to parse files. It returns:

- a metadata dictionary with version, station, product type and PI fields,
- a `pandas.DataFrame` indexed by measurement datetime.

## 2. Inspect product type and available wavelengths

The AERONET product type in `header["aeronet_data"]` determines the column naming
pattern used by the interpolation helpers.

```python
from aeronetpy import utils

wavelengths = utils.find_available_aod_wavelengths(header, df)
```

## 3. Add derived AOD columns

Use `utils.add_interpol_aod` for a target wavelength or
`aeronet4lidar.aod_lidar_wavelengths_all` for 355, 532 and 1064 nm.

## 4. Add typing or concentration diagnostics

The `typing` module adds classification columns in place. The `utils` module
contains size-distribution and concentration helpers for AERONET inversion files.

## 5. Plot diagnostics

The `plot` module writes PNG figures for AOD time series and size distributions.
For automated tests and examples, write generated figures to a temporary or
ignored output directory rather than back into fixture data folders.

## Boundaries

The package does not download AERONET data and does not impose additional quality
screening beyond the behavior inherited from the migrated submodule.
