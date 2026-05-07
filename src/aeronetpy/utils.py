import pathlib
import re
import numpy as np
import pandas as pd
from datetime import datetime
from scipy import integrate
from scipy.interpolate import interp1d
from loguru import logger

from aeronetpy._compat import parse_datetime, read_yaml

# AERONET SYSTEM INFO
AERONET_INFO_FILE = pathlib.Path(__file__).parent.absolute() / "info.yml"
AERONET_INFO = read_yaml(AERONET_INFO_FILE)


def find_available_aod_wavelengths(header: dict, df: pd.DataFrame) -> list:
    """Find AOD wavelengths available in an AERONET DataFrame.

    Args:
        header: AERONET header dictionary returned by `aeronetpy.reader.reader`.
        df: AERONET DataFrame.

    Returns:
        Sorted list of available AOD wavelengths in nanometres.
    """

    aeronet_data = header["aeronet_data"].replace(" ", "_")
    property2check = AERONET_INFO["aod_string_regex"][aeronet_data]
    available_wavelengths = sorted(
        {
            int(m.group(1))
            for col in df.columns
            for m in [re.search(f"{property2check}", col)]
            if m
        }
    )
    return available_wavelengths


def find_nearest_wavelength(
    header: dict, df: pd.DataFrame, target_wavelength: float
) -> tuple[float, float]:
    """Find the nearest lower and upper available AOD wavelengths.

    Args:
        header: AERONET header dictionary returned by `aeronetpy.reader.reader`.
        df: AERONET DataFrame.
        target_wavelength: Target wavelength in nanometres.

    Returns:
        Tuple `(lower_wavelength, upper_wavelength)` in nanometres. If the
        target is outside the available range, the two closest wavelengths at
        the edge are returned for extrapolation.
    """

    available_wavelengths = find_available_aod_wavelengths(header, df)
    idx_to_be_placed = np.searchsorted(
        available_wavelengths, [target_wavelength], side="left"
    )[0]
    if idx_to_be_placed == 0:  # Extrapolation is required
        bottom_wave = available_wavelengths[0]
        up_wave = available_wavelengths[1]
    elif idx_to_be_placed == len(available_wavelengths):  # Extrapolation is required
        bottom_wave = available_wavelengths[-2]
        up_wave = available_wavelengths[-1]
    else:
        bottom_wave = available_wavelengths[idx_to_be_placed - 1]
        up_wave = available_wavelengths[idx_to_be_placed]
    return bottom_wave, up_wave


