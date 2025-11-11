"""
Cable Sizing and Selection

Provides tools for sizing DC and AC cables per NEC/IEC standards including:
- Current carrying capacity calculations
- Voltage drop calculations
- Cable selection from database
- Protection sizing (fuses, breakers)
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass


@dataclass
class CableSizingParameters:
    """Parameters for cable sizing"""
    current_a: float
    voltage_v: float
    length_m: float
    cable_type: str  # "DC Solar Cable", "AC Power Cable", "Earthing Cable"
    conductor_material: str = "Copper"
    max_voltage_drop_pct: float = 3.0
    temperature_derating: float = 1.0
    conduit_derating: float = 1.0
    grouping_derating: float = 1.0
    safety_factor: float = 1.25


class CableSizer:
    """
    Cable sizing per NEC/IEC standards
    """

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize cable sizer

        Args:
            db_path: Path to cables CSV database
        """
        if db_path is None:
            db_path = Path(__file__).parent.parent.parent / "data" / "databases" / "cables.csv"

        self.db_path = db_path
        self.cables_df = pd.read_csv(db_path)

    def get_all_cables(self) -> pd.DataFrame:
        """Get all cables from database"""
        return self.cables_df.copy()

    def size_cable(
        self,
        params: CableSizingParameters,
        application: Optional[str] = None
    ) -> Tuple[pd.Series, Dict]:
        """
        Size cable based on current capacity and voltage drop

        Args:
            params: CableSizingParameters object
            application: Specific application filter

        Returns:
            Tuple of (selected cable Series, sizing details dict)
        """
        # Filter cables by type and material
        cables = self.cables_df[
            (self.cables_df['cable_type'] == params.cable_type) &
            (self.cables_df['conductor_material'] == params.conductor_material)
        ].copy()

        if application:
            cables = cables[cables['application'] == application]

        if len(cables) == 0:
            raise ValueError(
                f"No cables found for type '{params.cable_type}' "
                f"and material '{params.conductor_material}'"
            )

        # Calculate required current capacity with safety factor and derating
        total_derating = (
            params.temperature_derating *
            params.conduit_derating *
            params.grouping_derating
        )

        required_current = params.current_a * params.safety_factor / total_derating

        # Filter by current capacity
        cables = cables[cables['current_capacity_a'] >= required_current]

        if len(cables) == 0:
            raise ValueError(
                f"No cables found with sufficient current capacity "
                f"(required: {required_current:.1f} A)"
            )

        # Calculate voltage drop for each cable option
        cables = cables.copy()

        for idx, cable in cables.iterrows():
            vdrop = self._calculate_voltage_drop(
                current_a=params.current_a,
                length_m=params.length_m,
                resistance_ohm_per_km=cable['resistance_ohm_per_km'],
                voltage_v=params.voltage_v,
                num_cores=cable['cores']
            )
            cables.at[idx, 'voltage_drop_v'] = vdrop['voltage_drop_v']
            cables.at[idx, 'voltage_drop_pct'] = vdrop['voltage_drop_pct']

        # Filter by voltage drop
        max_vdrop = params.max_voltage_drop_pct
        suitable_cables = cables[cables['voltage_drop_pct'] <= max_vdrop]

        if len(suitable_cables) == 0:
            # If no cable meets voltage drop, select the one with minimum drop
            # and warn user
            selected_cable = cables.loc[cables['voltage_drop_pct'].idxmin()]
            voltage_drop_warning = True
        else:
            # Select smallest (most economical) cable that meets all criteria
            selected_cable = suitable_cables.loc[suitable_cables['size_sq_mm'].idxmin()]
            voltage_drop_warning = False

        # Calculate total cable cost
        total_length = params.length_m
        if params.cable_type in ["DC Solar Cable", "AC Power Cable"]:
            # Account for both conductors/cores
            total_length *= selected_cable['cores']

        total_cost = total_length * selected_cable['cost_inr_per_meter']

        # Prepare sizing details
        details = {
            'required_current_a': required_current,
            'selected_size_sq_mm': float(selected_cable['size_sq_mm']),
            'current_capacity_a': float(selected_cable['current_capacity_a']),
            'voltage_drop_v': float(selected_cable['voltage_drop_v']),
            'voltage_drop_pct': float(selected_cable['voltage_drop_pct']),
            'meets_voltage_drop': not voltage_drop_warning,
            'cable_length_m': params.length_m,
            'total_cable_length_m': total_length,
            'cost_per_meter': float(selected_cable['cost_inr_per_meter']),
            'total_cost_inr': total_cost,
            'derating_factor': total_derating,
            'safety_margin_pct': ((selected_cable['current_capacity_a'] - required_current) /
                                  required_current * 100),
        }

        return selected_cable, details

    def _calculate_voltage_drop(
        self,
        current_a: float,
        length_m: float,
        resistance_ohm_per_km: float,
        voltage_v: float,
        num_cores: int = 2
    ) -> Dict:
        """
        Calculate voltage drop in cable

        Args:
            current_a: Current in amperes
            length_m: One-way cable length in meters
            resistance_ohm_per_km: Cable resistance per km
            voltage_v: System voltage
            num_cores: Number of cores (2 for DC, 3+ for AC)

        Returns:
            Dictionary with voltage drop calculations
        """
        # For DC or single-phase: Vdrop = 2 * I * R * L
        # For three-phase: Vdrop = sqrt(3) * I * R * L
        # L is in km, R is in ohm/km

        length_km = length_m / 1000

        if num_cores == 2:
            # DC or single-phase (2 conductors)
            voltage_drop_v = 2 * current_a * resistance_ohm_per_km * length_km
        else:
            # Three-phase
            voltage_drop_v = np.sqrt(3) * current_a * resistance_ohm_per_km * length_km

        voltage_drop_pct = (voltage_drop_v / voltage_v) * 100

        return {
            'voltage_drop_v': voltage_drop_v,
            'voltage_drop_pct': voltage_drop_pct,
            'power_loss_w': current_a * voltage_drop_v,
        }

    def size_dc_string_cable(
        self,
        string_current_a: float,
        string_voltage_v: float,
        cable_length_m: float,
        max_voltage_drop_pct: float = 2.0
    ) -> Tuple[pd.Series, Dict]:
        """
        Size DC cable for PV string

        Args:
            string_current_a: String current (typically module Imp)
            string_voltage_v: String voltage
            cable_length_m: Cable length
            max_voltage_drop_pct: Maximum allowable voltage drop

        Returns:
            Tuple of (selected cable, sizing details)
        """
        params = CableSizingParameters(
            current_a=string_current_a,
            voltage_v=string_voltage_v,
            length_m=cable_length_m,
            cable_type="DC Solar Cable",
            conductor_material="Copper",
            max_voltage_drop_pct=max_voltage_drop_pct,
            temperature_derating=0.91,  # For 120°C rated cable at 70°C ambient
            safety_factor=1.56,  # NEC 690.8(B) - 125% * 125%
        )

        return self.size_cable(params, application="DC String")

    def size_dc_array_cable(
        self,
        array_current_a: float,
        array_voltage_v: float,
        cable_length_m: float,
        num_parallel_strings: int,
        max_voltage_drop_pct: float = 2.0
    ) -> Tuple[pd.Series, Dict]:
        """
        Size DC cable for PV array (combiner to inverter)

        Args:
            array_current_a: Total array current
            array_voltage_v: Array voltage
            cable_length_m: Cable length
            num_parallel_strings: Number of strings in parallel
            max_voltage_drop_pct: Maximum allowable voltage drop

        Returns:
            Tuple of (selected cable, sizing details)
        """
        # Grouping derating for multiple cables
        if num_parallel_strings <= 3:
            grouping_derating = 1.0
        elif num_parallel_strings <= 6:
            grouping_derating = 0.8
        elif num_parallel_strings <= 9:
            grouping_derating = 0.7
        else:
            grouping_derating = 0.6

        params = CableSizingParameters(
            current_a=array_current_a,
            voltage_v=array_voltage_v,
            length_m=cable_length_m,
            cable_type="DC Solar Cable",
            conductor_material="Copper",
            max_voltage_drop_pct=max_voltage_drop_pct,
            temperature_derating=0.91,
            grouping_derating=grouping_derating,
            safety_factor=1.56,
        )

        return self.size_cable(params, application="DC Array")

    def size_ac_cable(
        self,
        ac_current_a: float,
        ac_voltage_v: float,
        cable_length_m: float,
        installation_method: str = "Conduit",
        max_voltage_drop_pct: float = 3.0,
        conductor_material: str = "Copper"
    ) -> Tuple[pd.Series, Dict]:
        """
        Size AC cable from inverter to grid

        Args:
            ac_current_a: AC current
            ac_voltage_v: AC voltage
            cable_length_m: Cable length
            installation_method: Installation method affecting derating
            max_voltage_drop_pct: Maximum allowable voltage drop
            conductor_material: Copper or Aluminium

        Returns:
            Tuple of (selected cable, sizing details)
        """
        # Installation method derating
        derating_factors = {
            "Conduit": 0.8,
            "Cable Tray": 0.85,
            "Direct Burial": 0.9,
            "Open Air": 1.0,
        }

        conduit_derating = derating_factors.get(installation_method, 0.8)

        params = CableSizingParameters(
            current_a=ac_current_a,
            voltage_v=ac_voltage_v,
            length_m=cable_length_m,
            cable_type="AC Power Cable",
            conductor_material=conductor_material,
            max_voltage_drop_pct=max_voltage_drop_pct,
            temperature_derating=0.94,  # For 90°C cable at 40°C ambient
            conduit_derating=conduit_derating,
            safety_factor=1.25,
        )

        return self.size_cable(params)

    def size_earthing_cable(
        self,
        fault_current_a: float,
        clearing_time_s: float = 3.0
    ) -> Tuple[pd.Series, Dict]:
        """
        Size earthing cable based on fault current

        Args:
            fault_current_a: Maximum fault current
            clearing_time_s: Fault clearing time

        Returns:
            Tuple of (selected cable, sizing details)
        """
        # Simplified calculation per IEC 60364-5-54
        # A = I * sqrt(t) / k
        # where k = 143 for copper (PVC insulation)

        k = 143  # For copper with PVC insulation

        min_area_sq_mm = (fault_current_a * np.sqrt(clearing_time_s)) / k

        # Get earthing cables
        cables = self.cables_df[
            self.cables_df['cable_type'] == "Earthing Cable"
        ].copy()

        suitable = cables[cables['size_sq_mm'] >= min_area_sq_mm]

        if len(suitable) == 0:
            raise ValueError(
                f"No earthing cable found for fault current {fault_current_a} A"
            )

        selected_cable = suitable.loc[suitable['size_sq_mm'].idxmin()]

        details = {
            'fault_current_a': fault_current_a,
            'clearing_time_s': clearing_time_s,
            'min_area_sq_mm': min_area_sq_mm,
            'selected_size_sq_mm': float(selected_cable['size_sq_mm']),
            'safety_margin_pct': ((selected_cable['size_sq_mm'] - min_area_sq_mm) /
                                  min_area_sq_mm * 100),
        }

        return selected_cable, details

    def calculate_short_circuit_current(
        self,
        num_modules_parallel: int,
        module_isc_a: float,
        irradiance_factor: float = 1.25
    ) -> float:
        """
        Calculate maximum short circuit current

        Args:
            num_modules_parallel: Number of modules in parallel
            module_isc_a: Module short circuit current
            irradiance_factor: Irradiance enhancement factor (typically 1.25)

        Returns:
            Maximum short circuit current in amperes
        """
        isc_max = num_modules_parallel * module_isc_a * irradiance_factor
        return isc_max

    def size_protection(
        self,
        continuous_current_a: float,
        max_short_circuit_current_a: float,
        protection_type: str = "fuse"  # "fuse", "mcb", "mccb"
    ) -> Dict:
        """
        Size overcurrent protection device

        Args:
            continuous_current_a: Continuous operating current
            max_short_circuit_current_a: Maximum short circuit current
            protection_type: Type of protection device

        Returns:
            Dictionary with protection sizing
        """
        # NEC 690.8: 125% of maximum current for continuous operation
        min_rating = continuous_current_a * 1.56  # 1.56 = 1.25 * 1.25

        # Standard ratings for fuses/breakers
        standard_ratings = [
            6, 10, 13, 15, 16, 20, 25, 32, 40, 50, 63, 80, 100,
            125, 160, 200, 250, 315, 400, 500, 630
        ]

        # Select next higher standard rating
        selected_rating = None
        for rating in standard_ratings:
            if rating >= min_rating:
                selected_rating = rating
                break

        if selected_rating is None:
            selected_rating = standard_ratings[-1]

        # Breaking capacity required
        if protection_type == "fuse":
            # DC fuses typically have 20-30 kA breaking capacity
            min_breaking_capacity = max(max_short_circuit_current_a * 1.5, 10000)
        else:
            # MCB/MCCB
            min_breaking_capacity = max(max_short_circuit_current_a * 2.0, 6000)

        return {
            'protection_type': protection_type,
            'continuous_current_a': continuous_current_a,
            'min_rating_a': min_rating,
            'selected_rating_a': selected_rating,
            'max_short_circuit_a': max_short_circuit_current_a,
            'min_breaking_capacity_a': min_breaking_capacity,
            'safety_margin_pct': ((selected_rating - min_rating) / min_rating * 100),
        }

    def get_cable_types(self) -> List[str]:
        """Get list of all cable types"""
        return sorted(self.cables_df['cable_type'].unique().tolist())

    def get_applications(self) -> List[str]:
        """Get list of all cable applications"""
        return sorted(self.cables_df['application'].unique().tolist())

    def get_statistics(self) -> Dict:
        """Get cable database statistics"""
        return {
            'total_cables': len(self.cables_df),
            'cable_types': self.cables_df['cable_type'].nunique(),
            'size_range_sq_mm': {
                'min': float(self.cables_df['size_sq_mm'].min()),
                'max': float(self.cables_df['size_sq_mm'].max()),
            },
            'current_capacity_range_a': {
                'min': float(self.cables_df['current_capacity_a'].min()),
                'max': float(self.cables_df['current_capacity_a'].max()),
            },
        }


def calculate_cable_power_loss(
    current_a: float,
    resistance_ohm_per_km: float,
    length_m: float,
    num_cores: int = 2
) -> Dict:
    """
    Calculate power loss in cable

    Args:
        current_a: Current in amperes
        resistance_ohm_per_km: Cable resistance per km
        length_m: Cable length in meters
        num_cores: Number of cores

    Returns:
        Dictionary with power loss calculations
    """
    length_km = length_m / 1000

    # Total resistance (both conductors for DC)
    if num_cores == 2:
        total_resistance = 2 * resistance_ohm_per_km * length_km
    else:
        total_resistance = resistance_ohm_per_km * length_km

    # Power loss: P = I² * R
    power_loss_w = (current_a ** 2) * total_resistance

    # Energy loss per year (assuming continuous operation)
    annual_energy_loss_kwh = power_loss_w * 8760 / 1000

    return {
        'power_loss_w': power_loss_w,
        'annual_energy_loss_kwh': annual_energy_loss_kwh,
        'resistance_ohm': total_resistance,
    }
