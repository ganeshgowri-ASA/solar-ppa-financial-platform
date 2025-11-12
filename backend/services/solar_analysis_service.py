"""Solar potential analysis service."""

from typing import Dict, Optional
import numpy as np
import pvlib
from datetime import datetime

from backend.models.project import Project
from backend.models.weather import WeatherData
from backend.models.shadow_analysis import ShadowAnalysis
from backend.config.settings import get_settings

settings = get_settings()


class SolarAnalysisService:
    """Service for solar potential and energy production analysis."""

    def __init__(self):
        """Initialize solar analysis service."""
        self.settings = settings

    def calculate_solar_potential(
        self,
        project: Project,
        weather_data: WeatherData,
        shadow_analysis: Optional[ShadowAnalysis] = None
    ) -> Dict:
        """
        Calculate comprehensive solar potential and energy production.

        Args:
            project: Project instance
            weather_data: Weather data
            shadow_analysis: Optional shadow analysis

        Returns:
            Dictionary with solar analysis results
        """
        # System parameters
        system_capacity_kw = project.system_capacity or 100
        panel_efficiency = self.settings.solar_panel_efficiency
        performance_ratio = self.settings.performance_ratio
        degradation_rate = self.settings.default_degradation_rate

        # Solar resource
        ghi_annual = weather_data.ghi_annual or 1800  # kWh/m2/year
        peak_sun_hours = weather_data.peak_sun_hours or 5.0

        # Calculate annual energy production
        energy_production = self.calculate_annual_energy_production(
            system_capacity_kw=system_capacity_kw,
            ghi_annual=ghi_annual,
            peak_sun_hours=peak_sun_hours,
            performance_ratio=performance_ratio,
            panel_efficiency=panel_efficiency
        )

        # Apply shading losses
        if shadow_analysis:
            shading_loss_pct = shadow_analysis.total_shading_loss or 0
            energy_production["year1_kwh"] *= (1 - shading_loss_pct / 100)
            energy_production["shading_loss_kwh"] = energy_production["year1_kwh"] * shading_loss_pct / 100

        # Calculate monthly production profile
        monthly_production = self.calculate_monthly_production(
            annual_production=energy_production["year1_kwh"],
            weather_data=weather_data,
            latitude=project.latitude
        )

        # Calculate 25-year production profile
        lifetime_production = self.calculate_lifetime_production(
            year1_production=energy_production["year1_kwh"],
            degradation_rate=degradation_rate,
            project_life=25
        )

        # Calculate capacity factor
        capacity_factor = energy_production["year1_kwh"] / (system_capacity_kw * 8760) * 100

        # Calculate specific yield
        specific_yield = energy_production["year1_kwh"] / system_capacity_kw  # kWh/kWp/year

        return {
            "system_capacity_kw": system_capacity_kw,
            "annual_production": energy_production,
            "monthly_production": monthly_production,
            "lifetime_production": lifetime_production,
            "capacity_factor": round(capacity_factor, 2),
            "specific_yield": round(specific_yield, 2),
            "performance_ratio": performance_ratio,
            "solar_resource_quality": self._assess_solar_resource_quality(ghi_annual),
            "environmental_impact": self.calculate_environmental_impact(energy_production["year1_kwh"])
        }

    def calculate_annual_energy_production(
        self,
        system_capacity_kw: float,
        ghi_annual: float,
        peak_sun_hours: float,
        performance_ratio: float,
        panel_efficiency: float
    ) -> Dict:
        """Calculate annual energy production."""
        # Method 1: Using peak sun hours
        production_psh = system_capacity_kw * peak_sun_hours * 365 * performance_ratio

        # Method 2: Using GHI and panel efficiency
        # Assuming 1000 W/m2 STC conditions
        panel_area = system_capacity_kw / panel_efficiency  # m2
        production_ghi = panel_area * ghi_annual * panel_efficiency * performance_ratio

        # Use average of both methods
        year1_kwh = (production_psh + production_ghi) / 2

        # System losses breakdown
        system_losses = self.settings.system_losses
        losses = {
            "soiling_loss": 2.0,  # %
            "shading_loss": 0.0,  # Applied separately from shadow analysis
            "module_mismatch": 2.0,
            "wiring_loss": 2.0,
            "inverter_loss": 3.0,
            "temperature_loss": 5.0,
            "total_loss": system_losses * 100
        }

        return {
            "year1_kwh": round(year1_kwh, 2),
            "daily_average_kwh": round(year1_kwh / 365, 2),
            "monthly_average_kwh": round(year1_kwh / 12, 2),
            "system_losses": losses,
            "shading_loss_kwh": 0  # Filled in later if shadow analysis available
        }

    def calculate_monthly_production(
        self,
        annual_production: float,
        weather_data: WeatherData,
        latitude: float
    ) -> Dict[str, float]:
        """Calculate monthly energy production profile."""
        months = [
            "january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november", "december"
        ]

        monthly_production = {}

        # Use weather data if available
        if weather_data.ghi_monthly:
            total_monthly_ghi = sum(weather_data.ghi_monthly.values())
            for month, ghi in weather_data.ghi_monthly.items():
                monthly_production[month] = round(
                    annual_production * (ghi / total_monthly_ghi),
                    2
                )
        else:
            # Simulate seasonal variation based on latitude
            for i, month in enumerate(months):
                # Create seasonal pattern (higher in summer, lower in winter)
                if latitude > 0:  # Northern Hemisphere
                    seasonal_factor = 1.0 + 0.4 * np.sin((i - 2) * np.pi / 6)
                else:  # Southern Hemisphere
                    seasonal_factor = 1.0 + 0.4 * np.sin((i - 8) * np.pi / 6)

                monthly_production[month] = round(
                    annual_production / 12 * seasonal_factor,
                    2
                )

        return monthly_production

    def calculate_lifetime_production(
        self,
        year1_production: float,
        degradation_rate: float,
        project_life: int = 25
    ) -> Dict:
        """Calculate lifetime energy production with degradation."""
        yearly_production = []
        cumulative_production = 0

        for year in range(1, project_life + 1):
            # Apply degradation
            degradation_factor = (1 - degradation_rate) ** (year - 1)
            year_production = year1_production * degradation_factor

            yearly_production.append({
                "year": year,
                "production_kwh": round(year_production, 2),
                "degradation_factor": round(degradation_factor, 4)
            })

            cumulative_production += year_production

        return {
            "yearly_production": yearly_production,
            "total_lifetime_kwh": round(cumulative_production, 2),
            "average_annual_kwh": round(cumulative_production / project_life, 2),
            "degradation_rate": degradation_rate
        }

    def calculate_environmental_impact(self, annual_kwh: float) -> Dict:
        """Calculate environmental impact of solar system."""
        # CO2 emissions avoided (kg CO2 per kWh from grid)
        # Average grid emission factor: ~0.7 kg CO2/kWh (varies by region)
        co2_factor = 0.7

        annual_co2_avoided = annual_kwh * co2_factor  # kg
        lifetime_co2_avoided = annual_co2_avoided * 25  # 25-year lifetime

        # Equivalent metrics
        trees_equivalent = lifetime_co2_avoided / 21  # Average tree absorbs ~21 kg CO2/year
        cars_equivalent = lifetime_co2_avoided / 4600  # Average car emits ~4.6 tons CO2/year

        return {
            "annual_co2_avoided_kg": round(annual_co2_avoided, 2),
            "annual_co2_avoided_tons": round(annual_co2_avoided / 1000, 2),
            "lifetime_co2_avoided_tons": round(lifetime_co2_avoided / 1000, 2),
            "trees_planted_equivalent": round(trees_equivalent, 0),
            "cars_removed_equivalent": round(cars_equivalent, 2)
        }

    def _assess_solar_resource_quality(self, ghi_annual: float) -> str:
        """Assess solar resource quality based on GHI."""
        if ghi_annual > 2000:
            return "excellent"
        elif ghi_annual > 1800:
            return "very_good"
        elif ghi_annual > 1600:
            return "good"
        elif ghi_annual > 1400:
            return "fair"
        else:
            return "poor"

    def calculate_optimal_tilt_and_azimuth(
        self,
        latitude: float,
        fixed_tilt: bool = True
    ) -> Dict:
        """
        Calculate optimal tilt and azimuth angles.

        Args:
            latitude: Site latitude
            fixed_tilt: Whether to calculate for fixed-tilt system

        Returns:
            Dictionary with optimal angles
        """
        if fixed_tilt:
            # Rule of thumb for fixed tilt: latitude ± 15°
            optimal_tilt = abs(latitude) * 0.9
        else:
            # For tracking systems
            optimal_tilt = 0  # Single-axis tracking typically horizontal

        # Azimuth: South in Northern Hemisphere (180°), North in Southern (0°)
        optimal_azimuth = 180 if latitude > 0 else 0

        return {
            "optimal_tilt": round(optimal_tilt, 1),
            "optimal_azimuth": round(optimal_azimuth, 1),
            "system_type": "fixed_tilt" if fixed_tilt else "tracking"
        }