def add_interpol_aod(
    header: dict,
    df: pd.DataFrame,
    target_wavelength: int,
    bottom_wavelength: float | None = None,
    up_wavelength: float | None = None,
    allow_search: bool = True,
) -> pd.DataFrame:
    """Add the interpolated AOD at `target_wavelength` to the AERONET dataframe.

    Args:
        header (dict): AERONET header.
        df (pd.DataFrame): AERONET dataframe.
        target_wavelength (int): Target wavelength in nanometres.
        bottom_wavelength (float | None, optional): Lower wavelength for interpolation.
            If None and `allow_search=True`, the nearest lower wavelength available is used.
        up_wavelength (float | None, optional): Upper wavelength for interpolation.
            If None and `allow_search=True`, the nearest larger wavelength available is used.
        allow_search (bool, optional): If True, search the best lower and upper
            wavelengths if the provided ones are not available.

    Returns:
        pd.DataFrame: AERONET dataframe with new interpolated AOD at
        `target_wavelength`.

    Raises:
        ValueError: If interpolation is not possible with the given configuration.
    """
    available_wavelengths = find_available_aod_wavelengths(header, df)

    # ---- Determinación de bottom y up ----
    # Si falta alguna o no están disponibles y se permite buscar, usamos la búsqueda.
    need_search = (
        bottom_wavelength is None
        or up_wavelength is None
        or (bottom_wavelength not in available_wavelengths)
        or (up_wavelength not in available_wavelengths)
    )

    if need_search:
        if not allow_search:
            logger.error(
                "Interpolation not possible since bottom/up wavelengths are not available "
                "and allow_search is False."
            )
            raise ValueError(
                "Interpolation not possible: bottom/up wavelengths not available "
                "and allow_search is False."
            )
        bottom_wavelength, up_wavelength = find_nearest_wavelength(
            header, df, target_wavelength
        )

    # Seguridad extra: comprobamos que ahora sí existen
    if (
        bottom_wavelength not in available_wavelengths
        or up_wavelength not in available_wavelengths
    ):
        logger.error(
            "Interpolation not possible: nearest bottom/up wavelengths not found "
            "in available wavelengths."
        )
        raise ValueError(
            "Interpolation not possible: bottom/up wavelengths not in dataframe."
        )

    # Seguridad extra para el type checker: ya no pueden ser None aquí
    if bottom_wavelength is None or up_wavelength is None:
        # Si llegamos aquí es que algo muy raro ha pasado en la lógica previa
        raise ValueError(
            "Internal error: bottom_wavelength or up_wavelength unresolved"
        )

    # A partir de aquí, estas variables ya son solo float para el type checker
    bottom_wave: float = float(bottom_wavelength)
    up_wave: float = float(up_wavelength)

    # ---- Construcción de los nombres de columnas ----
    aeronet_key = header["aeronet_data"].replace(" ", "_")
    aod_pattern = AERONET_INFO["aod_string_wave"][aeronet_key]

    bottom_property = aod_pattern.replace("&", f"{int(bottom_wave)}")
    up_property = aod_pattern.replace("&", f"{int(up_wave)}")
    target_property = aod_pattern.replace("&", f"{int(target_wavelength)}")

    # ---- Cálculo del exponente de Ångström ----
    bottom_aod = df[bottom_property].to_numpy()
    up_aod = df[up_property].to_numpy()

    angstrom_exponent = -np.log(up_aod / bottom_aod) / np.log(
        up_wave / bottom_wave
    )

    # ---- Elección de referencia (interpolación / extrapolación) ----
    # Por construcción, esta fórmula sirve tanto para interpolar como extrapolar:
    # tau(λ) = tau(λ_ref) * (λ / λ_ref)^(-α)

    if target_wavelength < bottom_wave:
        # Extrapolación por la izquierda
        logger.warning("Extrapolation is used (target_wavelength < bottom_wavelength).")
        ref_aod = bottom_aod
        ref_wavelength = bottom_wave
    elif target_wavelength > up_wave:
        # Extrapolación por la derecha
        logger.warning("Extrapolation is used (target_wavelength > up_wavelength).")
        ref_aod = up_aod
        ref_wavelength = up_wave
    else:
        # Interpolación entre bottom y up (usamos bottom como referencia)
        ref_aod = bottom_aod
        ref_wavelength = bottom_wave

    df[target_property] = ref_aod * (target_wavelength / ref_wavelength) ** (
        -angstrom_exponent
    )

    return df


def add_logAOD(header: dict, df: pd.DataFrame) -> pd.DataFrame:
    """Add natural-logarithm AOD columns for all available AOD wavelengths.

    Args:
        header: AERONET header dictionary returned by `aeronetpy.reader.reader`.
        df: AERONET DataFrame.

    Returns:
        Input DataFrame with `lnAOD{wavelength}` columns, where wavelength is in
        nanometres.
    """

    # Ln applied to AOD
    waves = find_available_aod_wavelengths(header, df)
    for wave_ in waves:
        aod_var = AERONET_INFO["aod_string_wave"][
            header["aeronet_data"].replace(" ", "_")
        ].replace("&", f"{wave_}")

        df["lnAOD%d" % wave_] = np.log(df[aod_var])
    return df


