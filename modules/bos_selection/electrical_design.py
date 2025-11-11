"""
Electrical Design and Configuration

Provides tools for:
- String sizing and configuration
- Array layout design
- Voltage and current calculations
- Protection coordination
- System electrical validation
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class ElectricalDesignParameters:
    """Parameters for electrical design"""
    system_capacity_kw: float
    module_data: Dict
    inverter_data: Dict
    min_temperature_c: float = 0
    max_temperature_c: float = 70
    altitude_m: float = 0
    dc_ac_ratio: float = 1.2


class ElectricalDesigner:
    """
    Electrical design for PV systems including string sizing and array configuration
    """

    def __init__(self):
        """Initialize electrical designer"""
        pass

    def calculate_string_size(
        self,
        module_voc: float,
        module_vmp: float,
        module_isc: float,
        module_imp: float,
        inverter_max_voltage: float,
        inverter_mppt_min: float,
        inverter_mppt_max: float,
        temp_coeff_voc_pct: float = -0.25,
        temp_coeff_vmp_pct: float = -0.35,
        min_temp_c: float = 0,
        max_temp_c: float = 70,
        altitude_m: float = 0
    ) -> Dict:
        """
        Calculate optimal string size (modules in series)

        Args:
            module_voc: Module open circuit voltage at STC (V)
            module_vmp: Module voltage at max power at STC (V)
            module_isc: Module short circuit current at STC (A)
            module_imp: Module current at max power at STC (A)
            inverter_max_voltage: Inverter maximum input voltage (V)
            inverter_mppt_min: Inverter MPPT minimum voltage (V)
            inverter_mppt_max: Inverter MPPT maximum voltage (V)
            temp_coeff_voc_pct: Temperature coefficient for Voc (%/°C)
            temp_coeff_vmp_pct: Temperature coefficient for Vmp (%/°C)
            min_temp_c: Minimum ambient temperature (°C)
            max_temp_c: Maximum ambient temperature (°C)
            altitude_m: Site altitude (m)

        Returns:
            Dictionary with string sizing recommendations
        """
        # Convert temp coefficients to decimal
        tc_voc = temp_coeff_voc_pct / 100
        tc_vmp = temp_coeff_vmp_pct / 100

        # Altitude correction for temperature
        # Temperature decreases by ~0.65°C per 100m altitude
        altitude_correction = altitude_m * 0.0065
        min_temp_corrected = min_temp_c - altitude_correction

        # Calculate max Voc at minimum temperature
        voc_at_min_temp = module_voc * (1 + tc_voc * (min_temp_corrected - 25))

        # Calculate min Vmp at maximum temperature
        vmp_at_max_temp = module_vmp * (1 + tc_vmp * (max_temp_c - 25))

        # Maximum modules in series based on max voltage limit
        # Add 10% safety margin
        max_modules_voltage = int(inverter_max_voltage * 0.9 / voc_at_min_temp)

        # Minimum modules in series based on MPPT minimum voltage
        # Use Vmp at max temperature
        min_modules_mppt = int(np.ceil(inverter_mppt_min / vmp_at_max_temp))

        # Optimal modules in series based on MPPT range
        # Target middle of MPPT range at STC
        target_vmp = (inverter_mppt_min + inverter_mppt_max) / 2
        optimal_modules = int(round(target_vmp / module_vmp))

        # Ensure optimal is within constraints
        optimal_modules = max(min_modules_mppt, min(optimal_modules, max_modules_voltage))

        # Calculate actual voltages with optimal configuration
        string_voc_stc = optimal_modules * module_voc
        string_vmp_stc = optimal_modules * module_vmp
        string_voc_max = optimal_modules * voc_at_min_temp
        string_vmp_min = optimal_modules * vmp_at_max_temp

        # Validate configuration
        voltage_valid = (
            string_voc_max <= inverter_max_voltage and
            string_vmp_min >= inverter_mppt_min and
            string_vmp_stc <= inverter_mppt_max
        )

        return {
            'min_modules_in_series': min_modules_mppt,
            'max_modules_in_series': max_modules_voltage,
            'optimal_modules_in_series': optimal_modules,
            'string_voc_stc': string_voc_stc,
            'string_vmp_stc': string_vmp_stc,
            'string_voc_max_temp': string_voc_max,
            'string_vmp_min_temp': string_vmp_min,
            'string_isc': module_isc,
            'string_imp': module_imp,
            'voltage_valid': voltage_valid,
            'voc_safety_margin_pct': ((inverter_max_voltage - string_voc_max) /
                                      inverter_max_voltage * 100),
            'mppt_min_margin_pct': ((string_vmp_min - inverter_mppt_min) /
                                    inverter_mppt_min * 100) if string_vmp_min >= inverter_mppt_min else 0,
        }

    def calculate_array_configuration(
        self,
        system_capacity_kw: float,
        module_wattage_w: float,
        modules_per_string: int,
        inverter_capacity_kw: float,
        inverter_num_mppt: int,
        inverter_strings_per_mppt: int,
        dc_ac_ratio: float = 1.2
    ) -> Dict:
        """
        Calculate array configuration (strings in parallel)

        Args:
            system_capacity_kw: Target system capacity
            module_wattage_w: Module wattage
            modules_per_string: Modules in series per string
            inverter_capacity_kw: Single inverter capacity
            inverter_num_mppt: Number of MPPT inputs on inverter
            inverter_strings_per_mppt: Strings per MPPT input
            dc_ac_ratio: Target DC to AC ratio

        Returns:
            Dictionary with array configuration
        """
        # Calculate total modules needed
        system_capacity_w = system_capacity_kw * 1000
        total_modules = int(np.ceil(system_capacity_w / module_wattage_w))

        # Calculate strings needed
        strings_needed = int(np.ceil(total_modules / modules_per_string))

        # Calculate DC capacity per inverter
        dc_capacity_per_inverter = inverter_capacity_kw * dc_ac_ratio

        # Modules per inverter
        modules_per_inverter = int((dc_capacity_per_inverter * 1000) / module_wattage_w)

        # Strings per inverter
        strings_per_inverter = int(np.ceil(modules_per_inverter / modules_per_string))

        # Check MPPT constraints
        max_strings_per_inverter = inverter_num_mppt * inverter_strings_per_mppt

        if strings_per_inverter > max_strings_per_inverter:
            strings_per_inverter = max_strings_per_inverter
            modules_per_inverter = strings_per_inverter * modules_per_string

        # Calculate number of inverters
        num_inverters = int(np.ceil(strings_needed / strings_per_inverter))

        # Actual configuration
        total_strings = num_inverters * strings_per_inverter
        actual_total_modules = total_strings * modules_per_string
        actual_dc_capacity_kw = (actual_total_modules * module_wattage_w) / 1000
        actual_ac_capacity_kw = num_inverters * inverter_capacity_kw
        actual_dc_ac_ratio = actual_dc_capacity_kw / actual_ac_capacity_kw

        # MPPT distribution
        strings_per_mppt_actual = int(np.ceil(strings_per_inverter / inverter_num_mppt))
        mppt_utilization_pct = (strings_per_inverter / max_strings_per_inverter) * 100

        return {
            'total_modules': actual_total_modules,
            'modules_per_string': modules_per_string,
            'total_strings': total_strings,
            'strings_per_inverter': strings_per_inverter,
            'strings_per_mppt': strings_per_mppt_actual,
            'num_inverters': num_inverters,
            'dc_capacity_kw': actual_dc_capacity_kw,
            'ac_capacity_kw': actual_ac_capacity_kw,
            'dc_ac_ratio': actual_dc_ac_ratio,
            'mppt_utilization_pct': mppt_utilization_pct,
            'oversizing_pct': ((actual_dc_capacity_kw - system_capacity_kw) /
                              system_capacity_kw * 100),
        }

    def design_complete_system(
        self,
        params: ElectricalDesignParameters
    ) -> Dict:
        """
        Complete electrical system design

        Args:
            params: ElectricalDesignParameters object

        Returns:
            Dictionary with complete system design
        """
        # Extract module parameters
        module = params.module_data
        inverter = params.inverter_data

        # Calculate string size
        string_design = self.calculate_string_size(
            module_voc=module['voc_v'],
            module_vmp=module['vmp_v'],
            module_isc=module['isc_a'],
            module_imp=module['imp_a'],
            inverter_max_voltage=inverter['input_voltage_max_v'],
            inverter_mppt_min=inverter['mppt_voltage_min_v'],
            inverter_mppt_max=inverter['mppt_voltage_max_v'],
            temp_coeff_voc_pct=module.get('temp_coeff_voc_pct', -0.25),
            temp_coeff_vmp_pct=module.get('temp_coeff_pmax_pct', -0.35),
            min_temp_c=params.min_temperature_c,
            max_temp_c=params.max_temperature_c,
            altitude_m=params.altitude_m,
        )

        # Calculate array configuration
        array_config = self.calculate_array_configuration(
            system_capacity_kw=params.system_capacity_kw,
            module_wattage_w=module['wattage_w'],
            modules_per_string=string_design['optimal_modules_in_series'],
            inverter_capacity_kw=inverter['capacity_kw'],
            inverter_num_mppt=inverter['num_mppt'],
            inverter_strings_per_mppt=inverter['strings_per_mppt'],
            dc_ac_ratio=params.dc_ac_ratio,
        )

        # Calculate electrical parameters
        total_dc_current = (array_config['strings_per_inverter'] *
                           string_design['string_imp'])

        total_dc_short_circuit = (array_config['strings_per_inverter'] *
                                 string_design['string_isc'] * 1.25)

        # Power calculations
        string_power_kw = (string_design['optimal_modules_in_series'] *
                          module['wattage_w']) / 1000

        return {
            'string_design': string_design,
            'array_configuration': array_config,
            'electrical_parameters': {
                'string_power_kw': string_power_kw,
                'string_voltage_vmp': string_design['string_vmp_stc'],
                'string_current_imp': string_design['string_imp'],
                'array_voltage_vmp': string_design['string_vmp_stc'],
                'array_current_imp': total_dc_current,
                'max_short_circuit_current_a': total_dc_short_circuit,
                'dc_power_per_inverter_kw': array_config['dc_capacity_kw'] / array_config['num_inverters'],
            },
            'summary': {
                'system_dc_capacity_kw': array_config['dc_capacity_kw'],
                'system_ac_capacity_kw': array_config['ac_capacity_kw'],
                'total_modules': array_config['total_modules'],
                'total_strings': array_config['total_strings'],
                'modules_per_string': string_design['optimal_modules_in_series'],
                'num_inverters': array_config['num_inverters'],
                'dc_ac_ratio': array_config['dc_ac_ratio'],
            },
        }

    def calculate_mismatch_losses(
        self,
        num_modules_series: int,
        num_strings_parallel: int,
        module_tolerance_pct: float = 3.0,
        module_matching_grade: str = "standard"  # "premium", "standard", "poor"
    ) -> Dict:
        """
        Calculate electrical mismatch losses

        Args:
            num_modules_series: Modules in series
            num_strings_parallel: Strings in parallel
            module_tolerance_pct: Module power tolerance
            module_matching_grade: Quality of module matching

        Returns:
            Dictionary with mismatch loss estimates
        """
        # Base mismatch factors
        mismatch_factors = {
            "premium": 0.5,  # ±0.5% loss
            "standard": 1.0,  # ±1.0% loss
            "poor": 2.0,     # ±2.0% loss
        }

        base_mismatch = mismatch_factors.get(module_matching_grade, 1.0)

        # Series mismatch (current mismatch)
        series_mismatch_pct = base_mismatch * np.sqrt(num_modules_series) / 10

        # Parallel mismatch (voltage mismatch)
        parallel_mismatch_pct = base_mismatch * np.sqrt(num_strings_parallel) / 10

        # Total mismatch
        total_mismatch_pct = np.sqrt(series_mismatch_pct**2 + parallel_mismatch_pct**2)

        return {
            'series_mismatch_pct': series_mismatch_pct,
            'parallel_mismatch_pct': parallel_mismatch_pct,
            'total_mismatch_pct': total_mismatch_pct,
            'module_matching_grade': module_matching_grade,
        }

    def calculate_dc_losses(
        self,
        cable_voltage_drop_pct: float = 2.0,
        connector_loss_pct: float = 0.5,
        diode_loss_pct: float = 0.5,
        mismatch_loss_pct: float = 1.0,
        soiling_loss_pct: float = 2.0,
        shading_loss_pct: float = 0.0
    ) -> Dict:
        """
        Calculate total DC side losses

        Args:
            cable_voltage_drop_pct: DC cable losses
            connector_loss_pct: Connector losses
            diode_loss_pct: Blocking diode losses (if used)
            mismatch_loss_pct: Module mismatch losses
            soiling_loss_pct: Soiling losses
            shading_loss_pct: Shading losses

        Returns:
            Dictionary with DC losses breakdown
        """
        losses = {
            'cable_loss_pct': cable_voltage_drop_pct,
            'connector_loss_pct': connector_loss_pct,
            'diode_loss_pct': diode_loss_pct,
            'mismatch_loss_pct': mismatch_loss_pct,
            'soiling_loss_pct': soiling_loss_pct,
            'shading_loss_pct': shading_loss_pct,
        }

        # Calculate total losses (compounding)
        total_efficiency = 1.0
        for loss_pct in losses.values():
            total_efficiency *= (1 - loss_pct / 100)

        total_loss_pct = (1 - total_efficiency) * 100

        return {
            'individual_losses': losses,
            'total_dc_loss_pct': total_loss_pct,
            'dc_efficiency_pct': total_efficiency * 100,
        }

    def calculate_ac_losses(
        self,
        inverter_efficiency_pct: float = 98.5,
        transformer_efficiency_pct: float = 99.0,
        ac_cable_loss_pct: float = 1.0,
        auxiliary_consumption_pct: float = 0.5
    ) -> Dict:
        """
        Calculate total AC side losses

        Args:
            inverter_efficiency_pct: Inverter conversion efficiency
            transformer_efficiency_pct: Transformer efficiency
            ac_cable_loss_pct: AC cable losses
            auxiliary_consumption_pct: Auxiliary power consumption

        Returns:
            Dictionary with AC losses breakdown
        """
        losses = {
            'inverter_loss_pct': 100 - inverter_efficiency_pct,
            'transformer_loss_pct': 100 - transformer_efficiency_pct,
            'ac_cable_loss_pct': ac_cable_loss_pct,
            'auxiliary_loss_pct': auxiliary_consumption_pct,
        }

        # Calculate total efficiency
        total_efficiency = (
            (inverter_efficiency_pct / 100) *
            (transformer_efficiency_pct / 100) *
            (1 - ac_cable_loss_pct / 100) *
            (1 - auxiliary_consumption_pct / 100)
        )

        total_loss_pct = (1 - total_efficiency) * 100

        return {
            'individual_losses': losses,
            'total_ac_loss_pct': total_loss_pct,
            'ac_efficiency_pct': total_efficiency * 100,
        }

    def calculate_system_performance_ratio(
        self,
        dc_losses: Dict,
        ac_losses: Dict,
        temperature_loss_pct: float = 8.0,
        irradiance_loss_pct: float = 3.0,
        degradation_year_1_pct: float = 2.5
    ) -> Dict:
        """
        Calculate overall system performance ratio

        Args:
            dc_losses: DC losses dictionary
            ac_losses: AC losses dictionary
            temperature_loss_pct: Temperature losses
            irradiance_loss_pct: Low irradiance losses
            degradation_year_1_pct: First year degradation

        Returns:
            Dictionary with performance ratio calculation
        """
        # Individual efficiency factors
        dc_efficiency = dc_losses['dc_efficiency_pct'] / 100
        ac_efficiency = ac_losses['ac_efficiency_pct'] / 100
        temp_efficiency = 1 - temperature_loss_pct / 100
        irr_efficiency = 1 - irradiance_loss_pct / 100
        deg_efficiency = 1 - degradation_year_1_pct / 100

        # Overall performance ratio
        performance_ratio = (
            dc_efficiency *
            ac_efficiency *
            temp_efficiency *
            irr_efficiency *
            deg_efficiency
        )

        total_losses_pct = (1 - performance_ratio) * 100

        return {
            'performance_ratio': performance_ratio,
            'performance_ratio_pct': performance_ratio * 100,
            'total_losses_pct': total_losses_pct,
            'loss_breakdown': {
                'dc_losses_pct': dc_losses['total_dc_loss_pct'],
                'ac_losses_pct': ac_losses['total_ac_loss_pct'],
                'temperature_loss_pct': temperature_loss_pct,
                'irradiance_loss_pct': irradiance_loss_pct,
                'degradation_loss_pct': degradation_year_1_pct,
            },
        }

    def validate_design(self, design: Dict) -> Dict:
        """
        Validate electrical design for safety and compliance

        Args:
            design: Complete system design dictionary

        Returns:
            Dictionary with validation results
        """
        issues = []
        warnings = []

        string_design = design['string_design']
        array_config = design['array_configuration']

        # Voltage validation
        if not string_design['voltage_valid']:
            issues.append("String voltage configuration is not compatible with inverter")

        if string_design['voc_safety_margin_pct'] < 10:
            warnings.append(
                f"Low Voc safety margin ({string_design['voc_safety_margin_pct']:.1f}%), "
                "recommend >10%"
            )

        # DC:AC ratio validation
        if array_config['dc_ac_ratio'] < 1.0:
            warnings.append(
                f"DC:AC ratio ({array_config['dc_ac_ratio']:.2f}) is below 1.0, "
                "underutilizing inverter capacity"
            )
        elif array_config['dc_ac_ratio'] > 1.35:
            warnings.append(
                f"DC:AC ratio ({array_config['dc_ac_ratio']:.2f}) is above 1.35, "
                "may cause excessive clipping"
            )

        # MPPT utilization
        if array_config['mppt_utilization_pct'] < 50:
            warnings.append(
                f"Low MPPT utilization ({array_config['mppt_utilization_pct']:.1f}%), "
                "consider different inverter"
            )

        validation_status = "PASS" if len(issues) == 0 else "FAIL"

        return {
            'status': validation_status,
            'issues': issues,
            'warnings': warnings,
            'validated': len(issues) == 0,
        }
