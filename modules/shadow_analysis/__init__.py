"""
Shadow Analysis Module for Solar PV Installations

This module provides comprehensive shadow analysis capabilities including:
- 3D shadow casting using pybdshadow
- Sun path calculation using pvlib
- Hourly and seasonal shadow analysis
- Shading coefficient calculation per IEC 61724
- 3D visualization with Plotly
- Shadow impact on generation estimation
"""

from .sun_path_calculator import SunPathCalculator
from .shadow_polygon import ShadowPolygonCalculator
from .shading_coefficient import ShadingCoefficientCalculator
from .pybdshadow_integration import PyBDShadowIntegration
from .visualization import ShadowVisualization

__version__ = "1.0.0"

__all__ = [
    "SunPathCalculator",
    "ShadowPolygonCalculator",
    "ShadingCoefficientCalculator",
    "PyBDShadowIntegration",
    "ShadowVisualization",
]
