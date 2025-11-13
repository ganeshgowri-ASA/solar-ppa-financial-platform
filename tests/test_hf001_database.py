"""
Unit Tests for HF-001 Database Module
Tests database operations, traceability, and data persistence
"""

import pytest
import sys
from pathlib import Path
import tempfile
import os
from datetime import datetime

# Add protocols to path
protocols_path = Path(__file__).parent.parent / 'protocols' / 'hf-001'
sys.path.insert(0, str(protocols_path))

from database import HF001Database


class TestHF001Database:
    """Test suite for HF001Database class"""

    @pytest.fixture
    def temp_db(self):
        """Create temporary database for testing"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
            db_path = f.name

        db = HF001Database(db_path)
        yield db
        db.close()

        # Cleanup
        if os.path.exists(db_path):
            os.unlink(db_path)

    @pytest.fixture
    def sample_test_data(self):
        """Sample test data"""
        return {
            'test_id': 'HF001-20250101-120000',
            'module_info': {
                'serial_number': 'TEST-001',
                'manufacturer': 'TestCorp',
                'model': 'TC-400',
                'rated_power': 400,
                'technology': 'mono-si',
                'dimensions': {
                    'length_mm': 1722,
                    'width_mm': 1134,
                    'thickness_mm': 30
                }
            },
            'test_parameters': {
                'num_cycles': 10,
                'temp_min': -40,
                'temp_max': 85,
                'humidity_max': 85
            },
            'test_result': {
                'operator': 'Test Operator'
            }
        }

    def test_database_initialization(self, temp_db):
        """Test database initializes with correct schema"""
        assert temp_db.conn is not None
        assert temp_db.cursor is not None

        # Check tables exist
        temp_db.cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        tables = [row[0] for row in temp_db.cursor.fetchall()]

        expected_tables = ['tests', 'modules', 'cycles', 'measurements', 'inspections', 'audit_log']
        for table in expected_tables:
            assert table in tables

    def test_create_test(self, temp_db, sample_test_data):
        """Test creating a new test record"""
        test_id = temp_db.create_test(sample_test_data)

        assert test_id is not None
        assert test_id.startswith('HF001-')

        # Verify test was created
        temp_db.cursor.execute("SELECT * FROM tests WHERE test_id = ?", (test_id,))
        row = temp_db.cursor.fetchone()

        assert row is not None
        assert row['module_serial'] == 'TEST-001'
        assert row['manufacturer'] == 'TestCorp'
        assert row['model'] == 'TC-400'
        assert row['status'] == 'in_progress'
        assert row['pass_fail'] == 'pending'

    def test_create_test_auto_id(self, temp_db, sample_test_data):
        """Test auto-generation of test ID"""
        # Remove test_id from data
        data = sample_test_data.copy()
        del data['test_id']

        test_id = temp_db.create_test(data)

        assert test_id is not None
        assert test_id.startswith('HF001-')

    def test_update_test_status(self, temp_db, sample_test_data):
        """Test updating test status"""
        test_id = temp_db.create_test(sample_test_data)

        # Update status
        temp_db.update_test_status(
            test_id,
            status='completed',
            pass_fail='pass',
            completed_at=datetime.now().isoformat(),
            reviewer='QA Engineer'
        )

        # Verify update
        temp_db.cursor.execute("SELECT * FROM tests WHERE test_id = ?", (test_id,))
        row = temp_db.cursor.fetchone()

        assert row['status'] == 'completed'
        assert row['pass_fail'] == 'pass'
        assert row['reviewer'] == 'QA Engineer'
        assert row['completed_at'] is not None

    def test_add_cycle(self, temp_db, sample_test_data):
        """Test adding a cycle to a test"""
        test_id = temp_db.create_test(sample_test_data)

        cycle_id = temp_db.add_cycle(test_id, cycle_number=1)

        assert cycle_id is not None
        assert cycle_id > 0

        # Verify cycle was created
        temp_db.cursor.execute("SELECT * FROM cycles WHERE cycle_id = ?", (cycle_id,))
        row = temp_db.cursor.fetchone()

        assert row is not None
        assert row['test_id'] == test_id
        assert row['cycle_number'] == 1
        assert row['status'] == 'in_progress'

    def test_update_cycle_status(self, temp_db, sample_test_data):
        """Test updating cycle status"""
        test_id = temp_db.create_test(sample_test_data)
        cycle_id = temp_db.add_cycle(test_id, cycle_number=1)

        # Update cycle
        end_time = datetime.now().isoformat()
        temp_db.update_cycle_status(
            cycle_id,
            status='completed',
            end_time=end_time,
            notes='Test cycle completed successfully'
        )

        # Verify update
        temp_db.cursor.execute("SELECT * FROM cycles WHERE cycle_id = ?", (cycle_id,))
        row = temp_db.cursor.fetchone()

        assert row['status'] == 'completed'
        assert row['end_time'] == end_time
        assert row['notes'] == 'Test cycle completed successfully'

    def test_add_measurements(self, temp_db, sample_test_data):
        """Test adding measurements to a cycle"""
        test_id = temp_db.create_test(sample_test_data)
        cycle_id = temp_db.add_cycle(test_id, cycle_number=1)

        measurements = [
            {
                'timestamp': datetime.now().isoformat(),
                'temperature': 85.0,
                'humidity': 85.0,
                'chamber_pressure': 101325
            },
            {
                'timestamp': datetime.now().isoformat(),
                'temperature': 84.5,
                'humidity': 84.8,
                'chamber_pressure': 101325
            }
        ]

        temp_db.add_measurements(cycle_id, measurements)

        # Verify measurements
        temp_db.cursor.execute(
            "SELECT * FROM measurements WHERE cycle_id = ?",
            (cycle_id,)
        )
        rows = temp_db.cursor.fetchall()

        assert len(rows) == 2
        assert rows[0]['temperature'] == 85.0
        assert rows[1]['humidity'] == 84.8

    def test_add_inspection(self, temp_db, sample_test_data):
        """Test adding inspection data"""
        test_id = temp_db.create_test(sample_test_data)

        inspection_data = {
            'visual_inspection': {
                'passed': True,
                'defects': ['Minor scratching'],
                'images': []
            },
            'electrical_parameters': {
                'voc': 48.5,
                'isc': 10.5,
                'vmp': 40.2,
                'imp': 9.95,
                'pmax': 400.0,
                'fill_factor': 0.78
            },
            'insulation_resistance': 100e6,
            'inspector': 'Test Inspector'
        }

        temp_db.add_inspection(test_id, 'pre_test', inspection_data)

        # Verify inspection
        temp_db.cursor.execute(
            "SELECT * FROM inspections WHERE test_id = ? AND inspection_type = ?",
            (test_id, 'pre_test')
        )
        row = temp_db.cursor.fetchone()

        assert row is not None
        assert row['visual_passed'] == 1  # SQLite uses 1 for True
        assert row['voc'] == 48.5
        assert row['pmax'] == 400.0
        assert row['insulation_resistance'] == 100e6

    def test_get_test(self, temp_db, sample_test_data):
        """Test retrieving complete test data"""
        # Create test with full data
        test_id = temp_db.create_test(sample_test_data)

        # Add cycle with measurements
        cycle_id = temp_db.add_cycle(test_id, cycle_number=1)
        measurements = [
            {
                'timestamp': datetime.now().isoformat(),
                'temperature': 85.0,
                'humidity': 85.0,
                'chamber_pressure': 101325
            }
        ]
        temp_db.add_measurements(cycle_id, measurements)

        # Add inspection
        inspection_data = {
            'visual_inspection': {'passed': True, 'defects': []},
            'electrical_parameters': {'pmax': 400.0},
            'insulation_resistance': 100e6
        }
        temp_db.add_inspection(test_id, 'pre_test', inspection_data)

        # Retrieve test
        test_data = temp_db.get_test(test_id)

        assert test_data is not None
        assert test_data['test_id'] == test_id
        assert 'cycles' in test_data
        assert len(test_data['cycles']) == 1
        assert 'measurements' in test_data['cycles'][0]
        assert len(test_data['cycles'][0]['measurements']) == 1
        assert 'inspections' in test_data
        assert len(test_data['inspections']) == 1

    def test_get_test_nonexistent(self, temp_db):
        """Test retrieving nonexistent test"""
        result = temp_db.get_test('NONEXISTENT-ID')

        assert result is None

    def test_get_all_tests(self, temp_db, sample_test_data):
        """Test retrieving all tests"""
        # Create multiple tests
        test_id1 = temp_db.create_test(sample_test_data)

        data2 = sample_test_data.copy()
        data2['module_info'] = sample_test_data['module_info'].copy()
        data2['module_info']['serial_number'] = 'TEST-002'
        test_id2 = temp_db.create_test(data2)

        # Get all tests
        tests = temp_db.get_all_tests()

        assert len(tests) >= 2
        test_ids = [t['test_id'] for t in tests]
        assert test_id1 in test_ids
        assert test_id2 in test_ids

    def test_get_all_tests_filtered(self, temp_db, sample_test_data):
        """Test retrieving tests filtered by status"""
        # Create test and mark completed
        test_id1 = temp_db.create_test(sample_test_data)
        temp_db.update_test_status(test_id1, 'completed', 'pass')

        # Create another in-progress test
        data2 = sample_test_data.copy()
        data2['module_info'] = sample_test_data['module_info'].copy()
        data2['module_info']['serial_number'] = 'TEST-002'
        test_id2 = temp_db.create_test(data2)

        # Filter by status
        completed_tests = temp_db.get_all_tests(status='completed')
        in_progress_tests = temp_db.get_all_tests(status='in_progress')

        completed_ids = [t['test_id'] for t in completed_tests]
        in_progress_ids = [t['test_id'] for t in in_progress_tests]

        assert test_id1 in completed_ids
        assert test_id2 in in_progress_ids

    def test_get_module_history(self, temp_db, sample_test_data):
        """Test retrieving module test history"""
        serial = sample_test_data['module_info']['serial_number']

        # Create multiple tests for same module
        test_id1 = temp_db.create_test(sample_test_data)

        data2 = sample_test_data.copy()
        data2['test_id'] = 'HF001-20250102-120000'
        test_id2 = temp_db.create_test(data2)

        # Get module history
        history = temp_db.get_module_history(serial)

        assert history is not None
        assert history['serial_number'] == serial
        assert history['total_tests'] >= 2
        assert 'tests' in history
        assert len(history['tests']) >= 2

    def test_get_module_history_nonexistent(self, temp_db):
        """Test retrieving history for nonexistent module"""
        result = temp_db.get_module_history('NONEXISTENT')

        assert result is None

    def test_audit_trail(self, temp_db, sample_test_data):
        """Test audit trail logging"""
        test_id = temp_db.create_test(sample_test_data)

        # Get audit trail
        audit = temp_db.get_audit_trail(test_id)

        assert len(audit) > 0

        # Check for CREATE_TEST entry
        create_entries = [a for a in audit if a['action'] == 'CREATE_TEST']
        assert len(create_entries) > 0

        # Update status and check audit
        temp_db.update_test_status(test_id, 'completed', 'pass', reviewer='QA')
        audit = temp_db.get_audit_trail(test_id)

        update_entries = [a for a in audit if a['action'] == 'UPDATE_STATUS']
        assert len(update_entries) > 0

    def test_module_upsert(self, temp_db, sample_test_data):
        """Test module record update on multiple tests"""
        serial = sample_test_data['module_info']['serial_number']

        # Create first test
        temp_db.create_test(sample_test_data)

        # Check module record
        temp_db.cursor.execute(
            "SELECT * FROM modules WHERE serial_number = ?",
            (serial,)
        )
        row1 = temp_db.cursor.fetchone()
        assert row1['total_tests'] == 1

        # Create second test for same module
        data2 = sample_test_data.copy()
        data2['test_id'] = 'HF001-20250102-120000'
        temp_db.create_test(data2)

        # Check module record updated
        temp_db.cursor.execute(
            "SELECT * FROM modules WHERE serial_number = ?",
            (serial,)
        )
        row2 = temp_db.cursor.fetchone()
        assert row2['total_tests'] == 2

    def test_context_manager(self):
        """Test database works with context manager"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
            db_path = f.name

        try:
            with HF001Database(db_path) as db:
                assert db.conn is not None

                # Create test
                test_data = {
                    'module_info': {
                        'serial_number': 'TEST-CM',
                        'manufacturer': 'Test',
                        'model': 'Test'
                    },
                    'test_parameters': {},
                    'test_result': {}
                }
                test_id = db.create_test(test_data)
                assert test_id is not None

            # Database should be closed after context
            # (can't easily test this without accessing private state)

        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)

    def test_concurrent_cycles(self, temp_db, sample_test_data):
        """Test adding multiple cycles to a test"""
        test_id = temp_db.create_test(sample_test_data)

        # Add 10 cycles
        cycle_ids = []
        for i in range(10):
            cycle_id = temp_db.add_cycle(test_id, cycle_number=i+1)
            cycle_ids.append(cycle_id)

        # Verify all cycles exist
        temp_db.cursor.execute(
            "SELECT COUNT(*) FROM cycles WHERE test_id = ?",
            (test_id,)
        )
        count = temp_db.cursor.fetchone()[0]
        assert count == 10

    def test_large_measurement_batch(self, temp_db, sample_test_data):
        """Test adding large batch of measurements"""
        test_id = temp_db.create_test(sample_test_data)
        cycle_id = temp_db.add_cycle(test_id, cycle_number=1)

        # Generate 1000 measurements
        measurements = [
            {
                'timestamp': datetime.now().isoformat(),
                'temperature': 85.0 + i * 0.01,
                'humidity': 85.0 + i * 0.01,
                'chamber_pressure': 101325
            }
            for i in range(1000)
        ]

        temp_db.add_measurements(cycle_id, measurements)

        # Verify count
        temp_db.cursor.execute(
            "SELECT COUNT(*) FROM measurements WHERE cycle_id = ?",
            (cycle_id,)
        )
        count = temp_db.cursor.fetchone()[0]
        assert count == 1000


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
