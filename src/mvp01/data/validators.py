"""Dataset validation helpers."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt


def require_same_shape(*arrays: npt.NDArray[np.generic]) -> None:
    """Validate all arrays share one shape."""

    shapes = {array.shape for array in arrays}
    if len(shapes) != 1:
        raise ValueError("All arrays must share the same shape.")
