from pathlib import Path

import pandas as pd

from aeronetpy.reader import header, reader


def write_sample_aod_file(path: Path) -> None:
    path.write_text(
        "\n".join(
            [
                "AERONET Version 3",
                "Granada",
                "AERONET Version 3: AOD Level 1.5",
                "Contact information",
                "PI=Jane_Doe; PI Email=jane@example.org Institution",
                "Additional header",
                "Date(dd:mm:yyyy),Time(hh:mm:ss),Day_of_Year,AOD_440nm,AOD_675nm,Empty",
                "01:07:2020,08:00:00,183,0.10,0.05,-999",
                "01:07:2020,08:15:00,183,0.20,0.10,-999",
            ]
        ),
        encoding="utf-8",
    )


def test_header_parses_aeronet_metadata(tmp_path):
    sample_file = tmp_path / "sample.lev15"
    write_sample_aod_file(sample_file)

    parsed = header(str(sample_file))

    assert parsed == {
        "aeronet_version": "AERONET Version 3",
        "aeronet_station": "Granada",
        "aeronet_data": "AOD Level 1.5",
        "PI_name": "Jane Doe",
        "PI_email": "jane@example.org",
    }


def test_reader_parses_data_and_drops_empty_columns(tmp_path):
    sample_file = tmp_path / "sample.lev15"
    write_sample_aod_file(sample_file)

    parsed_header, df = reader(str(sample_file))

    assert parsed_header["aeronet_data"] == "AOD Level 1.5"
    assert isinstance(df, pd.DataFrame)
    assert list(df.columns) == ["AOD_440nm", "AOD_675nm"]
    assert len(df) == 2
    assert df.index[0] == pd.Timestamp("2020-07-01 08:00:00")
