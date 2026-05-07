import matplotlib.pyplot as plt

from aeronetpy import aeronet4lidar, plot, reader, typing, utils

# Plot volumne size Distribution
SMALL_SIZE = 12
MEDIUM_SIZE = 14
BIGGER_SIZE = 18

plt.rc("font", size=MEDIUM_SIZE)  # controls default text sizes
plt.rc("axes", titlesize=MEDIUM_SIZE)  # fontsize of the axes title
plt.rc("axes", labelsize=MEDIUM_SIZE)  # fontsize of the x and y labels
plt.rc("xtick", labelsize=MEDIUM_SIZE)  # fontsize of the tick labels
plt.rc("ytick", labelsize=MEDIUM_SIZE)  # fontsize of the tick labels
plt.rc("legend", fontsize=SMALL_SIZE)  # legend fontsize
plt.rc("figure", titlesize=BIGGER_SIZE)  # fontsize of the figure title


# __all__ = [AERONET_INFO, SMALL_SIZE, MEDIUM_SIZE, BIGGER_SIZE]

__all__ = ["reader", "aeronet4lidar", "plot", "typing", "utils"]

__doc__ = """
# aeronetpy

Tools for reading, processing, typing and plotting AERONET aerosol products.

`aeronetpy` is a standalone package extracted from the historical
`gfatpy.aeronet` submodule. The public API keeps the original module boundaries
while replacing small `gfatpy` utility dependencies with local equivalents.

Typical workflows start with `aeronetpy.reader.reader`, which returns an AERONET
metadata dictionary and a `pandas.DataFrame` indexed by measurement time.
Processing utilities then add interpolated AOD values, logarithmic AOD columns,
particle concentration estimates, or aerosol typing columns.

Public modules:

* `aeronetpy.reader`: file header and data loading.
* `aeronetpy.utils`: AOD interpolation, lookup and particle-size utilities.
* `aeronetpy.typing`: aerosol typing helpers.
* `aeronetpy.plot`: AOD and size-distribution plotting.
* `aeronetpy.aeronet4lidar`: convenience helpers for lidar wavelengths.
"""
