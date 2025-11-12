"""Site survey service for comprehensive site analysis."""

import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime

import numpy as np
import geopandas as gpd
from shapely.geometry import Point, Polygon
from geopy.distance import geodesic
import folium

from backend.models.site_survey import SiteSurvey
from backend.models.project import Project
from backend.config.settings import get_settings

settings = get_settings()


class SiteSurveyService:
    """Service for site survey operations."""

    def __init__(self):
        """Initialize site survey service."""
        self.settings = settings

    def create_site_survey(
        self,
        project: Project,
        survey_data: Dict
    ) -> SiteSurvey:
        """
        Create a comprehensive site survey.

        Args:
            project: Project instance
            survey_data: Dictionary containing survey information

        Returns:
            SiteSurvey instance
        """
        # Extract and validate site coordinates
        lat = survey_data.get("latitude") or project.latitude
        lon = survey_data.get("longitude") or project.longitude

        # Analyze site terrain and conditions
        terrain_analysis = self.analyze_terrain(lat, lon, survey_data.get("site_area", 0))

        # Identify shading sources
        shading_sources = self.identify_shading_sources(survey_data)

        # Assess site accessibility
        accessibility = self.assess_site_accessibility(lat, lon, survey_data)

        # Calculate usable area
        usable_area = self.calculate_usable_area(
            survey_data.get("site_area", 0),
            terrain_analysis,
            shading_sources
        )

        # Create site survey record
        site_survey = SiteSurvey(
            project_id=project.id,
            survey_date=survey_data.get("survey_date", datetime.now().isoformat()),
            surveyor_name=survey_data.get("surveyor_name"),
            survey_type=survey_data.get("survey_type", "preliminary"),

            # Site Access
            site_access_type=accessibility["access_type"],
            access_quality=accessibility["access_quality"],
            access_restrictions=accessibility.get("restrictions"),

            # Site Conditions
            terrain_type=terrain_analysis["terrain_type"],
            slope_percentage=terrain_analysis["slope_percentage"],
            soil_type=survey_data.get("soil_type"),
            vegetation_type=survey_data.get("vegetation_type"),
            vegetation_density=survey_data.get("vegetation_density"),

            # Site Measurements
            site_length=survey_data.get("site_length"),
            site_width=survey_data.get("site_width"),
            site_perimeter=survey_data.get("site_perimeter"),
            usable_area=usable_area,
            shaded_area=shading_sources.get("total_shaded_area", 0),
            exclusion_zones=survey_data.get("exclusion_zones", []),

            # Shading Sources
            trees=shading_sources.get("trees", []),
            buildings=shading_sources.get("buildings", []),
            towers=shading_sources.get("towers", []),
            other_obstructions=shading_sources.get("other", []),

            # GIS Data
            boundary_coordinates=survey_data.get("boundary_coordinates"),
            topography_data=terrain_analysis.get("topography_data"),

            # Observations
            observations=survey_data.get("observations"),
            recommendations=self.generate_recommendations(terrain_analysis, shading_sources, usable_area),
        )

        return site_survey

    def analyze_terrain(
        self,
        latitude: float,
        longitude: float,
        site_area: float
    ) -> Dict:
        """
        Analyze terrain characteristics.

        Args:
            latitude: Site latitude
            longitude: Site longitude
            site_area: Site area in square meters

        Returns:
            Dictionary with terrain analysis
        """
        # In a real implementation, this would use elevation data APIs or DEM data
        # For now, we'll return a simulated analysis

        analysis = {
            "terrain_type": "flat",  # flat, sloped, hilly, mixed
            "slope_percentage": 0.0,
            "elevation_min": 0.0,
            "elevation_max": 0.0,
            "elevation_avg": 0.0,
            "aspect": "south",  # predominant slope direction
            "topography_data": {
                "complexity": "low",  # low, medium, high
                "variation": 0.0,  # meters
            }
        }

        # Simulated terrain classification based on area
        if site_area > 100000:  # Large sites might have more variation
            analysis["terrain_type"] = "mixed"
            analysis["slope_percentage"] = 2.5
            analysis["topography_data"]["complexity"] = "medium"

        return analysis

    def identify_shading_sources(self, survey_data: Dict) -> Dict:
        """
        Identify and catalog shading sources.

        Args:
            survey_data: Survey data dictionary

        Returns:
            Dictionary with shading source information
        """
        shading_sources = {
            "trees": survey_data.get("trees", []),
            "buildings": survey_data.get("buildings", []),
            "towers": survey_data.get("towers", []),
            "other": survey_data.get("other_obstructions", []),
            "total_shaded_area": 0.0
        }

        # Calculate total shaded area (simplified)
        for tree in shading_sources["trees"]:
            shading_sources["total_shaded_area"] += tree.get("shadow_area", 0)

        for building in shading_sources["buildings"]:
            shading_sources["total_shaded_area"] += building.get("shadow_area", 0)

        return shading_sources

    def assess_site_accessibility(
        self,
        latitude: float,
        longitude: float,
        survey_data: Dict
    ) -> Dict:
        """
        Assess site accessibility.

        Args:
            latitude: Site latitude
            longitude: Site longitude
            survey_data: Survey data

        Returns:
            Dictionary with accessibility assessment
        """
        accessibility = {
            "access_type": survey_data.get("access_type", "road"),
            "access_quality": survey_data.get("access_quality", "good"),
            "restrictions": survey_data.get("access_restrictions", ""),
            "nearest_road_distance": survey_data.get("nearest_road_distance", 0),
            "road_width": survey_data.get("road_width", 0),
            "heavy_vehicle_access": survey_data.get("heavy_vehicle_access", True),
        }

        return accessibility

    def calculate_usable_area(
        self,
        total_area: float,
        terrain_analysis: Dict,
        shading_sources: Dict
    ) -> float:
        """
        Calculate usable area for solar panels.

        Args:
            total_area: Total site area
            terrain_analysis: Terrain analysis results
            shading_sources: Shading source data

        Returns:
            Usable area in square meters
        """
        # Start with total area
        usable = total_area

        # Reduce based on terrain
        if terrain_analysis["terrain_type"] == "hilly":
            usable *= 0.7  # 30% reduction for hilly terrain
        elif terrain_analysis["terrain_type"] == "sloped":
            usable *= 0.85  # 15% reduction for sloped terrain
        elif terrain_analysis["terrain_type"] == "mixed":
            usable *= 0.80  # 20% reduction for mixed terrain

        # Reduce based on shading
        usable -= shading_sources.get("total_shaded_area", 0)

        # Add safety margin (typically 10-15% for walkways, maintenance access, etc.)
        usable *= 0.85

        return max(0, usable)

    def generate_site_map(
        self,
        latitude: float,
        longitude: float,
        boundary_coords: Optional[List[Tuple[float, float]]] = None,
        shading_sources: Optional[Dict] = None
    ) -> str:
        """
        Generate an interactive site map.

        Args:
            latitude: Site latitude
            longitude: Site longitude
            boundary_coords: Site boundary coordinates
            shading_sources: Shading sources to display

        Returns:
            HTML string of the map
        """
        # Create base map
        site_map = folium.Map(
            location=[latitude, longitude],
            zoom_start=16,
            tiles='OpenStreetMap'
        )

        # Add site marker
        folium.Marker(
            [latitude, longitude],
            popup='Site Location',
            icon=folium.Icon(color='red', icon='info-sign')
        ).add_to(site_map)

        # Add site boundary if available
        if boundary_coords:
            folium.Polygon(
                locations=boundary_coords,
                color='blue',
                fill=True,
                fillOpacity=0.2,
                popup='Site Boundary'
            ).add_to(site_map)

        # Add shading sources
        if shading_sources:
            # Add trees
            for i, tree in enumerate(shading_sources.get("trees", [])):
                if "lat" in tree and "lon" in tree:
                    folium.CircleMarker(
                        [tree["lat"], tree["lon"]],
                        radius=5,
                        color='green',
                        fill=True,
                        popup=f'Tree {i+1}: Height {tree.get("height", "Unknown")}m'
                    ).add_to(site_map)

            # Add buildings
            for i, building in enumerate(shading_sources.get("buildings", [])):
                if "coordinates" in building:
                    folium.Polygon(
                        locations=building["coordinates"],
                        color='gray',
                        fill=True,
                        fillOpacity=0.5,
                        popup=f'Building {i+1}: Height {building.get("height", "Unknown")}m'
                    ).add_to(site_map)

        return site_map._repr_html_()

    def generate_recommendations(
        self,
        terrain_analysis: Dict,
        shading_sources: Dict,
        usable_area: float
    ) -> str:
        """
        Generate site survey recommendations.

        Args:
            terrain_analysis: Terrain analysis results
            shading_sources: Shading source data
            usable_area: Calculated usable area

        Returns:
            Recommendations text
        """
        recommendations = []

        # Terrain recommendations
        if terrain_analysis["terrain_type"] in ["hilly", "sloped"]:
            recommendations.append(
                "Consider using adjustable mounting systems to optimize tilt angles for sloped terrain."
            )

        if terrain_analysis["slope_percentage"] > 5:
            recommendations.append(
                "Soil erosion control measures should be implemented due to significant slope."
            )

        # Shading recommendations
        total_shaded = shading_sources.get("total_shaded_area", 0)
        if total_shaded > 0:
            recommendations.append(
                f"Shading from obstructions affects approximately {total_shaded:.0f} m². "
                "Consider tree trimming or panel layout optimization to minimize shading losses."
            )

        # Area recommendations
        if usable_area < 1000:
            recommendations.append(
                "Limited usable area. Consider high-efficiency panels to maximize energy output."
            )

        if not recommendations:
            recommendations.append(
                "Site conditions are favorable for solar installation with minimal constraints."
            )

        return " ".join(recommendations)

    def calculate_site_metrics(self, site_survey: SiteSurvey) -> Dict:
        """
        Calculate key site metrics.

        Args:
            site_survey: SiteSurvey instance

        Returns:
            Dictionary of calculated metrics
        """
        metrics = {
            "total_area": site_survey.site_length * site_survey.site_width if site_survey.site_length and site_survey.site_width else 0,
            "usable_area": site_survey.usable_area or 0,
            "usable_percentage": 0,
            "shaded_percentage": 0,
            "terrain_suitability": "high",  # high, medium, low
        }

        if metrics["total_area"] > 0:
            metrics["usable_percentage"] = (metrics["usable_area"] / metrics["total_area"]) * 100
            if site_survey.shaded_area:
                metrics["shaded_percentage"] = (site_survey.shaded_area / metrics["total_area"]) * 100

        # Determine terrain suitability
        if site_survey.slope_percentage and site_survey.slope_percentage > 10:
            metrics["terrain_suitability"] = "low"
        elif site_survey.slope_percentage and site_survey.slope_percentage > 5:
            metrics["terrain_suitability"] = "medium"

        return metrics
