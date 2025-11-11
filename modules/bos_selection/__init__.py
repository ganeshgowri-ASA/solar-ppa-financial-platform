"""
BOS (Balance of System) Component Selection Module

This module provides comprehensive tools for selecting and sizing solar PV system components
including PV modules, inverters, cables, and other BOS components.

Main Components:
- module_database: PV module selection and filtering
- inverter_selector: Inverter sizing and selection
- cable_sizing: Cable sizing calculations per NEC/IEC standards
- electrical_design: String configuration and electrical calculations
- bom_generator: Bill of Materials generation

Author: Solar PPA Financial Platform
Version: 1.0.0
"""

from pathlib import Path

# Define data paths
DATA_DIR = Path(__file__).parent.parent.parent / "data" / "databases"
PV_MODULES_DB = DATA_DIR / "pv_modules.csv"
INVERTERS_DB = DATA_DIR / "inverters.csv"
CABLES_DB = DATA_DIR / "cables.csv"
BOS_COMPONENTS_DB = DATA_DIR / "bos_components.csv"

# Module version
__version__ = "1.0.0"

# Export key functions (will be populated as modules are created)
__all__ = [
    "ModuleDatabase",
    "InverterSelector",
    "CableSizer",
    "ElectricalDesigner",
    "BOMGenerator",
]
