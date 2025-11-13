"""
Unit Tests for NH3 Database Manager
Tests database operations for NH3 exposure tracking
"""

import unittest
import sys
import os
import tempfile
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.database_manager import NH3DatabaseManager


class TestNH3DatabaseManager(unittest.TestCase):
    """Test NH3DatabaseManager class"""

    def setUp(self):
        """Create a temporary database for testing"""
        self.temp_db = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db')
        self.temp_db_path = self.temp_db.name
        self.temp_db.close()

        self.db = NH3DatabaseManager(self.temp_db_path)

    def tearDown(self):
        """Clean up temporary database"""
        self.db.close()
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def test_database_initialization(self):
        """Test database and table creation"""
        # Check that tables exist
        self.db.cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        tables = [row[0] for row in self.db.cursor.fetchall()]

        expected_tables = [
            'test_sessions',
            'module_samples',
            'nh3_exposure_cycles',
            'measurement_records',
            'test_results',
            'qa_log'
        ]

        for table in expected_tables:
            self.assertIn(table, tables, f"Table {table} not found")

    def test_create_test_session(self):
        """Test creating a test session"""
        session_data = {
            'test_name': 'Test Session 1',
            'test_date': '2024-01-01',
            'operator_name': 'John Doe',
            'facility_location': 'Lab A',
            'standard_version': 'IEC 62716:2013',
            'test_status': 'in_progress'
        }

        session_id = self.db.create_test_session(session_data)
        self.assertIsNotNone(session_id)
        self.assertGreater(session_id, 0)

        # Retrieve the session
        retrieved_session = self.db.get_test_session(session_id)
        self.assertIsNotNone(retrieved_session)
        self.assertEqual(retrieved_session['test_name'], 'Test Session 1')
        self.assertEqual(retrieved_session['operator_name'], 'John Doe')

    def test_add_module_sample(self):
        """Test adding a module sample"""
        # Create session first
        session_id = self.db.create_test_session({
            'test_name': 'Test',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab'
        })

        sample_data = {
            'session_id': session_id,
            'module_serial_number': 'MOD-001',
            'manufacturer': 'SolarCorp',
            'model_number': 'SC-400',
            'technology_type': 'Mono-crystalline Silicon',
            'rated_power_w': 400.0,
            'manufacturing_date': '2023-06-15',
            'initial_voc': 40.5,
            'initial_isc': 10.2,
            'initial_pmax': 400.0,
            'initial_fill_factor': 0.970,
            'visual_inspection_pre': 'No defects'
        }

        sample_id = self.db.add_module_sample(sample_data)
        self.assertIsNotNone(sample_id)
        self.assertGreater(sample_id, 0)

        # Retrieve samples for session
        samples = self.db.get_session_samples(session_id)
        self.assertEqual(len(samples), 1)
        self.assertEqual(samples[0]['module_serial_number'], 'MOD-001')

    def test_add_exposure_cycle(self):
        """Test adding an exposure cycle"""
        # Create session
        session_id = self.db.create_test_session({
            'test_name': 'Test',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab'
        })

        cycle_data = {
            'session_id': session_id,
            'cycle_number': 1,
            'start_datetime': '2024-01-01T08:00:00',
            'end_datetime': '2024-01-02T08:00:00',
            'nh3_concentration_ppm': 500.0,
            'temperature_c': 50.0,
            'relative_humidity_percent': 85.0,
            'chamber_pressure_kpa': 101.325,
            'exposure_duration_hours': 24.0,
            'cycle_status': 'completed',
            'notes': 'First cycle'
        }

        cycle_id = self.db.add_exposure_cycle(cycle_data)
        self.assertIsNotNone(cycle_id)
        self.assertGreater(cycle_id, 0)

        # Retrieve cycles
        cycles = self.db.get_exposure_cycles(session_id)
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0]['cycle_number'], 1)
        self.assertEqual(cycles[0]['nh3_concentration_ppm'], 500.0)

    def test_add_measurement(self):
        """Test adding a measurement record"""
        # Create session and sample
        session_id = self.db.create_test_session({
            'test_name': 'Test',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab'
        })

        sample_id = self.db.add_module_sample({
            'session_id': session_id,
            'module_serial_number': 'MOD-001',
            'manufacturer': 'SolarCorp',
            'model_number': 'SC-400',
            'technology_type': 'Mono-crystalline Silicon',
            'rated_power_w': 400.0,
            'manufacturing_date': '2023-06-15',
            'initial_voc': 40.5,
            'initial_isc': 10.2,
            'initial_pmax': 400.0,
            'initial_fill_factor': 0.970,
            'visual_inspection_pre': 'No defects'
        })

        measurement_data = {
            'sample_id': sample_id,
            'cycle_id': None,
            'measurement_datetime': '2024-01-01T10:00:00',
            'measurement_type': 'initial',
            'voc_v': 40.5,
            'isc_a': 10.2,
            'pmax_w': 400.0,
            'fill_factor': 0.970,
            'degradation_percent': 0.0,
            'visual_defects': None,
            'ir_image_path': None,
            'el_image_path': None,
            'notes': 'Initial measurement'
        }

        measurement_id = self.db.add_measurement(measurement_data)
        self.assertIsNotNone(measurement_id)
        self.assertGreater(measurement_id, 0)

        # Retrieve measurements
        measurements = self.db.get_sample_measurements(sample_id)
        self.assertEqual(len(measurements), 1)
        self.assertEqual(measurements[0]['measurement_type'], 'initial')

    def test_finalize_test_result(self):
        """Test finalizing test results"""
        # Create session and sample
        session_id = self.db.create_test_session({
            'test_name': 'Test',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab'
        })

        sample_id = self.db.add_module_sample({
            'session_id': session_id,
            'module_serial_number': 'MOD-001',
            'manufacturer': 'SolarCorp',
            'model_number': 'SC-400',
            'technology_type': 'Mono-crystalline Silicon',
            'rated_power_w': 400.0,
            'manufacturing_date': '2023-06-15',
            'initial_voc': 40.5,
            'initial_isc': 10.2,
            'initial_pmax': 400.0,
            'initial_fill_factor': 0.970,
            'visual_inspection_pre': 'No defects'
        })

        result_data = {
            'sample_id': sample_id,
            'session_id': session_id,
            'test_completion_date': '2024-02-01',
            'total_exposure_hours': 768.0,
            'final_voc_v': 39.0,
            'final_isc_a': 9.8,
            'final_pmax_w': 385.0,
            'final_fill_factor': 0.950,
            'total_degradation_percent': 3.75,
            'power_degradation_percent': 3.75,
            'pass_fail_status': 'pass',
            'failure_modes': None,
            'visual_inspection_post': 'No significant defects',
            'certifier_name': 'Jane Smith',
            'certification_date': '2024-02-02',
            'certificate_number': 'CERT-2024-001',
            'compliance_notes': 'Meets IEC 62716 requirements'
        }

        result_id = self.db.finalize_test_result(result_data)
        self.assertIsNotNone(result_id)
        self.assertGreater(result_id, 0)

        # Retrieve result
        result = self.db.get_test_result(sample_id)
        self.assertIsNotNone(result)
        self.assertEqual(result['pass_fail_status'], 'pass')
        self.assertEqual(result['power_degradation_percent'], 3.75)

    def test_log_qa_event(self):
        """Test QA event logging"""
        session_id = self.db.create_test_session({
            'test_name': 'Test',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab'
        })

        log_data = {
            'session_id': session_id,
            'log_type': 'data_entry',
            'user_name': 'Test User',
            'action_description': 'Created test session',
            'data_changed': {'test_name': 'Test'},
            'validation_status': 'valid'
        }

        log_id = self.db.log_qa_event(log_data)
        self.assertIsNotNone(log_id)
        self.assertGreater(log_id, 0)

        # Retrieve logs
        logs = self.db.get_qa_log(session_id)
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]['log_type'], 'data_entry')

    def test_update_test_session_status(self):
        """Test updating test session status"""
        session_id = self.db.create_test_session({
            'test_name': 'Test',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab',
            'test_status': 'in_progress'
        })

        # Update status
        self.db.update_test_session_status(session_id, 'completed')

        # Verify update
        session = self.db.get_test_session(session_id)
        self.assertEqual(session['test_status'], 'completed')

    def test_get_statistics(self):
        """Test statistics retrieval"""
        # Create some test data
        session_id = self.db.create_test_session({
            'test_name': 'Test 1',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab'
        })

        sample_id = self.db.add_module_sample({
            'session_id': session_id,
            'module_serial_number': 'MOD-001',
            'manufacturer': 'SolarCorp',
            'model_number': 'SC-400',
            'technology_type': 'Mono-crystalline Silicon',
            'rated_power_w': 400.0,
            'manufacturing_date': '2023-06-15',
            'initial_voc': 40.5,
            'initial_isc': 10.2,
            'initial_pmax': 400.0,
            'initial_fill_factor': 0.970,
            'visual_inspection_pre': 'No defects'
        })

        self.db.add_exposure_cycle({
            'session_id': session_id,
            'cycle_number': 1,
            'start_datetime': '2024-01-01T08:00:00',
            'end_datetime': '2024-01-02T08:00:00',
            'nh3_concentration_ppm': 500.0,
            'temperature_c': 50.0,
            'relative_humidity_percent': 85.0,
            'chamber_pressure_kpa': 101.325,
            'exposure_duration_hours': 24.0,
            'cycle_status': 'completed',
            'notes': None
        })

        self.db.finalize_test_result({
            'sample_id': sample_id,
            'session_id': session_id,
            'test_completion_date': '2024-02-01',
            'total_exposure_hours': 768.0,
            'final_voc_v': 39.0,
            'final_isc_a': 9.8,
            'final_pmax_w': 385.0,
            'final_fill_factor': 0.950,
            'total_degradation_percent': 3.75,
            'power_degradation_percent': 3.75,
            'pass_fail_status': 'pass',
            'failure_modes': None,
            'visual_inspection_post': 'No defects',
            'certifier_name': 'Jane Smith',
            'certification_date': '2024-02-02',
            'certificate_number': 'CERT-001',
            'compliance_notes': 'Pass'
        })

        # Get statistics
        stats = self.db.get_statistics()

        self.assertEqual(stats['total_sessions'], 1)
        self.assertEqual(stats['total_samples'], 1)
        self.assertEqual(stats['total_cycles'], 1)
        self.assertIn('pass', stats['pass_fail'])
        self.assertEqual(stats['pass_fail']['pass'], 1)

    def test_multiple_sessions(self):
        """Test managing multiple test sessions"""
        # Create multiple sessions
        session_ids = []
        for i in range(3):
            session_id = self.db.create_test_session({
                'test_name': f'Test Session {i+1}',
                'test_date': f'2024-01-0{i+1}',
                'operator_name': 'Test User',
                'facility_location': 'Lab A'
            })
            session_ids.append(session_id)

        # Retrieve all sessions
        all_sessions = self.db.get_all_test_sessions()
        self.assertEqual(len(all_sessions), 3)

        # Verify each session is unique
        retrieved_ids = [s['session_id'] for s in all_sessions]
        for sid in session_ids:
            self.assertIn(sid, retrieved_ids)

    def test_data_integrity(self):
        """Test data integrity constraints"""
        # Create session with multiple related records
        session_id = self.db.create_test_session({
            'test_name': 'Test',
            'test_date': '2024-01-01',
            'operator_name': 'Test User',
            'facility_location': 'Lab'
        })

        sample_id = self.db.add_module_sample({
            'session_id': session_id,
            'module_serial_number': 'MOD-001',
            'manufacturer': 'SolarCorp',
            'model_number': 'SC-400',
            'technology_type': 'Mono-crystalline Silicon',
            'rated_power_w': 400.0,
            'manufacturing_date': '2023-06-15',
            'initial_voc': 40.5,
            'initial_isc': 10.2,
            'initial_pmax': 400.0,
            'initial_fill_factor': 0.970,
            'visual_inspection_pre': 'No defects'
        })

        # Verify relationships are maintained
        samples = self.db.get_session_samples(session_id)
        self.assertEqual(len(samples), 1)
        self.assertEqual(samples[0]['session_id'], session_id)
        self.assertEqual(samples[0]['sample_id'], sample_id)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
