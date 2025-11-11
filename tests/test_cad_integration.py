"""
Comprehensive tests for CAD Integration Module.

Tests all major components:
- DXF Handler
- Layout Generator
- Array Optimizer
- String Designer
- Pathway Planner
- Elevation Generator
- CAD Integration (main interface)
"""

import unittest
import sys
import os
from pathlib import Path
import tempfile

# Add modules to path
module_path = Path(__file__).parent.parent / 'modules'
sys.path.insert(0, str(module_path))


class TestCADIntegration(unittest.TestCase):
    """Test CAD Integration main interface."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration import CADIntegration
            self.CADIntegration = CADIntegration
            self.cad_available = True
        except ImportError:
            self.cad_available = False
            self.skipTest("CAD Integration not available")

        self.config = {
            'module_dimensions': {
                'length': 2.0,
                'width': 1.0,
                'thickness': 0.04
            },
            'tilt_angle': 15.0,
            'row_spacing_gcr': 0.4,
            'orientation': 'landscape',
            'string_configuration': {
                'modules_per_string': 20,
                'strings_per_inverter': 10
            },
            'setback_distances': {
                'perimeter': 5.0,
                'internal_pathway': 3.0
            }
        }

        self.site_boundary = [
            (0, 0),
            (100, 0),
            (100, 150),
            (0, 150)
        ]

    def test_initialization(self):
        """Test CAD Integration initialization."""
        cad = self.CADIntegration(self.config)
        self.assertIsNotNone(cad)
        self.assertEqual(cad.config['tilt_angle'], 15.0)

    def test_default_config(self):
        """Test default configuration."""
        cad = self.CADIntegration()
        self.assertIsNotNone(cad.config)
        self.assertIn('module_dimensions', cad.config)

    def test_generate_layout(self):
        """Test layout generation."""
        cad = self.CADIntegration(self.config)
        layout = cad.generate_layout(self.site_boundary)

        self.assertIsNotNone(layout)
        self.assertIn('modules', layout)
        self.assertIn('strings', layout)
        self.assertIn('pathways', layout)
        self.assertIn('statistics', layout)

        # Check that modules were generated
        self.assertGreater(len(layout['modules']), 0)


class TestLayoutGenerator(unittest.TestCase):
    """Test Layout Generator component."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration.layout_generator import LayoutGenerator
            self.LayoutGenerator = LayoutGenerator
        except ImportError:
            self.skipTest("Layout Generator not available")

        self.config = {
            'module_dimensions': {'length': 2.0, 'width': 1.0, 'thickness': 0.04},
            'tilt_angle': 15.0,
            'row_spacing_gcr': 0.4,
            'orientation': 'landscape',
            'setback_distances': {'perimeter': 5.0}
        }

        self.site_boundary = [(0, 0), (100, 0), (100, 150), (0, 150)]

    def test_initialization(self):
        """Test Layout Generator initialization."""
        generator = self.LayoutGenerator(self.config)
        self.assertIsNotNone(generator)
        self.assertEqual(generator.tilt_angle, 15.0)

    def test_generate_layout(self):
        """Test layout generation."""
        generator = self.LayoutGenerator(self.config)
        layout = generator.generate(self.site_boundary)

        self.assertIsNotNone(layout)
        self.assertIn('modules', layout)
        self.assertIn('rows', layout)
        self.assertIn('total_capacity_kw', layout)
        self.assertGreater(layout['module_count'], 0)

    def test_oriented_dimensions(self):
        """Test module orientation dimensions."""
        generator = self.LayoutGenerator(self.config)
        width, length = generator._get_oriented_dimensions()

        # Landscape orientation
        self.assertEqual(width, 2.0)
        self.assertEqual(length, 1.0)

    def test_row_spacing_calculation(self):
        """Test row spacing calculation."""
        generator = self.LayoutGenerator(self.config)
        spacing = generator._calculate_row_spacing(2.0)

        self.assertGreater(spacing, 0)
        # GCR = projected_length / spacing
        # spacing should be greater than module length
        self.assertGreater(spacing, 2.0)


