# Modules

## `aeronetpy.reader`

File parsing utilities:

- `header`: parse AERONET metadata.
- `reader`: load one or more AERONET files into a datetime-indexed DataFrame.

## `aeronetpy.utils`

Processing helpers:

- AOD wavelength detection and interpolation.
- Log-AOD columns.
- Fine-mode fraction.
- Size-distribution resampling.
- Number/surface concentration integration.
- AOD lookup near a target datetime.

## `aeronetpy.typing`

Aerosol typing helpers:

- `angstrom_exponent_typing`
- `lee_typing`
- `shin_typing`

## `aeronetpy.plot`

Quick plotting utilities:

- `distribution`
- `aod`

## `aeronetpy.aeronet4lidar`

Lidar-oriented convenience helpers:

- `aod_lidar_wavelengths_all`

## API Reference

The full API reference is generated from docstrings with `pdoc`:

[Open API reference](api/aeronetpy.html)
