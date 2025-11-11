"""
Tilt Optimizer Module

Optimizes panel tilt angle and azimuth for maximum energy generation.
"""

import numpy as np
from typing import Dict, Optional, Tuple, Callable
from scipy.optimize import minimize_scalar, differential_evolution
import logging

logger = logging.getLogger(__name__)


class TiltOptimizer:
    """
    Optimizer for solar panel tilt and azimuth angles.

    Provides methods to:
    - Calculate optimal tilt angle for maximum annual generation
    - Optimize azimuth angle
    - Perform seasonal tilt optimization
    - Calculate generation gain from optimization
    """

    def __init__(
        self,
        latitude: float,
        longitude: float
    ):
        """
        Initialize tilt optimizer.

        Args:
            latitude: Site latitude (degrees)
            longitude: Site longitude (degrees)
        """
        self.latitude = latitude
        self.longitude = longitude

    def calculate_optimal_tilt_simple(
        self,
        optimization_goal: str = 'annual'
    ) -> float:
        """
        Calculate optimal tilt angle using simple rule of thumb.

        Args:
            optimization_goal: 'annual', 'summer', or 'winter'

        Returns:
            Optimal tilt angle (degrees)
        """
        abs_latitude = abs(self.latitude)

        if optimization_goal == 'annual':
            # Annual optimization: tilt ≈ latitude
            optimal_tilt = abs_latitude
        elif optimization_goal == 'summer':
            # Summer optimization: tilt ≈ latitude - 15°
            optimal_tilt = max(abs_latitude - 15, 0)
        elif optimization_goal == 'winter':
            # Winter optimization: tilt ≈ latitude + 15°
            optimal_tilt = min(abs_latitude + 15, 90)
        else:
            logger.warning(f"Unknown optimization goal: {optimization_goal}, using annual")
            optimal_tilt = abs_latitude

        return round(optimal_tilt, 1)

    def calculate_optimal_azimuth(
        self,
        hemisphere: Optional[str] = None
    ) -> float:
        """
        Calculate optimal azimuth angle.

        Args:
            hemisphere: 'north' or 'south', auto-detected if None

        Returns:
            Optimal azimuth angle (degrees, 0=North, 90=East, 180=South, 270=West)
        """
        if hemisphere is None:
            hemisphere = 'north' if self.latitude >= 0 else 'south'

        if hemisphere == 'north':
            # Northern hemisphere: face south
            optimal_azimuth = 180
        else:
            # Southern hemisphere: face north
            optimal_azimuth = 0

        return optimal_azimuth

    def optimize_tilt_with_simulation(
        self,
        generation_function: Callable[[float, float], float],
        tilt_range: Tuple[float, float] = (0, 90),
        azimuth_range: Optional[Tuple[float, float]] = None,
        fixed_azimuth: Optional[float] = None
    ) -> Dict[str, float]:
        """
        Optimize tilt (and optionally azimuth) using generation simulation.

        Args:
            generation_function: Function that takes (tilt, azimuth) and returns annual generation
            tilt_range: Range of tilt angles to search (degrees)
            azimuth_range: Range of azimuth angles to search (degrees), if optimizing
            fixed_azimuth: Fixed azimuth if not optimizing, uses optimal if None

        Returns:
            Dictionary with optimal angles and generation
        """
        if fixed_azimuth is None:
            fixed_azimuth = self.calculate_optimal_azimuth()

        if azimuth_range is not None:
            # Optimize both tilt and azimuth
            def objective(params):
                tilt, azimuth = params
                return -generation_function(tilt, azimuth)  # Negative for maximization

            bounds = [tilt_range, azimuth_range]

            result = differential_evolution(
                objective,
                bounds=bounds,
                maxiter=100,
                seed=42
            )

            optimal_tilt = result.x[0]
            optimal_azimuth = result.x[1]
            max_generation = -result.fun

        else:
            # Optimize tilt only
            def objective(tilt):
                return -generation_function(tilt, fixed_azimuth)  # Negative for maximization

            result = minimize_scalar(
                objective,
                bounds=tilt_range,
                method='bounded'
            )

            optimal_tilt = result.x
            optimal_azimuth = fixed_azimuth
            max_generation = -result.fun

        return {
            'optimal_tilt': round(optimal_tilt, 1),
            'optimal_azimuth': round(optimal_azimuth, 1),
            'max_generation_kwh': max_generation,
            'optimization_successful': result.success if hasattr(result, 'success') else True
        }

    def calculate_tilt_sensitivity(
        self,
        generation_function: Callable[[float, float], float],
        base_tilt: float,
        azimuth: float,
        delta_degrees: float = 5
    ) -> Dict[str, float]:
        """
        Calculate sensitivity of generation to tilt angle changes.

        Args:
            generation_function: Function that takes (tilt, azimuth) and returns generation
            base_tilt: Base tilt angle (degrees)
            azimuth: Azimuth angle (degrees)
            delta_degrees: Tilt change for sensitivity calculation

        Returns:
            Dictionary with sensitivity metrics
        """
        base_generation = generation_function(base_tilt, azimuth)

        # Calculate generation at +/- delta
        plus_generation = generation_function(base_tilt + delta_degrees, azimuth)
        minus_generation = generation_function(base_tilt - delta_degrees, azimuth)

        # Sensitivity: % change in generation per degree change in tilt
        plus_sensitivity = (plus_generation - base_generation) / base_generation / delta_degrees * 100
        minus_sensitivity = (base_generation - minus_generation) / base_generation / delta_degrees * 100

        avg_sensitivity = (plus_sensitivity + minus_sensitivity) / 2

        return {
            'base_generation_kwh': base_generation,
            'sensitivity_pct_per_degree': round(avg_sensitivity, 3),
            'generation_at_plus_delta': plus_generation,
            'generation_at_minus_delta': minus_generation,
            'is_near_optimal': abs(plus_sensitivity) < 0.1 and abs(minus_sensitivity) < 0.1
        }

    def calculate_seasonal_tilt_schedule(
        self,
        generation_function: Optional[Callable[[float, float, int], float]] = None,
        azimuth: Optional[float] = None
    ) -> Dict[str, Dict[str, float]]:
        """
        Calculate optimal tilt angles for each season.

        Args:
            generation_function: Function(tilt, azimuth, month) -> generation for that month
            azimuth: Fixed azimuth, uses optimal if None

        Returns:
            Dictionary with seasonal tilt recommendations
        """
        if azimuth is None:
            azimuth = self.calculate_optimal_azimuth()

        # Define seasons (Northern hemisphere convention)
        seasons = {
            'winter': [12, 1, 2],  # Dec, Jan, Feb
            'spring': [3, 4, 5],   # Mar, Apr, May
            'summer': [6, 7, 8],   # Jun, Jul, Aug
            'fall': [9, 10, 11]    # Sep, Oct, Nov
        }

        # If no generation function provided, use simple rules
        if generation_function is None:
            return {
                'winter': {
                    'optimal_tilt': self.calculate_optimal_tilt_simple('winter'),
                    'months': seasons['winter']
                },
                'spring': {
                    'optimal_tilt': self.calculate_optimal_tilt_simple('annual'),
                    'months': seasons['spring']
                },
                'summer': {
                    'optimal_tilt': self.calculate_optimal_tilt_simple('summer'),
                    'months': seasons['summer']
                },
                'fall': {
                    'optimal_tilt': self.calculate_optimal_tilt_simple('annual'),
                    'months': seasons['fall']
                }
            }

        # Otherwise, optimize for each season
        result = {}
        for season, months in seasons.items():
            def seasonal_objective(tilt):
                total = sum(generation_function(tilt, azimuth, month) for month in months)
                return -total  # Negative for maximization

            opt_result = minimize_scalar(
                seasonal_objective,
                bounds=(0, 90),
                method='bounded'
            )

            result[season] = {
                'optimal_tilt': round(opt_result.x, 1),
                'months': months,
                'seasonal_generation_kwh': -opt_result.fun
            }

        return result

    def calculate_tracker_benefit(
        self,
        fixed_generation_kwh: float,
        latitude: float,
        tracker_type: str = 'single_axis'
    ) -> Dict[str, float]:
        """
        Estimate generation benefit from tracking systems.

        Args:
            fixed_generation_kwh: Annual generation with fixed tilt
            latitude: Site latitude (degrees)
            tracker_type: 'single_axis' or 'dual_axis'

        Returns:
            Dictionary with tracker benefits
        """
        abs_latitude = abs(latitude)

        if tracker_type == 'single_axis':
            # Single-axis tracking: 15-25% gain depending on latitude
            # Higher latitudes see less benefit
            if abs_latitude < 30:
                gain_factor = 0.25  # 25% gain
            elif abs_latitude < 45:
                gain_factor = 0.20  # 20% gain
            else:
                gain_factor = 0.15  # 15% gain

        elif tracker_type == 'dual_axis':
            # Dual-axis tracking: 25-35% gain
            if abs_latitude < 30:
                gain_factor = 0.35  # 35% gain
            elif abs_latitude < 45:
                gain_factor = 0.30  # 30% gain
            else:
                gain_factor = 0.25  # 25% gain

        else:
            logger.warning(f"Unknown tracker type: {tracker_type}")
            gain_factor = 0.0

        tracked_generation = fixed_generation_kwh * (1 + gain_factor)
        additional_generation = tracked_generation - fixed_generation_kwh

        return {
            'tracker_type': tracker_type,
            'fixed_generation_kwh': fixed_generation_kwh,
            'tracked_generation_kwh': tracked_generation,
            'additional_generation_kwh': additional_generation,
            'gain_factor': gain_factor,
            'gain_percentage': gain_factor * 100
        }

    def recommend_tilt_for_constraints(
        self,
        min_tilt: float = 0,
        max_tilt: float = 90,
        roof_pitch: Optional[float] = None,
        optimization_goal: str = 'annual'
    ) -> Dict[str, float]:
        """
        Recommend tilt angle considering physical constraints.

        Args:
            min_tilt: Minimum allowable tilt (degrees)
            max_tilt: Maximum allowable tilt (degrees)
            roof_pitch: Existing roof pitch (degrees), if applicable
            optimization_goal: 'annual', 'summer', or 'winter'

        Returns:
            Dictionary with recommended tilt and rationale
        """
        # Calculate theoretical optimal
        optimal_tilt = self.calculate_optimal_tilt_simple(optimization_goal)

        # If roof-mounted and pitch provided
        if roof_pitch is not None:
            recommended_tilt = roof_pitch
            rationale = f"Using roof pitch of {roof_pitch}° (flush mount)"
            deviation = abs(optimal_tilt - roof_pitch)

            if deviation > 20:
                rationale += f". Note: Optimal would be {optimal_tilt}° (deviation: {deviation:.1f}°)"

        # Otherwise, apply constraints
        else:
            if optimal_tilt < min_tilt:
                recommended_tilt = min_tilt
                rationale = f"Constrained to minimum tilt of {min_tilt}° (optimal: {optimal_tilt}°)"
            elif optimal_tilt > max_tilt:
                recommended_tilt = max_tilt
                rationale = f"Constrained to maximum tilt of {max_tilt}° (optimal: {optimal_tilt}°)"
            else:
                recommended_tilt = optimal_tilt
                rationale = f"Optimal tilt angle for {optimization_goal} generation"

        # Estimate generation loss from deviation
        generation_loss_pct = self._estimate_generation_loss_from_tilt_deviation(
            optimal_tilt, recommended_tilt
        )

        return {
            'recommended_tilt': round(recommended_tilt, 1),
            'optimal_tilt': round(optimal_tilt, 1),
            'deviation_degrees': round(abs(recommended_tilt - optimal_tilt), 1),
            'estimated_generation_loss_pct': round(generation_loss_pct, 2),
            'rationale': rationale
        }

    @staticmethod
    def _estimate_generation_loss_from_tilt_deviation(
        optimal_tilt: float,
        actual_tilt: float
    ) -> float:
        """
        Estimate percentage generation loss from tilt deviation.

        Uses empirical approximation: ~0.1% loss per degree deviation
        for deviations up to 20°, then increasing.

        Args:
            optimal_tilt: Optimal tilt angle (degrees)
            actual_tilt: Actual tilt angle (degrees)

        Returns:
            Estimated generation loss (%)
        """
        deviation = abs(actual_tilt - optimal_tilt)

        if deviation <= 20:
            loss_pct = deviation * 0.1
        else:
            # Losses accelerate beyond 20° deviation
            loss_pct = 2.0 + (deviation - 20) * 0.2

        return min(loss_pct, 30)  # Cap at 30% loss

    def calculate_azimuth_tolerance(
        self,
        generation_function: Callable[[float, float], float],
        optimal_tilt: float,
        optimal_azimuth: float,
        tolerance_threshold_pct: float = 1.0
    ) -> Tuple[float, float]:
        """
        Calculate acceptable azimuth range for given generation loss threshold.

        Args:
            generation_function: Function(tilt, azimuth) -> generation
            optimal_tilt: Optimal tilt angle (degrees)
            optimal_azimuth: Optimal azimuth angle (degrees)
            tolerance_threshold_pct: Acceptable generation loss (%)

        Returns:
            Tuple of (min_azimuth, max_azimuth) within tolerance
        """
        optimal_generation = generation_function(optimal_tilt, optimal_azimuth)
        min_acceptable = optimal_generation * (1 - tolerance_threshold_pct / 100)

        # Search for azimuth range
        azimuth_range = []

        for delta in range(0, 91, 5):
            for sign in [-1, 1]:
                test_azimuth = optimal_azimuth + sign * delta
                test_generation = generation_function(optimal_tilt, test_azimuth)

                if test_generation >= min_acceptable:
                    azimuth_range.append(test_azimuth)

        if azimuth_range:
            return min(azimuth_range), max(azimuth_range)
        else:
            return optimal_azimuth, optimal_azimuth