class TestArrayOptimizer(unittest.TestCase):
    """Test Array Optimizer component."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration.array_optimizer import ArrayOptimizer
            from cad_integration.layout_generator import LayoutGenerator
            self.ArrayOptimizer = ArrayOptimizer
            self.LayoutGenerator = LayoutGenerator
        except ImportError:
            self.skipTest("Array Optimizer not available")

        self.config = {
            'module_dimensions': {'length': 2.0, 'width': 1.0},
            'tilt_angle': 15.0,
            'row_spacing_gcr': 0.4
        }

        # Generate a test layout
        generator = self.LayoutGenerator(self.config)
        self.layout = generator.generate([(0, 0), (100, 0), (100, 150), (0, 150)])

    def test_initialization(self):
        """Test Array Optimizer initialization."""
        optimizer = self.ArrayOptimizer(self.config)
        self.assertIsNotNone(optimizer)

    def test_optimize_layout(self):
        """Test layout optimization."""
        optimizer = self.ArrayOptimizer(self.config)
        optimized = optimizer.optimize(self.layout)

        self.assertIsNotNone(optimized)
        self.assertIn('optimization_metrics', optimized)

    def test_gcr_calculation(self):
        """Test GCR calculation."""
        optimizer = self.ArrayOptimizer(self.config)
        gcr = optimizer._calculate_current_gcr(self.layout)

        self.assertGreaterEqual(gcr, 0.0)
        self.assertLessEqual(gcr, 1.0)

    def test_optimal_tilt_angle(self):
        """Test optimal tilt angle calculation."""
        optimizer = self.ArrayOptimizer(self.config)

        # Test for 30° latitude
        tilt = optimizer.calculate_optimal_tilt_angle(30.0, 'fixed')
        self.assertEqual(tilt, 30.0)  # Fixed tilt = latitude

        # Test for tracker
        tilt = optimizer.calculate_optimal_tilt_angle(30.0, 'tracker')
        self.assertEqual(tilt, 0.0)  # Trackers at 0°


class TestStringDesigner(unittest.TestCase):
    """Test String Designer component."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration.string_designer import StringDesigner
            from cad_integration.layout_generator import LayoutGenerator
            self.StringDesigner = StringDesigner
            self.LayoutGenerator = LayoutGenerator
        except ImportError:
            self.skipTest("String Designer not available")

        self.config = {
            'module_dimensions': {'length': 2.0, 'width': 1.0},
            'tilt_angle': 15.0,
            'row_spacing_gcr': 0.4,
            'string_configuration': {
                'modules_per_string': 20,
                'strings_per_inverter': 10
            },
            'module_voltage_voc': 48.0,
            'module_current_isc': 10.0,
            'module_power_kw': 0.4
        }

        # Generate a test layout
        generator = self.LayoutGenerator(self.config)
        self.layout = generator.generate([(0, 0), (100, 0), (100, 150), (0, 150)])

    def test_initialization(self):
        """Test String Designer initialization."""
        designer = self.StringDesigner(self.config)
        self.assertIsNotNone(designer)
        self.assertEqual(designer.modules_per_string, 20)

    def test_design_strings(self):
        """Test string design."""
        designer = self.StringDesigner(self.config)
        string_design = designer.design_strings(self.layout)

        self.assertIsNotNone(string_design)
        self.assertIn('strings', string_design)
        self.assertIn('inverters', string_design)
        self.assertIn('cables', string_design)
        self.assertIn('electrical_params', string_design)

    def test_electrical_parameters(self):
        """Test electrical parameter calculations."""
        designer = self.StringDesigner(self.config)
        string_design = designer.design_strings(self.layout)

        elec_params = string_design['electrical_params']

        self.assertGreater(elec_params['total_dc_power_kw'], 0)
        self.assertGreater(elec_params['total_ac_power_kw'], 0)
        self.assertGreaterEqual(elec_params['system_efficiency'], 0.9)
        self.assertLessEqual(elec_params['system_efficiency'], 1.0)

    def test_bom_generation(self):
        """Test Bill of Materials generation."""
        designer = self.StringDesigner(self.config)
        string_design = designer.design_strings(self.layout)
        bom = designer.generate_bill_of_materials(string_design)

        self.assertIsNotNone(bom)
        self.assertIn('modules', bom)
        self.assertIn('inverters', bom)
        self.assertIn('dc_cables', bom)


