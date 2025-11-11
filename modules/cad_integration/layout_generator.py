"""Automatic layout generator for solar arrays."""

import numpy as np
from typing import Dict, Any, List, Tuple


class LayoutGenerator:
    """Generate solar array layouts."""

    def __init__(
        self,
        site_length_m: float,
        site_width_m: float,
        module_length_m: float = 2.0,
        module_width_m: float = 1.0
    ):
        """Initialize layout generator."""
        self.site_length = site_length_m
        self.site_width = site_width_m
        self.module_length = module_length_m
        self.module_width = module_width_m

    def generate_rows(
        self,
        tilt: float = 20,
        gcr: float = 0.4,
        modules_per_string: int = 20
    ) -> Dict[str, Any]:
        """Generate row layout."""
        # Calculate row spacing
        module_height = self.module_length * np.sin(np.radians(tilt))
        row_spacing = self.module_length / gcr

        # Number of rows
        num_rows = int(self.site_width / row_spacing)

        # Modules per row
        modules_per_row = int(self.site_length / self.module_width)

        # Total capacity
        total_modules = num_rows * modules_per_row

        return {
            'num_rows': num_rows,
            'modules_per_row': modules_per_row,
            'total_modules': total_modules,
            'row_spacing': row_spacing,
            'gcr': gcr
        }
