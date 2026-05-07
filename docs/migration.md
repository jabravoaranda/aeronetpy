# Migration Notes

`aeronetpy` was initialized from the AERONET submodule copied out of `gfatpy`.

The copied tests referenced external datasets under `tests/datos/aeronet`. The
initial suite now uses small synthetic fixtures plus the Granada sample files in
`tests/aeronet`. Those tests cover package imports, AERONET header and CSV
parsing, AOD interpolation, nearest-time AOD lookup, typing helpers, and plotting
against real AERONET files.

Internal `gfatpy` dependencies found during migration:

- `gfatpy.utils.io.read_yaml`: replaced by `aeronetpy._compat.read_yaml`.
- `gfatpy.utils.utils.parse_datetime`: replaced by `aeronetpy._compat.parse_datetime`.
- `gfatpy.utils.plot.color_list`: replaced by `aeronetpy._compat.color_list`.

No runtime dependency on `gfatpy` is currently required.
