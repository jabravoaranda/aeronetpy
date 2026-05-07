import pandas as pd

from aeronetpy import typing


def test_typing_functions_add_expected_columns():
    df = pd.DataFrame(
        {
            "AOD_Extinction-Fine[440nm]": [0.2, 0.5, 0.8],
            "AOD_Extinction-Total[440nm]": [1.0, 1.0, 1.0],
            "Single_Scattering_Albedo[440nm]": [0.94, 0.90, 0.96],
            "Angstrom_Exponent_440-870nm_from_Coincident_Input_AOD": [0.1, 0.4, 1.0],
            "Depolarization_Ratio[1020nm]": [0.01, 0.10, 0.40],
            "Single_Scattering_Albedo[1020nm]": [0.96, 0.91, 0.84],
        }
    )

    df = typing.lee_typing(df)
    df = typing.angstrom_exponent_typing(df)
    df = typing.shin_typing(df)

    assert df["lee_typing"].tolist() == ["DUST", "MIXTURE", "NA"]
    assert df["angstrong_typing"].tolist() == ["COARSE", "BIMODAL", "FINE"]
    assert set(df["shin_typing"]) <= {"PA", "PDM", "DDM", "PD", "Unclassified"}
