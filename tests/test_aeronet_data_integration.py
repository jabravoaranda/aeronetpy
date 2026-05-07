from datetime import datetime
from pathlib import Path

import numpy as np

from aeronetpy import plot, typing, utils
from aeronetpy.aeronet4lidar import aod_lidar_wavelengths_all
from aeronetpy.reader import reader


DATA_DIR = Path(__file__).parent / "aeronet"
ALL_FILE = DATA_DIR / "20200701_20200801_Granada.all"
LEV15_FILE = DATA_DIR / "20200701_20200801_Granada.lev15"
ONEILL_LEV15_FILE = DATA_DIR / "20200701_20200801_Granada.ONEILL_lev15"


def test_reader_with_real_aeronet_files():
    all_header, aeronet_all = reader(str(ALL_FILE))
    lev15_header, aeronet_lev15 = reader(str(LEV15_FILE))
    oneill_header, aeronet_oneill = reader(str(ONEILL_LEV15_FILE))

    assert all_header["aeronet_data"] == "Almucantar Level 1.5 Inversion"
    assert lev15_header["aeronet_data"] == "AOD Level 1.5"
    assert oneill_header["aeronet_data"] == "SDA Retrieval Level 1.5"
    assert len(aeronet_all) == 56
    assert len(aeronet_lev15) == 222
    assert len(aeronet_oneill) == 222


def test_processing_with_real_aeronet_all_file():
    all_header, aeronet_all = reader(str(ALL_FILE))

    aeronet_all = typing.angstrom_exponent_typing(aeronet_all)
    aeronet_all = typing.lee_typing(aeronet_all)
    aeronet_all = typing.shin_typing(aeronet_all)
    aeronet_all = aod_lidar_wavelengths_all(all_header, aeronet_all)
    aeronet_all = utils.add_logAOD(all_header, aeronet_all)
    aeronet_all = utils.distribution_to_total_concentration(
        aeronet_all, concentration_type="number", reference_radius_nm=100
    )

    assert sum(aeronet_all["angstrong_typing"] == "FINE") == 37
    assert sum(aeronet_all["lee_typing"] == "MIXTURE") == 15
    assert sum(aeronet_all["shin_typing"] == "PD") == 14
    assert "AOD_Coincident_Input[532nm]" in aeronet_all
    assert "lnAOD440" in aeronet_all
    assert "number_concentration_above_100" in aeronet_all


def test_find_aod_with_real_aeronet_files():
    target_datetime = datetime(2020, 7, 1, 8, 0, 15)

    all_header, aeronet_all = reader(str(ALL_FILE))
    found_aod, measured_datetime = utils.find_aod(
        all_header, aeronet_all, 532, target_datetime, allowed_time_gap_hour=0.5
    )
    assert found_aod is not None
    assert measured_datetime is not None
    assert np.round(found_aod, 5) == 0.06419
    assert (measured_datetime - target_datetime).total_seconds() == 840

    lev15_header, aeronet_lev15 = reader(str(LEV15_FILE))
    found_aod, measured_datetime = utils.find_aod(
        lev15_header, aeronet_lev15, 532, target_datetime, allowed_time_gap_hour=0.5
    )
    assert found_aod is not None
    assert measured_datetime is not None
    assert np.round(found_aod, 5) == 0.06621
    assert (measured_datetime - target_datetime).total_seconds() == 783


def test_plotting_with_real_aeronet_files(tmp_path):
    all_header, aeronet_all = reader(str(ALL_FILE))
    lev15_header, aeronet_lev15 = reader(str(LEV15_FILE))

    _, axes_list, figurepath_list = plot.distribution(
        aeronet_all.copy(), ["2020-07-01", "2020-07-02"], figure_dir=tmp_path
    )
    assert isinstance(axes_list, list)
    assert all(Path(path).is_file() for path in figurepath_list)

    all_properties = [
        key for key in aeronet_all.keys() if key.find("AOD_Coincident") != -1
    ]
    _, _, all_figure = plot.aod(
        aeronet_all.copy(),
        all_header,
        all_properties,
        datetime(2020, 7, 1),
        datetime(2020, 7, 3),
        figure_dir=tmp_path,
    )
    assert Path(all_figure).is_file()

    lev15_properties = [
        key
        for key in aeronet_lev15.keys()
        if key.find("AOD_") != -1 and not (aeronet_lev15[key].values == -999).all()
    ]
    _, _, lev15_figure = plot.aod(
        aeronet_lev15.copy(),
        lev15_header,
        lev15_properties,
        datetime(2020, 7, 1),
        datetime(2020, 7, 7),
        figure_dir=tmp_path,
    )
    assert Path(lev15_figure).is_file()


def test_oneill_file_find_aod_uses_adjacent_wavelengths():
    target_datetime = datetime(2020, 7, 1, 8, 0, 15)
    header_oneill, aeronet_oneill = reader(str(ONEILL_LEV15_FILE))

    found_aod, measured_datetime = utils.find_aod(
        header_oneill,
        aeronet_oneill,
        532,
        target_datetime,
        allowed_time_gap_hour=0.5,
    )

    assert found_aod is not None
    assert measured_datetime is not None
    assert np.round(found_aod, 5) == 0.06621
    assert (measured_datetime - target_datetime).total_seconds() == 783
