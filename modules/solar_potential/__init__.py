"""
Solar Potential Analysis Module

This module provides comprehensive solar potential analysis including:
- Google Solar API integration
- PVLIB-based irradiance and solar position modeling
- Annual solar irradiation calculation
- Peak sun hours (PSH) calculation
- Optimal tilt angle calculation
- Generation estimation with detailed loss modeling
- 25-year degradation modeling
- 8760-hour generation profiles
"""

from .google_solar_api import GoogleSolarAPI
from .irradiation_calculator import IrradiationCalculator
from .generation_estimator import GenerationEstimator
from .pvlib_integration import PVLibIntegration
from .tilt_optimizer import TiltOptimizer
from .degradation_model import DegradationModel

__version__ = "1.0.0"
__all__ = [
    "GoogleSolarAPI",
    "IrradiationCalculator",
    "GenerationEstimator",
    "PVLibIntegration",
    "TiltOptimizer",
    "DegradationModel",
]
