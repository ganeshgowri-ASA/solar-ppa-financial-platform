"""
Comprehensive Tests for BOS Selection System

Tests all components of the BOS selection system including:
- Module database and selection
- Inverter sizing
- Cable sizing
- Electrical design
- BOM generation
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add modules to path
sys.path.append(str(Path(__file__).parent.parent))

from modules.bos_selection.module_database import (
    ModuleDatabase, ModuleSelectionCriteria, calculate_temperature_adjusted_power
)
from modules.bos_selection.inverter_selector import (
    InverterSelector, InverterSelectionCriteria
)
from modules.bos_selection.cable_sizing import (
    CableSizer, CableSizingParameters
)
from modules.bos_selection.electrical_design import (
    ElectricalDesigner, ElectricalDesignParameters
)
from modules.bos_selection.bom_generator import (
    BOMGenerator, calculate_system_costs
)


class TestModuleDatabase:
    """Test suite for ModuleDatabase"""

    def setup_method(self):
        """Setup test fixtures"""
        self.module_db = ModuleDatabase()

    def test_database_loads(self):
        """Test that module database loads successfully"""
        df = self.module_db.get_all_modules()
        assert len(df) > 0
        assert 'manufacturer' in df.columns
        assert 'wattage_w' in df.columns

    def test_get_statistics(self):
        """Test database statistics"""
        stats = self.module_db.get_statistics()
        assert 'total_modules' in stats
        assert stats['total_modules'] > 0
        assert 'wattage_range' in stats
        assert stats['wattage_range']['max'] > stats['wattage_range']['min']

    def test_filter_modules(self):
        """Test module filtering"""
        criteria = ModuleSelectionCriteria(
            min_wattage=500,
            max_wattage=700,
            min_efficiency=20.0,
            technology=["Mono PERC"]
        )

        filtered = self.module_db.filter_modules(criteria)
        assert len(filtered) > 0
        assert all(filtered['wattage_w'] >= 500)
        assert all(filtered['wattage_w'] <= 700)
        assert all(filtered['efficiency_pct'] >= 20.0)

    def test_select_best_module(self):
        """Test best module selection"""
        criteria = ModuleSelectionCriteria(
            min_efficiency=19.0,
            technology=["Mono PERC"]
        )

        module, details = self.module_db.select_best_module(
            capacity_kw=1000,
            available_area_sqm=5000,
            budget_inr=20000000,
            criteria=criteria,
            optimization="cost"
        )

        assert module is not None
        assert 'modules_needed' in details
        assert details['modules_needed'] > 0
        assert details['total_area_sqm'] <= 5000
        assert details['total_cost_inr'] <= 20000000

    def test_compare_modules(self):
        """Test module comparison"""
        all_modules = self.module_db.get_all_modules()
        models = all_modules['model'].head(3).tolist()

        comparison = self.module_db.compare_modules(models)
        assert len(comparison) == 3
        assert 'power_density_w_per_sqm' in comparison.columns

    def test_calculate_lifetime_energy(self):
        """Test lifetime energy calculation"""
        all_modules = self.module_db.get_all_modules()
        module = all_modules.iloc[0]

        lifetime = self.module_db.calculate_lifetime_energy(
            module=module,
            system_capacity_kw=1000,
            annual_irradiation_kwh_m2=1900,
            performance_ratio=0.80,
            years=25
        )

        assert 'total_energy_kwh' in lifetime
        assert lifetime['total_energy_kwh'] > 0
        assert len(lifetime['yearly_energy_kwh']) == 25
        assert lifetime['year_1_energy_kwh'] > lifetime['year_25_energy_kwh']

    def test_temperature_adjusted_power(self):
        """Test temperature adjustment calculation"""
        all_modules = self.module_db.get_all_modules()
        module = all_modules.iloc[0]

        # At 25°C (STC), power should be nominal
        power_stc = calculate_temperature_adjusted_power(module, 25)
        assert abs(power_stc - module['wattage_w']) < 1.0

        # At higher temp, power should be lower
        power_hot = calculate_temperature_adjusted_power(module, 70)
        assert power_hot < module['wattage_w']


class TestInverterSelector:
    """Test suite for InverterSelector"""

    def setup_method(self):
        """Setup test fixtures"""
        self.inverter_selector = InverterSelector()

    def test_database_loads(self):
        """Test that inverter database loads successfully"""
        df = self.inverter_selector.get_all_inverters()
        assert len(df) > 0
        assert 'manufacturer' in df.columns
        assert 'capacity_kw' in df.columns

    def test_get_statistics(self):
        """Test database statistics"""
        stats = self.inverter_selector.get_statistics()
        assert 'total_inverters' in stats
        assert stats['total_inverters'] > 0

    def test_filter_inverters(self):
        """Test inverter filtering"""
        criteria = InverterSelectionCriteria(
            inverter_type=["String", "Central"],
            min_efficiency=98.0,
            min_capacity_kw=50
        )

        filtered = self.inverter_selector.filter_inverters(criteria)
        assert len(filtered) > 0
        assert all(filtered['efficiency_pct'] >= 98.0)
        assert all(filtered['capacity_kw'] >= 50)

    def test_size_inverter(self):
        """Test inverter sizing"""
        criteria = InverterSelectionCriteria(
            inverter_type=["Central"],
            min_efficiency=98.0
        )

        inverter, details = self.inverter_selector.size_inverter(
            dc_capacity_kw=1200,
            module_vmp=41.5,
            module_voc=49.6,
            target_dc_ac_ratio=1.2,
            criteria=criteria,
            optimization="cost"
        )

        assert inverter is not None
        assert 'dc_ac_ratio' in details
        assert 1.1 <= details['dc_ac_ratio'] <= 1.3

    def test_check_voltage_compatibility(self):
        """Test voltage compatibility check"""
        all_inverters = self.inverter_selector.get_all_inverters()
        inverter = all_inverters.iloc[0]

        compatibility = self.inverter_selector.check_voltage_compatibility(
            inverter=inverter,
            module_voc=49.6,
            module_vmp=41.5,
            modules_in_series=24,
            temp_coeff_voc=-0.0026,
            min_temp_c=0,
            max_temp_c=70
        )

        assert 'compatible' in compatibility
        assert 'voc_compatible' in compatibility
        assert 'mppt_compatible' in compatibility

    def test_calculate_optimal_dc_ac_ratio(self):
        """Test DC:AC ratio calculation"""
        ratio = self.inverter_selector.calculate_optimal_dc_ac_ratio(
            latitude=20.0,
            tilt_angle=20,
            module_degradation=0.5,
            ac_limit_hours=100
        )

        assert 1.05 <= ratio <= 1.35


class TestCableSizer:
    """Test suite for CableSizer"""

    def setup_method(self):
        """Setup test fixtures"""
        self.cable_sizer = CableSizer()

    def test_database_loads(self):
        """Test that cable database loads successfully"""
        df = self.cable_sizer.get_all_cables()
        assert len(df) > 0
        assert 'cable_type' in df.columns
        assert 'size_sq_mm' in df.columns

    def test_size_dc_string_cable(self):
        """Test DC string cable sizing"""
        cable, details = self.cable_sizer.size_dc_string_cable(
            string_current_a=13.5,
            string_voltage_v=990,
            cable_length_m=50,
            max_voltage_drop_pct=2.0
        )

        assert cable is not None
        assert details['voltage_drop_pct'] <= 2.0
        assert details['current_capacity_a'] >= details['required_current_a']

    def test_size_ac_cable(self):
        """Test AC cable sizing"""
        cable, details = self.cable_sizer.size_ac_cable(
            ac_current_a=145,
            ac_voltage_v=400,
            cable_length_m=100,
            installation_method="Conduit",
            max_voltage_drop_pct=3.0,
            conductor_material="Copper"
        )

        assert cable is not None
        assert details['voltage_drop_pct'] <= 3.0

    def test_size_earthing_cable(self):
        """Test earthing cable sizing"""
        cable, details = self.cable_sizer.size_earthing_cable(
            fault_current_a=1000,
            clearing_time_s=3.0
        )

        assert cable is not None
        assert 'min_area_sq_mm' in details
        assert details['selected_size_sq_mm'] >= details['min_area_sq_mm']

    def test_calculate_short_circuit_current(self):
        """Test short circuit current calculation"""
        isc = self.cable_sizer.calculate_short_circuit_current(
            num_modules_parallel=10,
            module_isc_a=13.85,
            irradiance_factor=1.25
        )

        assert isc > 0
        assert isc == 10 * 13.85 * 1.25

    def test_size_protection(self):
        """Test protection device sizing"""
        protection = self.cable_sizer.size_protection(
            continuous_current_a=100,
            max_short_circuit_current_a=1500,
            protection_type="fuse"
        )

        assert 'selected_rating_a' in protection
        assert protection['selected_rating_a'] >= protection['min_rating_a']


class TestElectricalDesigner:
    """Test suite for ElectricalDesigner"""

    def setup_method(self):
        """Setup test fixtures"""
        self.designer = ElectricalDesigner()

    def test_calculate_string_size(self):
        """Test string size calculation"""
        string_design = self.designer.calculate_string_size(
            module_voc=49.6,
            module_vmp=41.5,
            module_isc=13.85,
            module_imp=13.13,
            inverter_max_voltage=1500,
            inverter_mppt_min=600,
            inverter_mppt_max=1400,
            temp_coeff_voc_pct=-0.26,
            temp_coeff_vmp_pct=-0.35,
            min_temp_c=0,
            max_temp_c=70
        )

        assert 'optimal_modules_in_series' in string_design
        assert string_design['optimal_modules_in_series'] > 0
        assert string_design['voltage_valid'] is True

    def test_calculate_array_configuration(self):
        """Test array configuration calculation"""
        array_config = self.designer.calculate_array_configuration(
            system_capacity_kw=1000,
            module_wattage_w=545,
            modules_per_string=24,
            inverter_capacity_kw=100,
            inverter_num_mppt=10,
            inverter_strings_per_mppt=2,
            dc_ac_ratio=1.2
        )

        assert 'total_modules' in array_config
        assert 'total_strings' in array_config
        assert 'num_inverters' in array_config
        assert array_config['dc_ac_ratio'] >= 1.0

    def test_design_complete_system(self):
        """Test complete system design"""
        params = ElectricalDesignParameters(
            system_capacity_kw=1000,
            module_data={
                'voc_v': 49.6,
                'vmp_v': 41.5,
                'isc_a': 13.85,
                'imp_a': 13.13,
                'wattage_w': 545,
                'temp_coeff_voc_pct': -0.26,
                'temp_coeff_pmax_pct': -0.35,
            },
            inverter_data={
                'capacity_kw': 100,
                'input_voltage_max_v': 1500,
                'mppt_voltage_min_v': 600,
                'mppt_voltage_max_v': 1400,
                'num_mppt': 10,
                'strings_per_mppt': 2,
            },
            min_temperature_c=5,
            max_temperature_c=65,
            altitude_m=300,
            dc_ac_ratio=1.2,
        )

        design = self.designer.design_complete_system(params)

        assert 'string_design' in design
        assert 'array_configuration' in design
        assert 'electrical_parameters' in design
        assert 'summary' in design

    def test_calculate_dc_losses(self):
        """Test DC losses calculation"""
        dc_losses = self.designer.calculate_dc_losses(
            cable_voltage_drop_pct=2.0,
            connector_loss_pct=0.5,
            mismatch_loss_pct=1.0
        )

        assert 'total_dc_loss_pct' in dc_losses
        assert 'dc_efficiency_pct' in dc_losses
        assert dc_losses['dc_efficiency_pct'] < 100

    def test_calculate_ac_losses(self):
        """Test AC losses calculation"""
        ac_losses = self.designer.calculate_ac_losses(
            inverter_efficiency_pct=98.5,
            transformer_efficiency_pct=99.0,
            ac_cable_loss_pct=1.0
        )

        assert 'total_ac_loss_pct' in ac_losses
        assert 'ac_efficiency_pct' in ac_losses

    def test_calculate_performance_ratio(self):
        """Test performance ratio calculation"""
        dc_losses = self.designer.calculate_dc_losses()
        ac_losses = self.designer.calculate_ac_losses()

        pr = self.designer.calculate_performance_ratio(dc_losses, ac_losses)

        assert 'performance_ratio' in pr
        assert 0 < pr['performance_ratio'] < 1
        assert 'total_losses_pct' in pr

    def test_validate_design(self):
        """Test design validation"""
        # Create a sample design
        params = ElectricalDesignParameters(
            system_capacity_kw=100,
            module_data={
                'voc_v': 49.6,
                'vmp_v': 41.5,
                'isc_a': 13.85,
                'imp_a': 13.13,
                'wattage_w': 545,
                'temp_coeff_voc_pct': -0.26,
                'temp_coeff_pmax_pct': -0.35,
            },
            inverter_data={
                'capacity_kw': 100,
                'input_voltage_max_v': 1500,
                'mppt_voltage_min_v': 600,
                'mppt_voltage_max_v': 1400,
                'num_mppt': 10,
                'strings_per_mppt': 2,
            },
        )

        design = self.designer.design_complete_system(params)
        validation = self.designer.validate_design(design)

        assert 'status' in validation
        assert 'validated' in validation
        assert 'issues' in validation
        assert 'warnings' in validation


class TestBOMGenerator:
    """Test suite for BOMGenerator"""

    def setup_method(self):
        """Setup test fixtures"""
        self.bom_gen = BOMGenerator()

    def test_initialization(self):
        """Test BOM generator initialization"""
        assert self.bom_gen is not None
        assert len(self.bom_gen.bom_items) == 0

    def test_add_custom_item(self):
        """Test adding custom item"""
        self.bom_gen.add_custom_item(
            category="Test",
            item="Test Item",
            specification="Test Spec",
            unit="Nos",
            quantity=10,
            unit_cost=1000
        )

        df = self.bom_gen.get_bom_dataframe()
        assert len(df) == 1
        assert df.iloc[0]['total_cost_inr'] == 10000

    def test_add_mounting_structure(self):
        """Test adding mounting structure"""
        self.bom_gen.add_mounting_structure(
            system_capacity_kw=1000,
            structure_type="Fixed Tilt-Ground",
            cost_per_kw=4500
        )

        df = self.bom_gen.get_bom_dataframe()
        assert len(df) == 1
        assert df.iloc[0]['category'] == 'Mounting Structure'

    def test_get_cost_summary(self):
        """Test cost summary generation"""
        # Add some items
        self.bom_gen.add_custom_item("Cat1", "Item1", "Spec1", "Nos", 10, 1000)
        self.bom_gen.add_custom_item("Cat2", "Item2", "Spec2", "Nos", 5, 2000)

        summary = self.bom_gen.get_cost_summary()

        assert 'total_cost_inr' in summary
        assert summary['total_cost_inr'] == 20000
        assert 'category_costs' in summary
        assert len(summary['category_costs']) == 2

    def test_clear_bom(self):
        """Test clearing BOM"""
        self.bom_gen.add_custom_item("Test", "Item", "Spec", "Nos", 1, 100)
        self.bom_gen.clear_bom()

        df = self.bom_gen.get_bom_dataframe()
        assert len(df) == 0


class TestIntegration:
    """Integration tests for complete workflow"""

    def test_complete_workflow(self):
        """Test complete BOS selection workflow"""
        # 1. Select module
        module_db = ModuleDatabase()
        criteria = ModuleSelectionCriteria(
            min_efficiency=20.0,
            technology=["Mono PERC"]
        )

        module, module_details = module_db.select_best_module(
            capacity_kw=1000,
            available_area_sqm=5000,
            criteria=criteria,
            optimization="cost"
        )

        assert module is not None

        # 2. Select inverter
        inv_selector = InverterSelector()
        inv_criteria = InverterSelectionCriteria(
            inverter_type=["Central"],
            min_efficiency=98.0
        )

        inverter, inv_details = inv_selector.size_inverter(
            dc_capacity_kw=module_details['actual_capacity_kw'],
            module_vmp=module['vmp_v'],
            module_voc=module['voc_v'],
            criteria=inv_criteria
        )

        assert inverter is not None

        # 3. Design electrical system
        designer = ElectricalDesigner()
        params = ElectricalDesignParameters(
            system_capacity_kw=1000,
            module_data={
                'voc_v': module['voc_v'],
                'vmp_v': module['vmp_v'],
                'isc_a': module['isc_a'],
                'imp_a': module['imp_a'],
                'wattage_w': module['wattage_w'],
                'temp_coeff_voc_pct': module['temp_coeff_voc_pct'],
                'temp_coeff_pmax_pct': module['temp_coeff_pmax_pct'],
            },
            inverter_data={
                'capacity_kw': inverter['capacity_kw'],
                'input_voltage_max_v': inverter['input_voltage_max_v'],
                'mppt_voltage_min_v': inverter['mppt_voltage_min_v'],
                'mppt_voltage_max_v': inverter['mppt_voltage_max_v'],
                'num_mppt': inverter['num_mppt'],
                'strings_per_mppt': inverter['strings_per_mppt'],
            },
        )

        design = designer.design_complete_system(params)
        assert design is not None

        # 4. Generate BOM
        bom_gen = BOMGenerator()
        bom_df = bom_gen.generate_standard_bom(
            system_design=design,
            module_data=module,
            inverter_data=inverter,
            cable_sizing={'dc_string_cable_length_m': 50}
        )

        assert len(bom_df) > 0

        # 5. Get cost summary
        summary = bom_gen.get_cost_summary()
        assert summary['total_cost_inr'] > 0

        # 6. Calculate system costs
        system_costs = calculate_system_costs(
            summary,
            design['summary']['system_dc_capacity_kw']
        )

        assert 'total_capex_inr' in system_costs
        assert 'cost_per_kw_inr' in system_costs


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
