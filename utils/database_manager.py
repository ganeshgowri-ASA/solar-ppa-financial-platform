"""
Database Manager for AMMON-001 NH3 Exposure Tracking System
Handles persistent storage of test data per IEC 62716 standards
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from pathlib import Path

class NH3DatabaseManager:
    """Manages SQLite database for NH3 exposure test tracking"""

    def __init__(self, db_path: str = "data/nh3_tests.db"):
        """Initialize database connection and create tables if needed"""
        self.db_path = db_path
        self._ensure_data_directory()
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_tables()

    def _ensure_data_directory(self):
        """Ensure data directory exists"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

    def _connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self.cursor = self.conn.cursor()

    def _create_tables(self):
        """Create database schema for NH3 exposure tracking"""

        # Test Sessions table - main tracking table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_name TEXT NOT NULL,
                test_date DATE NOT NULL,
                operator_name TEXT,
                facility_location TEXT,
                standard_version TEXT DEFAULT 'IEC 62716:2013',
                test_status TEXT DEFAULT 'in_progress',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Module Samples table - tracks individual modules under test
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS module_samples (
                sample_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                module_serial_number TEXT NOT NULL,
                manufacturer TEXT,
                model_number TEXT,
                technology_type TEXT,
                rated_power_w REAL,
                manufacturing_date DATE,
                initial_voc REAL,
                initial_isc REAL,
                initial_pmax REAL,
                initial_fill_factor REAL,
                visual_inspection_pre TEXT,
                FOREIGN KEY (session_id) REFERENCES test_sessions(session_id) ON DELETE CASCADE
            )
        ''')

        # NH3 Exposure Cycles table - tracks each exposure cycle
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS nh3_exposure_cycles (
                cycle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                cycle_number INTEGER NOT NULL,
                start_datetime TIMESTAMP NOT NULL,
                end_datetime TIMESTAMP,
                nh3_concentration_ppm REAL NOT NULL,
                temperature_c REAL NOT NULL,
                relative_humidity_percent REAL NOT NULL,
                chamber_pressure_kpa REAL,
                exposure_duration_hours REAL,
                cycle_status TEXT DEFAULT 'active',
                notes TEXT,
                FOREIGN KEY (session_id) REFERENCES test_sessions(session_id) ON DELETE CASCADE
            )
        ''')

        # Measurement Records table - tracks measurements at intervals
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS measurement_records (
                measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sample_id INTEGER NOT NULL,
                cycle_id INTEGER,
                measurement_datetime TIMESTAMP NOT NULL,
                measurement_type TEXT NOT NULL,
                voc_v REAL,
                isc_a REAL,
                pmax_w REAL,
                fill_factor REAL,
                degradation_percent REAL,
                visual_defects TEXT,
                ir_image_path TEXT,
                el_image_path TEXT,
                notes TEXT,
                FOREIGN KEY (sample_id) REFERENCES module_samples(sample_id) ON DELETE CASCADE,
                FOREIGN KEY (cycle_id) REFERENCES nh3_exposure_cycles(cycle_id) ON DELETE SET NULL
            )
        ''')

        # Test Results table - final test outcomes
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sample_id INTEGER NOT NULL,
                session_id INTEGER NOT NULL,
                test_completion_date DATE,
                total_exposure_hours REAL,
                final_voc_v REAL,
                final_isc_a REAL,
                final_pmax_w REAL,
                final_fill_factor REAL,
                total_degradation_percent REAL,
                power_degradation_percent REAL,
                pass_fail_status TEXT,
                failure_modes TEXT,
                visual_inspection_post TEXT,
                certifier_name TEXT,
                certification_date DATE,
                certificate_number TEXT,
                compliance_notes TEXT,
                FOREIGN KEY (sample_id) REFERENCES module_samples(sample_id) ON DELETE CASCADE,
                FOREIGN KEY (session_id) REFERENCES test_sessions(session_id) ON DELETE CASCADE
            )
        ''')

        # Quality Assurance Log table - audit trail
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS qa_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                log_datetime TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                log_type TEXT NOT NULL,
                user_name TEXT,
                action_description TEXT,
                data_changed TEXT,
                validation_status TEXT,
                FOREIGN KEY (session_id) REFERENCES test_sessions(session_id) ON DELETE SET NULL
            )
        ''')

        # Create indices for better query performance
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_sessions_date
            ON test_sessions(test_date)
        ''')

        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_samples_serial
            ON module_samples(module_serial_number)
        ''')

        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_measurements_datetime
            ON measurement_records(measurement_datetime)
        ''')

        self.conn.commit()

    def create_test_session(self, test_data: Dict) -> int:
        """Create a new test session"""
        self.cursor.execute('''
            INSERT INTO test_sessions
            (test_name, test_date, operator_name, facility_location, standard_version, test_status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            test_data.get('test_name'),
            test_data.get('test_date'),
            test_data.get('operator_name'),
            test_data.get('facility_location'),
            test_data.get('standard_version', 'IEC 62716:2013'),
            test_data.get('test_status', 'in_progress')
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def add_module_sample(self, sample_data: Dict) -> int:
        """Add a module sample to a test session"""
        self.cursor.execute('''
            INSERT INTO module_samples
            (session_id, module_serial_number, manufacturer, model_number, technology_type,
             rated_power_w, manufacturing_date, initial_voc, initial_isc, initial_pmax,
             initial_fill_factor, visual_inspection_pre)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            sample_data.get('session_id'),
            sample_data.get('module_serial_number'),
            sample_data.get('manufacturer'),
            sample_data.get('model_number'),
            sample_data.get('technology_type'),
            sample_data.get('rated_power_w'),
            sample_data.get('manufacturing_date'),
            sample_data.get('initial_voc'),
            sample_data.get('initial_isc'),
            sample_data.get('initial_pmax'),
            sample_data.get('initial_fill_factor'),
            sample_data.get('visual_inspection_pre')
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def add_exposure_cycle(self, cycle_data: Dict) -> int:
        """Record a new NH3 exposure cycle"""
        self.cursor.execute('''
            INSERT INTO nh3_exposure_cycles
            (session_id, cycle_number, start_datetime, end_datetime, nh3_concentration_ppm,
             temperature_c, relative_humidity_percent, chamber_pressure_kpa,
             exposure_duration_hours, cycle_status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            cycle_data.get('session_id'),
            cycle_data.get('cycle_number'),
            cycle_data.get('start_datetime'),
            cycle_data.get('end_datetime'),
            cycle_data.get('nh3_concentration_ppm'),
            cycle_data.get('temperature_c'),
            cycle_data.get('relative_humidity_percent'),
            cycle_data.get('chamber_pressure_kpa'),
            cycle_data.get('exposure_duration_hours'),
            cycle_data.get('cycle_status', 'active'),
            cycle_data.get('notes')
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def add_measurement(self, measurement_data: Dict) -> int:
        """Record a measurement for a module sample"""
        self.cursor.execute('''
            INSERT INTO measurement_records
            (sample_id, cycle_id, measurement_datetime, measurement_type, voc_v, isc_a,
             pmax_w, fill_factor, degradation_percent, visual_defects,
             ir_image_path, el_image_path, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            measurement_data.get('sample_id'),
            measurement_data.get('cycle_id'),
            measurement_data.get('measurement_datetime'),
            measurement_data.get('measurement_type'),
            measurement_data.get('voc_v'),
            measurement_data.get('isc_a'),
            measurement_data.get('pmax_w'),
            measurement_data.get('fill_factor'),
            measurement_data.get('degradation_percent'),
            measurement_data.get('visual_defects'),
            measurement_data.get('ir_image_path'),
            measurement_data.get('el_image_path'),
            measurement_data.get('notes')
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def finalize_test_result(self, result_data: Dict) -> int:
        """Record final test results for a module sample"""
        self.cursor.execute('''
            INSERT INTO test_results
            (sample_id, session_id, test_completion_date, total_exposure_hours,
             final_voc_v, final_isc_a, final_pmax_w, final_fill_factor,
             total_degradation_percent, power_degradation_percent, pass_fail_status,
             failure_modes, visual_inspection_post, certifier_name, certification_date,
             certificate_number, compliance_notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            result_data.get('sample_id'),
            result_data.get('session_id'),
            result_data.get('test_completion_date'),
            result_data.get('total_exposure_hours'),
            result_data.get('final_voc_v'),
            result_data.get('final_isc_a'),
            result_data.get('final_pmax_w'),
            result_data.get('final_fill_factor'),
            result_data.get('total_degradation_percent'),
            result_data.get('power_degradation_percent'),
            result_data.get('pass_fail_status'),
            result_data.get('failure_modes'),
            result_data.get('visual_inspection_post'),
            result_data.get('certifier_name'),
            result_data.get('certification_date'),
            result_data.get('certificate_number'),
            result_data.get('compliance_notes')
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def log_qa_event(self, log_data: Dict) -> int:
        """Record a quality assurance event"""
        self.cursor.execute('''
            INSERT INTO qa_log
            (session_id, log_type, user_name, action_description, data_changed, validation_status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            log_data.get('session_id'),
            log_data.get('log_type'),
            log_data.get('user_name'),
            log_data.get('action_description'),
            json.dumps(log_data.get('data_changed')),
            log_data.get('validation_status')
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_all_test_sessions(self) -> List[Dict]:
        """Retrieve all test sessions"""
        self.cursor.execute('''
            SELECT * FROM test_sessions
            ORDER BY test_date DESC, created_at DESC
        ''')
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def get_test_session(self, session_id: int) -> Optional[Dict]:
        """Retrieve a specific test session"""
        self.cursor.execute('''
            SELECT * FROM test_sessions WHERE session_id = ?
        ''', (session_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_session_samples(self, session_id: int) -> List[Dict]:
        """Get all module samples for a test session"""
        self.cursor.execute('''
            SELECT * FROM module_samples WHERE session_id = ?
            ORDER BY sample_id
        ''', (session_id,))
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def get_exposure_cycles(self, session_id: int) -> List[Dict]:
        """Get all exposure cycles for a test session"""
        self.cursor.execute('''
            SELECT * FROM nh3_exposure_cycles WHERE session_id = ?
            ORDER BY cycle_number
        ''', (session_id,))
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def get_sample_measurements(self, sample_id: int) -> List[Dict]:
        """Get all measurements for a module sample"""
        self.cursor.execute('''
            SELECT * FROM measurement_records WHERE sample_id = ?
            ORDER BY measurement_datetime
        ''', (sample_id,))
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def get_test_result(self, sample_id: int) -> Optional[Dict]:
        """Get final test result for a module sample"""
        self.cursor.execute('''
            SELECT * FROM test_results WHERE sample_id = ?
        ''', (sample_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_qa_log(self, session_id: Optional[int] = None) -> List[Dict]:
        """Get QA log entries, optionally filtered by session"""
        if session_id:
            self.cursor.execute('''
                SELECT * FROM qa_log WHERE session_id = ?
                ORDER BY log_datetime DESC
            ''', (session_id,))
        else:
            self.cursor.execute('''
                SELECT * FROM qa_log ORDER BY log_datetime DESC
            ''')
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def update_test_session_status(self, session_id: int, status: str):
        """Update test session status"""
        self.cursor.execute('''
            UPDATE test_sessions
            SET test_status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE session_id = ?
        ''', (status, session_id))
        self.conn.commit()

    def update_exposure_cycle(self, cycle_id: int, updates: Dict):
        """Update exposure cycle data"""
        set_clause = ', '.join([f"{key} = ?" for key in updates.keys()])
        values = list(updates.values()) + [cycle_id]
        self.cursor.execute(f'''
            UPDATE nh3_exposure_cycles
            SET {set_clause}
            WHERE cycle_id = ?
        ''', values)
        self.conn.commit()

    def get_statistics(self) -> Dict:
        """Get summary statistics across all tests"""
        stats = {}

        # Total sessions
        self.cursor.execute('SELECT COUNT(*) as count FROM test_sessions')
        stats['total_sessions'] = self.cursor.fetchone()['count']

        # Total samples tested
        self.cursor.execute('SELECT COUNT(*) as count FROM module_samples')
        stats['total_samples'] = self.cursor.fetchone()['count']

        # Total exposure cycles
        self.cursor.execute('SELECT COUNT(*) as count FROM nh3_exposure_cycles')
        stats['total_cycles'] = self.cursor.fetchone()['count']

        # Pass/fail breakdown
        self.cursor.execute('''
            SELECT pass_fail_status, COUNT(*) as count
            FROM test_results
            GROUP BY pass_fail_status
        ''')
        stats['pass_fail'] = {row['pass_fail_status']: row['count']
                              for row in self.cursor.fetchall()}

        # Average degradation
        self.cursor.execute('''
            SELECT AVG(power_degradation_percent) as avg_degradation
            FROM test_results
            WHERE power_degradation_percent IS NOT NULL
        ''')
        result = self.cursor.fetchone()
        stats['avg_degradation'] = result['avg_degradation'] if result['avg_degradation'] else 0

        return stats

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
