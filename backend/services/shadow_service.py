"""Shadow analysis service for solar panel shading calculations."""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json

from pysolar.solar import get_altitude, get_azimuth
import pvlib
from pvlib import solarposition, irradiance

from backend.models.shadow_analysis import ShadowAnalysis
from backend.models.project import Project
from backend.config.settings import get_settings

settings = get_settings()


class ShadowAnalysisService:
    """Service for shadow analysis and shading loss calculations."""

    def __init__(self):
        """Initialize shadow analysis service."""
        self.settings = settings

    def perform_shadow_analysis(
        self,
        project: Project,
        analysis_params: Dict
    ) -> ShadowAnalysis:
        """
        Perform comprehensive shadow analysis.

        Args:
            project: Project instance
            analysis_params: Analysis parameters

        Returns:
            ShadowAnalysis instance
        """
        # Get location and panel parameters
        latitude = analysis_params.get("latitude", project.latitude)
        longitude = analysis_params.get("longitude", project.longitude)
        panel_tilt = analysis_params.get("panel_tilt", project.tilt_angle or 25)
        panel_azimuth = analysis_params.get("panel_azimuth", project.azimuth_angle or 180)

        # Get obstruction data
        obstructions = analysis_params.get("obstructions", [])

        # Perform annual shadow analysis
        annual_analysis = self.calculate_annual_shading(
            latitude, longitude, panel_tilt, panel_azimuth, obstructions
        )

        # Calculate monthly shading losses
        monthly_losses = self.calculate_monthly_shading_losses(
            latitude, longitude, panel_tilt, panel_azimuth, obstructions
        )

        # Generate shading recommendations
        recommendations = self.generate_shading_recommendations(
            annual_analysis, monthly_losses, obstructions
        )

        # Create shadow analysis record
        shadow_analysis = ShadowAnalysis(
            project_id=project.id,
            analysis_date=datetime.now().date(),
            analysis_type=analysis_params.get("analysis_type", "annual"),
            resolution=analysis_params.get("resolution", settings.shadow_analysis_resolution),
            time_step_minutes=analysis_params.get("time_step_minutes", settings.shadow_time_step_minutes),

            # Location
            latitude=latitude,
            longitude=longitude,
            elevation=project.elevation,
            timezone=project.timezone or settings.default_timezone,

            # Panel Configuration
            panel_tilt=panel_tilt,
            panel_azimuth=panel_azimuth,
            panel_height=analysis_params.get("panel_height", 1.5),
            panel_width=analysis_params.get("panel_width", 1.0),
            panel_length=analysis_params.get("panel_length", 2.0),
            num_panels=project.num_panels,

            # Obstruction Data
            obstructions=obstructions,
            trees=analysis_params.get("trees", []),
            buildings=analysis_params.get("buildings", []),

            # Results
            total_shading_loss=annual_analysis["total_shading_loss"],
            monthly_shading_losses=monthly_losses,
            annual_energy_loss_percentage=annual_analysis["energy_loss_percentage"],

            # Shading Patterns
            morning_shading=annual_analysis.get("morning_shading", 0),
            afternoon_shading=annual_analysis.get("afternoon_shading", 0),
            winter_shading=annual_analysis.get("winter_shading", 0),
            summer_shading=annual_analysis.get("summer_shading", 0),

            # Recommendations
            recommended_panel_adjustment=recommendations.get("panel_adjustment"),
            obstruction_removal_suggestions=recommendations.get("obstruction_removal"),
            estimated_improvement=recommendations.get("estimated_improvement", 0),
        )

        return shadow_analysis

    def calculate_sun_position(
        self,
        latitude: float,
        longitude: float,
        timestamp: datetime,
        timezone: str = "UTC"
    ) -> Dict[str, float]:
        """
        Calculate sun position for given location and time.

        Args:
            latitude: Location latitude
            longitude: Location longitude
            timestamp: DateTime for calculation
            timezone: Timezone string

        Returns:
            Dictionary with sun altitude and azimuth
        """
        try:
            altitude = get_altitude(latitude, longitude, timestamp)
            azimuth = get_azimuth(latitude, longitude, timestamp)

            return {
                "altitude": altitude,
                "azimuth": azimuth,
                "timestamp": timestamp.isoformat()
            }
        except Exception as e:
            # Fallback calculation using pvlib
            times = pvlib.solarposition.times_from_location(
                latitude, longitude, timezone, timestamp, timestamp
            )
            solar_position = pvlib.solarposition.get_solarposition(
                times, latitude, longitude
            )

            return {
                "altitude": float(solar_position['elevation'].iloc[0]),
                "azimuth": float(solar_position['azimuth'].iloc[0]),
                "timestamp": timestamp.isoformat()
            }

    def calculate_annual_shading(
        self,
        latitude: float,
        longitude: float,
        panel_tilt: float,
        panel_azimuth: float,
        obstructions: List[Dict]
    ) -> Dict:
        """
        Calculate annual shading losses.

        Args:
            latitude: Site latitude
            longitude: Site longitude
            panel_tilt: Panel tilt angle
            panel_azimuth: Panel azimuth angle
            obstructions: List of obstruction dictionaries

        Returns:
            Dictionary with annual shading analysis
        """
        # Simulate shading analysis
        # In production, this would use detailed 3D modeling and ray tracing

        total_shading_loss = 0.0
        morning_shading = 0.0
        afternoon_shading = 0.0
        winter_shading = 0.0
        summer_shading = 0.0

        # Calculate based on obstructions
        for obstruction in obstructions:
            # Simplified shading calculation
            height = obstruction.get("height", 0)
            distance = obstruction.get("distance", 100)  # meters
            direction = obstruction.get("direction", "south")

            # Height-to-distance ratio affects shading
            if height > 0 and distance > 0:
                shading_factor = min(height / distance, 1.0) * 100  # percentage

                # Direction-based shading
                if direction in ["east", "northeast", "southeast"]:
                    morning_shading += shading_factor * 0.3
                elif direction in ["west", "northwest", "southwest"]:
                    afternoon_shading += shading_factor * 0.3
                elif direction in ["north", "northeast", "northwest"]:
                    winter_shading += shading_factor * 0.4

                total_shading_loss += shading_factor * 0.2

        # Cap values at reasonable maximums
        total_shading_loss = min(total_shading_loss, 30)
        morning_shading = min(morning_shading, 50)
        afternoon_shading = min(afternoon_shading, 50)
        winter_shading = min(winter_shading, 40)
        summer_shading = min(summer_shading, 20)

        return {
            "total_shading_loss": total_shading_loss,
            "energy_loss_percentage": total_shading_loss * 0.8,  # Shading impacts energy more
            "morning_shading": morning_shading,
            "afternoon_shading": afternoon_shading,
            "winter_shading": winter_shading,
            "summer_shading": summer_shading,
        }

    def calculate_monthly_shading_losses(
        self,
        latitude: float,
        longitude: float,
        panel_tilt: float,
        panel_azimuth: float,
        obstructions: List[Dict]
    ) -> Dict[str, float]:
        """
        Calculate monthly shading losses.

        Args:
            latitude: Site latitude
            longitude: Site longitude
            panel_tilt: Panel tilt angle
            panel_azimuth: Panel azimuth angle
            obstructions: List of obstructions

        Returns:
            Dictionary with monthly shading losses
        """
        monthly_losses = {}
        months = [
            "january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november", "december"
        ]

        # Base shading loss
        base_loss = sum(o.get("height", 0) / max(o.get("distance", 100), 1) for o in obstructions)
        base_loss = min(base_loss * 10, 30)  # Cap at 30%

        for i, month in enumerate(months):
            # Seasonal variation
            # Winter months (Nov-Feb in Northern Hemisphere) have more shading
            # Summer months (May-Aug) have less shading
            if latitude > 0:  # Northern Hemisphere
                if i in [10, 11, 0, 1]:  # Winter
                    monthly_losses[month] = base_loss * 1.4
                elif i in [4, 5, 6, 7]:  # Summer
                    monthly_losses[month] = base_loss * 0.7
                else:  # Spring/Fall
                    monthly_losses[month] = base_loss
            else:  # Southern Hemisphere (reversed)
                if i in [4, 5, 6, 7]:  # Winter
                    monthly_losses[month] = base_loss * 1.4
                elif i in [10, 11, 0, 1]:  # Summer
                    monthly_losses[month] = base_loss * 0.7
                else:
                    monthly_losses[month] = base_loss

        return monthly_losses

    def generate_shading_recommendations(
        self,
        annual_analysis: Dict,
        monthly_losses: Dict,
        obstructions: List[Dict]
    ) -> Dict:
        """
        Generate recommendations for reducing shading losses.

        Args:
            annual_analysis: Annual analysis results
            monthly_losses: Monthly shading losses
            obstructions: List of obstructions

        Returns:
            Dictionary with recommendations
        """
        recommendations = {
            "panel_adjustment": {},
            "obstruction_removal": [],
            "estimated_improvement": 0
        }

        total_loss = annual_analysis["total_shading_loss"]

        # Panel adjustment recommendations
        if annual_analysis["morning_shading"] > 20:
            recommendations["panel_adjustment"]["azimuth_change"] = "Consider rotating panels 5-10° westward to reduce morning shading"
            recommendations["estimated_improvement"] += 2

        if annual_analysis["afternoon_shading"] > 20:
            recommendations["panel_adjustment"]["azimuth_change"] = "Consider rotating panels 5-10° eastward to reduce afternoon shading"
            recommendations["estimated_improvement"] += 2

        if annual_analysis["winter_shading"] > 25:
            recommendations["panel_adjustment"]["tilt_change"] = "Consider reducing tilt angle by 5° to minimize winter shading"
            recommendations["estimated_improvement"] += 3

        # Obstruction removal recommendations
        for i, obs in enumerate(obstructions):
            if obs.get("type") == "tree" and obs.get("height", 0) > 5:
                distance = obs.get("distance", 100)
                if distance < 20:
                    recommendations["obstruction_removal"].append({
                        "obstruction_id": i,
                        "type": "tree",
                        "action": "Trim or remove to reduce shading",
                        "estimated_benefit": min(obs.get("height", 0) / distance * 5, 10)
                    })
                    recommendations["estimated_improvement"] += min(obs.get("height", 0) / distance * 5, 10)

        return recommendations

    def calculate_shading_impact_on_energy(
        self,
        total_shading_loss: float,
        annual_production_kwh: float
    ) -> Dict:
        """
        Calculate the impact of shading on energy production.

        Args:
            total_shading_loss: Total shading loss percentage
            annual_production_kwh: Annual energy production in kWh

        Returns:
            Dictionary with energy impact metrics
        """
        # Shading has a non-linear impact on energy production
        # A 20% shading loss might cause 25-30% energy loss due to MPPT and mismatch losses

        shading_multiplier = 1.3  # Shading losses are magnified
        energy_loss_percentage = total_shading_loss * shading_multiplier
        energy_loss_kwh = annual_production_kwh * (energy_loss_percentage / 100)

        return {
            "energy_loss_kwh": energy_loss_kwh,
            "energy_loss_percentage": energy_loss_percentage,
            "production_with_shading_kwh": annual_production_kwh - energy_loss_kwh,
            "shading_multiplier": shading_multiplier
        }