class TestPathwayPlanner(unittest.TestCase):
    """Test Pathway Planner component."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration.pathway_planner import PathwayPlanner
            from cad_integration.layout_generator import LayoutGenerator
            self.PathwayPlanner = PathwayPlanner
            self.LayoutGenerator = LayoutGenerator
        except ImportError:
            self.skipTest("Pathway Planner not available")

        self.config = {
            'module_dimensions': {'length': 2.0, 'width': 1.0},
            'tilt_angle': 15.0,
            'row_spacing_gcr': 0.4,
            'setback_distances': {'perimeter': 5.0, 'internal_pathway': 3.0}
        }

        self.site_boundary = [(0, 0), (100, 0), (100, 150), (0, 150)]

        # Generate a test layout
        generator = self.LayoutGenerator(self.config)
        self.layout = generator.generate(self.site_boundary)

    def test_initialization(self):
        """Test Pathway Planner initialization."""
        planner = self.PathwayPlanner(self.config)
        self.assertIsNotNone(planner)
        self.assertEqual(planner.perimeter_setback, 5.0)

    def test_plan_pathways(self):
        """Test pathway planning."""
        planner = self.PathwayPlanner(self.config)
        pathways = planner.plan_pathways(self.layout, self.site_boundary)

        self.assertIsNotNone(pathways)
        self.assertIn('paths', pathways)
        self.assertIn('compliance', pathways)
        self.assertIn('setback_zones', pathways)

    def test_fire_code_compliance(self):
        """Test fire code compliance verification."""
        planner = self.PathwayPlanner(self.config)
        pathways = planner.plan_pathways(self.layout, self.site_boundary)

        compliance = pathways['compliance']

        self.assertIsNotNone(compliance)
        self.assertIn('compliant', compliance)
        self.assertIn('requirements_met', compliance)

    def test_pathway_cost_calculation(self):
        """Test pathway cost calculation."""
        planner = self.PathwayPlanner(self.config)
        pathways = planner.plan_pathways(self.layout, self.site_boundary)

        cost_data = planner.calculate_pathway_cost(pathways['paths'], 50.0)

        self.assertIsNotNone(cost_data)
        self.assertIn('total_cost', cost_data)
        self.assertGreaterEqual(cost_data['total_cost'], 0)


class TestElevationGenerator(unittest.TestCase):
    """Test Elevation Generator component."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration.elevation_generator import ElevationGenerator
            from cad_integration.layout_generator import LayoutGenerator
            self.ElevationGenerator = ElevationGenerator
            self.LayoutGenerator = LayoutGenerator
        except ImportError:
            self.skipTest("Elevation Generator not available")

        self.config = {
            'module_dimensions': {'length': 2.0, 'width': 1.0, 'thickness': 0.04},
            'tilt_angle': 15.0,
            'row_spacing_gcr': 0.4
        }

        # Generate a test layout
        generator = self.LayoutGenerator(self.config)
        self.layout = generator.generate([(0, 0), (100, 0), (100, 150), (0, 150)])

    def test_initialization(self):
        """Test Elevation Generator initialization."""
        gen = self.ElevationGenerator(self.config)
        self.assertIsNotNone(gen)
        self.assertEqual(gen.tilt_angle, 15.0)

    def test_generate_elevations(self):
        """Test elevation view generation."""
        gen = self.ElevationGenerator(self.config)
        elevations = gen.generate_elevations(self.layout)

        self.assertIsNotNone(elevations)
        self.assertIn('front_elevation', elevations)
        self.assertIn('side_elevation', elevations)
        self.assertIn('section', elevations)

    def test_single_line_diagram(self):
        """Test single line diagram generation."""
        gen = self.ElevationGenerator(self.config)
        sld = gen.generate_single_line_diagram(self.layout)

        self.assertIsNotNone(sld)
        self.assertIn('components', sld)
        self.assertIn('connections', sld)
        self.assertIn('summary', sld)

    def test_drawing_package_export(self):
        """Test complete drawing package export."""
        gen = self.ElevationGenerator(self.config)
        package = gen.export_drawing_package(self.layout)

        self.assertIsNotNone(package)
        self.assertIn('project_title', package)
        self.assertIn('drawing_set', package)


