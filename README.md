# Solar PPA Financial Platform

Professional-grade web application for solar PV project development combining:
- Site survey & geospatial analysis
- Shadow analysis & shading loss calculation
- Natural calamities risk assessment
- Weather data integration (multiple APIs)
- Solar potential & generation estimation
- AutoCAD layout design
- **BOS component selection & electrical design** ✅

## SESSION 7: BOS Component Selection System ✅

A comprehensive Balance of System (BOS) component selection and electrical design system for solar PV installations with NEC/IEC compliance.

### Key Features

#### 1. Component Databases (100+ Items)
- **PV Modules**: 25+ modules from Trina, Canadian Solar, Longi, JinkoSolar, Waaree, etc. (330W-670W)
- **Inverters**: 30+ inverters from Sungrow, Huawei, ABB, SMA (0.3kW-3500kW)
- **Cables**: 45+ cable types (DC Solar, AC Power, Earthing) with NEC/IEC specs
- **BOS Components**: DCDB, ACDB, SPDs, mounting structures, monitoring systems

#### 2. Selection Algorithms
- Module selection with area/budget constraints
- Inverter sizing with DC:AC ratio optimization (1.1-1.3)
- Cable sizing per NEC/IEC standards (voltage drop <2-3%)
- Protection device sizing (fuses, MCBs, MCCBs)

#### 3. Electrical Design
- String configuration calculations (temperature-corrected)
- Array layout optimization
- Voltage compatibility verification
- Performance ratio calculations (75-85%)
- 25-year energy degradation modeling

#### 4. BOM Generation
- Automated bill of materials
- Cost breakdown by category
- Excel/CSV export
- CAPEX, LCOE calculations

### Installation

```bash
pip install -r requirements.txt
streamlit run streamlit_app/pages/7_🔌_BOS_Selection.py
```

### Usage Example

```python
from modules.bos_selection.module_database import ModuleDatabase
from modules.bos_selection.inverter_selector import InverterSelector
from modules.bos_selection.electrical_design import ElectricalDesigner

# Select module
module_db = ModuleDatabase()
module, details = module_db.select_best_module(
    capacity_kw=1000,
    available_area_sqm=5000,
    optimization="cost"
)

# Size inverter
inv_selector = InverterSelector()
inverter, inv_details = inv_selector.size_inverter(
    dc_capacity_kw=details['actual_capacity_kw'],
    module_vmp=module['vmp_v'],
    module_voc=module['voc_v'],
    target_dc_ac_ratio=1.2
)

# Generate electrical design
designer = ElectricalDesigner()
design = designer.design_complete_system(params)
```

### Testing

```bash
pytest tests/test_bos_selection.py -v
```

### Technical Standards
- NEC 690.8: Cable and protection sizing
- IEC 62930: DC solar cables
- IEC 60947: Switchgear and protection
- IEC 61643: Surge protection devices

### Project Structure

```
├── modules/bos_selection/      # Core selection modules
├── data/databases/             # Component databases (CSV)
├── streamlit_app/              # Web interface
├── tests/                      # Comprehensive tests
└── requirements.txt            # Dependencies
```
