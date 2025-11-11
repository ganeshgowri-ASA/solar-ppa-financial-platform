"""
Area calculator for site survey module.

This module provides functionality for:
- Area calculations in multiple units
- Unit conversions
- Area formatting and display
- Aggregate calculations for multiple sites
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from loguru import logger
from shapely.geometry import Polygon

from core.constants import AREA_UNITS, CONVERSION_FACTORS, UNIT_DISPLAY_NAMES
from core.utils import convert_area, format_area
from modules.site_survey.boundary_tools import BoundaryTools


@dataclass
class AreaMeasurement:
    """Data class for area measurements."""

    area_sqm: float
    unit: str = "sqm"

    @property
    def area_in_unit(self) -> float:
        """Get area in the specified unit."""
        return convert_area(self.area_sqm, self.unit)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "area_sqm": self.area_sqm,
            "area_value": self.area_in_unit,
            "unit": self.unit,
            "formatted": format_area(self.area_sqm, self.unit),
        }

    def format(self, decimals: int = 2) -> str:
        """Format area with unit label."""
        return format_area(self.area_sqm, self.unit, decimals)


class AreaCalculator:
    """
    Calculator for area measurements and conversions.
    
    Provides methods to:
    - Calculate polygon areas
    - Convert between units
    - Format area values
    - Calculate aggregate statistics
    """

    def __init__(self, default_unit: str = "sqm"):
        """
        Initialize area calculator.

        Args:
            default_unit: Default unit for area calculations
        
        Raises:
            ValueError: If default unit is not supported
        """
        if default_unit not in AREA_UNITS:
            raise ValueError(f"Unsupported unit: {default_unit}")
        
        self.default_unit = default_unit
        logger.info(f"AreaCalculator initialized with unit: {default_unit}")

    def calculate_polygon_area(
        self, geometry: Polygon, unit: Optional[str] = None
    ) -> AreaMeasurement:
        """
        Calculate area of a polygon.

        Args:
            geometry: Shapely Polygon geometry
            unit: Unit for result (uses default if None)

        Returns:
            AreaMeasurement object
        """
        if unit is None:
            unit = self.default_unit

        area_sqm = BoundaryTools.calculate_area(geometry)
        return AreaMeasurement(area_sqm=area_sqm, unit=unit)

    def calculate_from_coordinates(
        self, coordinates: List[List[float]], unit: Optional[str] = None
    ) -> Optional[AreaMeasurement]:
        """
        Calculate area from coordinate list.

        Args:
            coordinates: List of [longitude, latitude] pairs
            unit: Unit for result (uses default if None)

        Returns:
            AreaMeasurement object or None if invalid
        """
        try:
            polygon = Polygon(coordinates)
            if not polygon.is_valid:
                logger.error("Invalid polygon geometry")
                return None

            return self.calculate_polygon_area(polygon, unit)

        except Exception as e:
            logger.error(f"Error calculating area from coordinates: {e}")
            return None

    def convert_unit(
        self, area_sqm: float, from_unit: str, to_unit: str
    ) -> float:
        """
        Convert area from one unit to another.

        Args:
            area_sqm: Area value in square meters
            from_unit: Source unit
            to_unit: Target unit

        Returns:
            Converted area value
        """
        try:
            # First convert from source unit to sqm if needed
            if from_unit != "sqm":
                area_sqm = area_sqm * CONVERSION_FACTORS[from_unit]

            # Then convert from sqm to target unit
            return convert_area(area_sqm, to_unit)

        except Exception as e:
            logger.error(f"Error converting units: {e}")
            return 0.0

    def format_measurement(
        self, area_sqm: float, unit: Optional[str] = None, decimals: int = 2
    ) -> str:
        """
        Format an area measurement with unit label.

        Args:
            area_sqm: Area in square meters
            unit: Display unit (uses default if None)
            decimals: Number of decimal places

        Returns:
            Formatted area string
        """
        if unit is None:
            unit = self.default_unit

        return format_area(area_sqm, unit, decimals)

    def calculate_all_units(self, area_sqm: float) -> Dict[str, Dict]:
        """
        Calculate area in all supported units.

        Args:
            area_sqm: Area in square meters

        Returns:
            Dictionary mapping units to values and formatted strings
        """
        results = {}
        
        for unit in AREA_UNITS:
            try:
                converted = convert_area(area_sqm, unit)
                results[unit] = {
                    "value": converted,
                    "formatted": format_area(area_sqm, unit),
                    "unit_name": UNIT_DISPLAY_NAMES.get(unit, unit),
                }
            except Exception as e:
                logger.error(f"Error converting to unit {unit}: {e}")
                results[unit] = {
                    "value": 0.0,
                    "formatted": "N/A",
                    "unit_name": unit,
                }

        return results

    def calculate_total_area(
        self, polygons: List[Polygon], unit: Optional[str] = None
    ) -> AreaMeasurement:
        """
        Calculate total area of multiple polygons.

        Args:
            polygons: List of Shapely Polygon geometries
            unit: Unit for result (uses default if None)

        Returns:
            AreaMeasurement object with total area
        """
        if unit is None:
            unit = self.default_unit

        total_area_sqm = sum(
            BoundaryTools.calculate_area(polygon) for polygon in polygons
        )

        return AreaMeasurement(area_sqm=total_area_sqm, unit=unit)

    def calculate_area_statistics(
        self, polygons: List[Polygon], unit: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Calculate area statistics for multiple polygons.

        Args:
            polygons: List of Shapely Polygon geometries
            unit: Unit for results (uses default if None)

        Returns:
            Dictionary with statistics (total, mean, min, max)
        """
        if unit is None:
            unit = self.default_unit

        if not polygons:
            return {
                "total": 0.0,
                "mean": 0.0,
                "min": 0.0,
                "max": 0.0,
                "count": 0,
            }

        areas_sqm = [BoundaryTools.calculate_area(p) for p in polygons]
        
        total = sum(areas_sqm)
        mean = total / len(areas_sqm)
        min_area = min(areas_sqm)
        max_area = max(areas_sqm)

        return {
            "total": convert_area(total, unit),
            "mean": convert_area(mean, unit),
            "min": convert_area(min_area, unit),
            "max": convert_area(max_area, unit),
            "count": len(areas_sqm),
            "unit": unit,
        }

    def calculate_setback_area_loss(
        self,
        original_polygon: Polygon,
        setback_polygon: Polygon,
        unit: Optional[str] = None,
    ) -> Dict[str, any]:
        """
        Calculate area loss due to setback.

        Args:
            original_polygon: Original site polygon
            setback_polygon: Polygon after setback applied
            unit: Unit for results (uses default if None)

        Returns:
            Dictionary with original, setback, lost area, and percentage
        """
        if unit is None:
            unit = self.default_unit

        original_area_sqm = BoundaryTools.calculate_area(original_polygon)
        setback_area_sqm = BoundaryTools.calculate_area(setback_polygon)
        lost_area_sqm = original_area_sqm - setback_area_sqm
        
        percentage_loss = (
            (lost_area_sqm / original_area_sqm * 100) if original_area_sqm > 0 else 0
        )

        return {
            "original_area": convert_area(original_area_sqm, unit),
            "setback_area": convert_area(setback_area_sqm, unit),
            "lost_area": convert_area(lost_area_sqm, unit),
            "percentage_loss": percentage_loss,
            "unit": unit,
            "original_area_sqm": original_area_sqm,
            "setback_area_sqm": setback_area_sqm,
        }

    def calculate_sector_distribution(
        self, sectors: List[Polygon], unit: Optional[str] = None
    ) -> List[Dict]:
        """
        Calculate area distribution across sectors.

        Args:
            sectors: List of sector polygons
            unit: Unit for results (uses default if None)

        Returns:
            List of dictionaries with sector information
        """
        if unit is None:
            unit = self.default_unit

        total_area_sqm = sum(BoundaryTools.calculate_area(s) for s in sectors)
        
        results = []
        for i, sector in enumerate(sectors):
            area_sqm = BoundaryTools.calculate_area(sector)
            percentage = (area_sqm / total_area_sqm * 100) if total_area_sqm > 0 else 0
            
            results.append({
                "sector_index": i,
                "area": convert_area(area_sqm, unit),
                "area_sqm": area_sqm,
                "percentage": percentage,
                "unit": unit,
            })

        return results

    @staticmethod
    def get_supported_units() -> List[str]:
        """
        Get list of supported area units.

        Returns:
            List of unit codes
        """
        return AREA_UNITS.copy()

    @staticmethod
    def get_unit_display_name(unit: str) -> str:
        """
        Get display name for a unit.

        Args:
            unit: Unit code

        Returns:
            Display name
        """
        return UNIT_DISPLAY_NAMES.get(unit, unit)

    @staticmethod
    def get_conversion_factor(unit: str) -> float:
        """
        Get conversion factor from square meters for a unit.

        Args:
            unit: Unit code

        Returns:
            Conversion factor
        """
        return CONVERSION_FACTORS.get(unit, 1.0)

    def compare_areas(
        self, area1_sqm: float, area2_sqm: float, unit: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Compare two areas.

        Args:
            area1_sqm: First area in square meters
            area2_sqm: Second area in square meters
            unit: Unit for display (uses default if None)

        Returns:
            Dictionary with comparison results
        """
        if unit is None:
            unit = self.default_unit

        difference_sqm = abs(area1_sqm - area2_sqm)
        ratio = area1_sqm / area2_sqm if area2_sqm > 0 else 0
        
        percentage_diff = (
            (difference_sqm / area2_sqm * 100) if area2_sqm > 0 else 0
        )

        return {
            "area1": convert_area(area1_sqm, unit),
            "area2": convert_area(area2_sqm, unit),
            "difference": convert_area(difference_sqm, unit),
            "ratio": ratio,
            "percentage_difference": percentage_diff,
            "unit": unit,
            "larger": "area1" if area1_sqm > area2_sqm else "area2",
        }