class TestDXFHandler(unittest.TestCase):
    """Test DXF Handler component."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration.dxf_handler import DXFHandler
            self.DXFHandler = DXFHandler
            self.dxf_available = True
        except ImportError:
            self.dxf_available = False
            self.skipTest("DXF Handler not available")

    def test_initialization(self):
        """Test DXF Handler initialization."""
        handler = self.DXFHandler()
        self.assertIsNotNone(handler)

    def test_create_document(self):
        """Test DXF document creation."""
        handler = self.DXFHandler()
        doc = handler.create_document()

        self.assertIsNotNone(doc)

    def test_layers_created(self):
        """Test that standard layers are created."""
        handler = self.DXFHandler()
        doc = handler.create_document()

        # Check that layers exist
        layer_names = [layer.dxf.name for layer in doc.layers]

        expected_layers = ['SITE_BOUNDARY', 'MODULES', 'STRINGS', 'PATHWAYS']
        for layer in expected_layers:
            self.assertIn(layer, layer_names)

    def test_save_document(self):
        """Test DXF document saving."""
        handler = self.DXFHandler()
        doc = handler.create_document()

        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix='.dxf', delete=False) as tmp:
            tmp_path = tmp.name

        try:
            saved_path = handler.save_document(doc, tmp_path)
            self.assertEqual(saved_path, tmp_path)
            self.assertTrue(os.path.exists(tmp_path))
        finally:
            # Clean up
            if os.path.exists(tmp_path):
                os.remove(tmp_path)


class TestIntegrationWorkflow(unittest.TestCase):
    """Test complete workflow integration."""

    def setUp(self):
        """Set up test fixtures."""
        try:
            from cad_integration import CADIntegration
            self.CADIntegration = CADIntegration
        except ImportError:
            self.skipTest("CAD Integration not available")

        self.config = {
            'module_dimensions': {'length': 2.0, 'width': 1.0, 'thickness': 0.04},
            'module_power_kw': 0.4,
            'tilt_angle': 15.0,
            'row_spacing_gcr': 0.4,
            'orientation': 'landscape',
            'string_configuration': {
                'modules_per_string': 20,
                'strings_per_inverter': 10
            },
            'setback_distances': {'perimeter': 5.0, 'internal_pathway': 3.0}
        }

        self.site_boundary = [(0, 0), (100, 0), (100, 150), (0, 150)]

    def test_complete_workflow(self):
        """Test complete CAD workflow from layout to export."""
        cad = self.CADIntegration(self.config)

        # 1. Generate layout
        layout = cad.generate_layout(self.site_boundary)
        self.assertIsNotNone(layout)
        self.assertGreater(len(layout['modules']), 0)

        # 2. Verify statistics
        stats = layout['statistics']
        self.assertGreater(stats['module_count'], 0)
        self.assertGreater(stats['total_dc_capacity_kw'], 0)

        # 3. Check electrical design
        self.assertIn('strings', layout)
        strings = layout['strings']
        self.assertIn('strings', strings)
        self.assertIn('inverters', strings)

        # 4. Check pathways
        self.assertIn('pathways', layout)
        pathways = layout['pathways']
        self.assertIn('compliance', pathways)

        # 5. Test DXF export
        with tempfile.NamedTemporaryFile(suffix='.dxf', delete=False) as tmp:
            tmp_path = tmp.name

        try:
            exported_path = cad.export_to_dxf(
                layout,
                tmp_path,
                include_elevations=True,
                include_sld=True
            )
            self.assertTrue(os.path.exists(exported_path))
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
