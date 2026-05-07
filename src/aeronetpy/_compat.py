from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml


def read_yaml(path: str | Path) -> Any:
    """Read a YAML file with the small subset needed by aeronetpy."""
    with Path(path).open("r", encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def parse_datetime(value: datetime | np.datetime64 | pd.Timestamp | str) -> datetime:
    """Convert common datetime-like inputs to a Python ``datetime``."""
    if isinstance(value, datetime):
        return value
    return pd.to_datetime(value).to_pydatetime()


def color_list(number_of_colors: int) -> np.ndarray:
    """Return a deterministic list of RGBA colors for plotting."""
    if number_of_colors <= 0:
        return np.empty((0, 4))
    cmap = plt.get_cmap("tab20" if number_of_colors <= 20 else "viridis")
    if number_of_colors == 1:
        return np.asarray([cmap(0)])
    return np.asarray([cmap(i / (number_of_colors - 1)) for i in range(number_of_colors)])
