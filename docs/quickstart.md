# Quickstart

The repository includes compact Granada AERONET files under `tests/aeronet`.
Those files make the examples reproducible without downloading external data.

## Read a file

```python
from pathlib import Path

from aeronetpy.reader import reader

path = Path("tests/aeronet/20200701_20200801_Granada.all")
header, df = reader(str(path))

print(header)
print(df.index.min(), df.index.max())
print(df.shape)
```

## Add lidar wavelengths

```python
from aeronetpy.aeronet4lidar import aod_lidar_wavelengths_all

df = aod_lidar_wavelengths_all(header, df)
print(df[["AOD_Coincident_Input[355nm]", "AOD_Coincident_Input[532nm]"]].head())
```

## Find AOD near a target time

```python
from datetime import datetime

from aeronetpy import utils

aod_532, measured_time = utils.find_aod(
    header,
    df,
    target_wavelength=532,
    target_datetime=datetime(2020, 7, 1, 8, 0, 15),
    allowed_time_gap_hour=0.5,
)

print(aod_532, measured_time)
```

## Add aerosol typing columns

```python
from aeronetpy import typing

df = typing.angstrom_exponent_typing(df)
df = typing.lee_typing(df)
df = typing.shin_typing(df)

print(df[["angstrong_typing", "lee_typing", "shin_typing"]].head())
```