def resample_logradius_distribution(
    distribution: np.ndarray | pd.Series,
    factor: int = 10,
    interpolation_kind: str = "quadratic",
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Resample an AERONET size distribution on a finer logarithmic radius grid.

    Args:
        distribution: Volume size distribution values ordered as the radii in
            `AERONET_INFO["radius"]`.
        factor: Increase the logarithmic-radius resolution by this factor.
        interpolation_kind: Interpolation method passed to
            `scipy.interpolate.interp1d`.

    Returns:
        Tuple containing the resampled distribution, radius in micrometres,
        logarithmic radius, and logarithmic-radius resolution.
    """
    radius = np.asarray(AERONET_INFO["radius"])
    lnr = np.log(radius)
    resol_lnr = np.diff(lnr).mean()
    resample_resol_lnr = resol_lnr / factor
    resample_lnr = np.arange(lnr[0], lnr[-1] + resol_lnr / factor, resol_lnr / factor)
    resample_radius = np.exp(resample_lnr)

    # Increase resolution to improve the fitting
    resample_function = interp1d(
        radius, distribution, kind=interpolation_kind, bounds_error=True
    )
    resample_distribution_scipy = resample_function(resample_radius)
    resample_distribution_numpy = np.interp(
        resample_radius, radius, distribution.astype(float)
    )
    resample_distribution = np.concatenate(
        (
            resample_distribution_scipy[resample_radius < 11.432287],
            resample_distribution_numpy[resample_radius >= 11.432287],
        )
    )
    return resample_distribution, resample_radius, resample_lnr, resample_resol_lnr


def filter_df(df: pd.DataFrame, conditions_dict: dict) -> pd.DataFrame:
    """Filter an AERONET DataFrame by exact-match column conditions.

    Args:
        df: AERONET DataFrame.
        conditions_dict: Mapping from column name to required value.

    Returns:
        Filtered DataFrame containing rows that satisfy all conditions.
    """

    conditions = True * np.ones(len(df.index))
    for key_ in conditions_dict.keys():
        condition_ = df[key_] == conditions_dict[key_]
        conditions = np.logical_and(conditions, condition_)
    df_ = df[conditions]
    return df_


def calculate_fine_mode_fraction(
    aod_fine: np.ndarray | pd.Series,
    aod_total: np.ndarray | pd.Series,
) -> np.ndarray | pd.Series:
    """Calculate fine-mode fraction as fine AOD divided by total AOD.

    Args:
        aod_fine: Fine-mode aerosol optical depth.
        aod_total: Total aerosol optical depth.

    Raises:
        ValueError: If both inputs do not have the same length.

    Returns:
        Fine-mode fraction with the same array-like type semantics as the input
        operation.
    """

    if len(aod_fine) != len(aod_total):
        logger.error("Length of arrays must be the same.")
        raise ValueError

    return aod_fine / aod_total


def distribution_to_total_concentration(
    df: pd.DataFrame,
    concentration_type: str = "number",
    reference_radius_nm: int | None = None,
    integral_towards: str = "positive",
) -> pd.DataFrame:
    """Integrate number or surface concentration over AERONET radius ranges.

    Args:
        df: AERONET inversion DataFrame from a `*.all` file. It must include the
            radius-bin columns listed in `AERONET_INFO["radius"]`.
        concentration_type: Either `"number"` or `"surface"`.
        reference_radius_nm: Threshold radius in nanometres. If `None`, the
            row-wise inflection radius is used.
        integral_towards: `"positive"` integrates above the threshold,
            `"negative"` below it, and `"both"` writes both ranges.

    Returns:
        Input DataFrame with concentration and natural-log concentration columns.

    Raises:
        ValueError: If the DataFrame is empty.
        AttributeError: If `integral_towards` is not one of the accepted values.
    """

    if len(df) == 0:
        logger.error("Dataframe is empty.")
        raise ValueError

    # Initializing variables
    # Radius
    radius = np.asarray(AERONET_INFO["radius"])  # um¡

    # Positive
    if integral_towards == "both":
        do_positive, do_negative = True, True
    elif integral_towards == "positive":
        do_positive, do_negative = True, False
    elif integral_towards == "negative":
        do_positive, do_negative = False, True
    else:
        logger.error("Value of integral_towards not allowed.")
        raise AttributeError

        # Variables to storage concentrations
    conc_up = np.zeros(len(df))
    conc_down = np.zeros(len(df))
    if reference_radius_nm is not None:
        # Convert from nanomter to micrometer
        reference_radius_used_microm = reference_radius_nm / 1000.0
        conc_up_str = (
            f"{concentration_type}_concentration_above_{reference_radius_nm:d}"
        )
        conc_down_str = (
            f"{concentration_type}_concentration_below_{reference_radius_nm:d}"
        )
    else:
        conc_up_str = "COARSE"
        conc_down_str = "FINE"

    # Stablising the concentration_factor (number Vs surface concentration)
    if concentration_type == "number":
        concentration_factor = 1.0
    else:
        concentration_factor = (
            4 * np.pi * radius[radius >= reference_radius_used_microm] ** 2
        )

    # Selection of the VSD
    radius_as_key = [f"{r:.6f}" for r in AERONET_INFO["radius"]]
    dV_dlnr = df[radius_as_key].values

    # Retrieve NSD
    Vradius = (4.0 / 3.0) * np.pi * np.power(radius, 3)  # i-bin volume  um^3
    delta_lnr = np.diff(np.log(radius)).mean()  # resoluticon um
    dN_dlnr_serie = dV_dlnr / Vradius  # NSD #/um^2

    if do_positive:
        for idx in np.arange(len(df)):
            if reference_radius_nm is None:
                inflection_radius = df[
                    "Inflection_Radius_of_Size_Distribution(um)"
                ].iloc[idx]
                reference_radius_used_microm = inflection_radius / 1000.0

            dN_dlnr_ = dN_dlnr_serie[idx, :]

            conc_up[idx] = integrate.simpson(
                dN_dlnr_[radius >= reference_radius_used_microm] * concentration_factor,
                dx=delta_lnr,
            )

        # Save arrays in DATAFRAME
        df[conc_up_str] = conc_up
        df[f"ln_{conc_up_str}"] = np.log(conc_up)

    if do_negative:
        for idx in np.arange(len(df)):
            if reference_radius_nm is None:
                inflection_radius = df[
                    "Inflection_Radius_of_Size_Distribution(um)"
                ].iloc[idx]
                reference_radius_used_microm = inflection_radius / 1000.0

            dN_dlnr_ = dN_dlnr_serie[idx, :]

            conc_down[idx] = integrate.simpson(
                dN_dlnr_[radius < reference_radius_used_microm] * concentration_factor,
                dx=delta_lnr,
            )

        # Save arrays in DATAFRAME
        df[conc_down_str] = conc_down
        df[f"ln_{conc_down_str}"] = np.log(conc_down)
    return df


def find_aod(
    header: dict,
    df: pd.DataFrame,
    target_wavelength: int,
    target_datetime: datetime,
    allowed_time_gap_hour: float = 1,
    allowed_interpolation: bool = True,
) -> tuple[float | None, datetime | None]:
    """Find AOD near a target time and wavelength.

    Args:
        header: AERONET header dictionary returned by `aeronetpy.reader.reader`.
        df: AERONET DataFrame indexed by datetime.
        target_wavelength: Requested AOD wavelength in nanometres. If the
            corresponding column is missing and interpolation is allowed, it is
            estimated from neighbouring AOD wavelengths.
        target_datetime: Requested measurement datetime.
        allowed_time_gap_hour: Maximum allowed absolute time difference in hours
            between `target_datetime` and the nearest row.
        allowed_interpolation: Whether wavelength interpolation/extrapolation is
            allowed when the target AOD column is absent.

    Returns:
        Tuple `(measured_aod, measured_datetime)`.

    Raises:
        RuntimeWarning: If the nearest measurement is farther than
            `allowed_time_gap_hour`, or interpolation is required but disabled.
    """
    # Set default avaiable data flag
    go = False

    # Set result to None by default
    measured_datetime, measured_aod = None, None

    # Finde the nereast datetime    
    nearest_datetime = parse_datetime( df.index[df.index.get_indexer([target_datetime], method="nearest")][0] )
    # Check distance between both
    if target_datetime > nearest_datetime:
        time_gap = target_datetime - nearest_datetime
    else:
        time_gap = nearest_datetime - target_datetime
    time_gap_hour = time_gap.seconds / 60.0 / 60.0

    if time_gap_hour > allowed_time_gap_hour:
        logger.warning(
            "Time gap found to be larger than allowed by the user with `allowed_time_gap_hour`."
        )
        raise RuntimeWarning
    property = AERONET_INFO["aod_string_wave"][
        header["aeronet_data"].replace(" ", "_")
    ].replace("&", f"{target_wavelength}")

    if (
        property not in df.keys() and not allowed_interpolation
    ):  # extrapolation required
        logger.warning(
            "Extra- inter-polation required but not allowed by the user (`allowed_interpolation` is `False`)."
        )
        raise RuntimeWarning

    # Extrapolation allowed
    try:        
        bottom_wave, up_wave = find_nearest_wavelength(header, df, target_wavelength)
        df = add_interpol_aod(header, df, target_wavelength, bottom_wave, up_wave)
        go = True
    except Exception:
        logger.error("Extra- inter-polatization not finished.")
        raise RuntimeError

    if go:
        row = df.iloc[df.index.get_indexer([target_datetime], method="nearest")]
        measured_aod = row[property].values[0]
        measured_datetime = nearest_datetime

    return measured_aod, measured_datetime
