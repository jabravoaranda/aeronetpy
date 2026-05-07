from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from aeronetpy import utils


def test_available_wavelengths_and_interpolated_aod():
    header = {"aeronet_data": "AOD Level 1.5"}
    df = pd.DataFrame(
        {
            "AOD_440nm": [0.10, 0.20],
            "AOD_675nm": [0.05, 0.10],
        }
    )

    assert utils.find_available_aod_wavelengths(header, df) == [440, 675]

    result = utils.add_interpol_aod(
        header,
        df.copy(),
        target_wavelength=532,
        bottom_wavelength=440,
        up_wavelength=675,
    )

    assert "AOD_532nm" in result
    assert np.isfinite(result["AOD_532nm"]).all()
    assert result["AOD_532nm"].between(result["AOD_675nm"], result["AOD_440nm"]).all()


def test_find_nearest_wavelength_between_two_available_values():
    header = {"aeronet_data": "AOD Level 1.5"}
    df = pd.DataFrame({"AOD_440nm": [0.10], "AOD_675nm": [0.05]})

    assert utils.find_nearest_wavelength(header, df, 532) == (440, 675)


def test_calculate_fine_mode_fraction_preserves_pandas_type():
    fine = pd.Series([0.25, 0.50])
    total = pd.Series([1.0, 2.0])

    result = utils.calculate_fine_mode_fraction(fine, total)

    assert isinstance(result, pd.Series)
    assert result.tolist() == [0.25, 0.25]


def test_calculate_fine_mode_fraction_rejects_mismatched_lengths():
    with pytest.raises(ValueError):
        utils.calculate_fine_mode_fraction(np.array([1.0]), np.array([1.0, 2.0]))


def test_find_aod_uses_nearest_datetime_and_existing_column():
    header = {"aeronet_data": "AOD Level 1.5"}
    df = pd.DataFrame(
        {
            "AOD_440nm": [0.10, 0.20],
            "AOD_675nm": [0.05, 0.10],
        },
        index=pd.to_datetime(["2020-07-01 08:00:00", "2020-07-01 08:30:00"]),
    )

    found_aod, measured_datetime = utils.find_aod(
        header,
        df,
        532,
        datetime(2020, 7, 1, 8, 10, 0),
        allowed_time_gap_hour=0.5,
    )

    assert found_aod is not None
    assert measured_datetime == datetime(2020, 7, 1, 8, 0, 0)
