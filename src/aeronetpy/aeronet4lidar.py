import pandas as pd

from aeronetpy.utils import add_interpol_aod


def aod_lidar_wavelengths_all(header: dict, df: pd.DataFrame) -> pd.DataFrame:
    """Add AOD columns at common elastic lidar wavelengths.

    Args:
        header: AERONET header dictionary returned by `aeronetpy.reader.reader`.
        df: AERONET DataFrame. It must contain the AOD columns required to
            interpolate or extrapolate 355, 532 and 1064 nm for the file type.

    Returns:
        The input DataFrame with additional AOD columns for 355, 532 and
        1064 nm. Wavelength units are nanometres.
    """

    df = add_interpol_aod( header, df, 355, 440, None)
    df = add_interpol_aod( header, df, 532, 440, 675)
    df = add_interpol_aod( header, df, 1064, None, 1020)
    return df
