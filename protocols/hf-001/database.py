"""
HF-001 Humidity Freeze Protocol - Database Module
Provides test traceability and data persistence using SQLite
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HF001Database:
    """Database manager for HF-001 test protocol data and traceability"""

    def __init__(self, db_path: str = "protocols/hf-001/data/hf001_tests.db"):
        """
        Initialize database connection and create tables if they don't exist

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_tables()

    def _connect(self):
        """Establish database connection"""
        try:
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Enable column access by name
            self.cursor = self.conn.cursor()
            logger.info(f"Connected to database: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {e}")
            raise

    def _create_tables(self):
        """Create database schema for HF-001 protocol"""

        # Main tests table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tests (
                test_id TEXT PRIMARY KEY,
                module_serial TEXT NOT NULL,
                manufacturer TEXT,
                model TEXT,
                rated_power REAL,
                technology TEXT,
                num_cycles INTEGER,
                temp_min REAL,
                temp_max REAL,
                humidity_max REAL,
                status TEXT CHECK(status IN ('in_progress', 'completed', 'failed', 'aborted')),
                pass_fail TEXT CHECK(pass_fail IN ('pass', 'fail', 'conditional', 'pending')),
                operator TEXT,
                reviewer TEXT,
                created_at TEXT,
                completed_at TEXT,
                version TEXT DEFAULT '1.0.0',
                FOREIGN KEY (module_serial) REFERENCES modules(serial_number)
            )
        """)

        # Modules table for tracking tested modules
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS modules (
                serial_number TEXT PRIMARY KEY,
                manufacturer TEXT NOT NULL,
                model TEXT NOT NULL,
                rated_power REAL,
                technology TEXT,
                length_mm REAL,
                width_mm REAL,
                thickness_mm REAL,
                first_test_date TEXT,
                last_test_date TEXT,
                total_tests INTEGER DEFAULT 0
            )
        """)

        # Cycles table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cycles (
                cycle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id TEXT NOT NULL,
                cycle_number INTEGER NOT NULL,
                start_time TEXT,
                end_time TEXT,
                status TEXT CHECK(status IN ('completed', 'in_progress', 'failed', 'aborted')),
                notes TEXT,
                FOREIGN KEY (test_id) REFERENCES tests(test_id),
                UNIQUE(test_id, cycle_number)
            )
        """)

        # Measurements table (time-series data)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS measurements (
                measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                cycle_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                chamber_pressure REAL,
                FOREIGN KEY (cycle_id) REFERENCES cycles(cycle_id)
            )
        """)

        # Pre/Post test inspections
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS inspections (
                inspection_id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id TEXT NOT NULL,
                inspection_type TEXT CHECK(inspection_type IN ('pre_test', 'post_test')),
                visual_passed BOOLEAN,
                defects TEXT,  -- JSON array
                voc REAL,
                isc REAL,
                vmp REAL,
                imp REAL,
                pmax REAL,
                fill_factor REAL,
                insulation_resistance REAL,
                degradation_percent REAL,
                inspection_date TEXT,
                inspector TEXT,
                FOREIGN KEY (test_id) REFERENCES tests(test_id)
            )
        """)

        # Audit trail for traceability
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id TEXT,
                action TEXT NOT NULL,
                user TEXT,
                timestamp TEXT NOT NULL,
                details TEXT,  -- JSON
                FOREIGN KEY (test_id) REFERENCES tests(test_id)
            )
        """)

        # Create indexes for performance
        self.cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_tests_status ON tests(status)
        """)
        self.cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_tests_module ON tests(module_serial)
        """)
        self.cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_measurements_cycle ON measurements(cycle_id)
        """)
        self.cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_test ON audit_log(test_id)
        """)

        self.conn.commit()
        logger.info("Database schema initialized successfully")

    def create_test(self, test_data: Dict) -> str:
        """
        Create a new test record

        Args:
            test_data: Dictionary containing test information

        Returns:
            test_id: Generated test ID
        """
        test_id = test_data.get('test_id') or self._generate_test_id()
        module_info = test_data.get('module_info', {})
        params = test_data.get('test_parameters', {})

        # Insert/update module record
        self._upsert_module(module_info)

        try:
            self.cursor.execute("""
                INSERT INTO tests (
                    test_id, module_serial, manufacturer, model, rated_power, technology,
                    num_cycles, temp_min, temp_max, humidity_max, status, pass_fail,
                    operator, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                test_id,
                module_info.get('serial_number'),
                module_info.get('manufacturer'),
                module_info.get('model'),
                module_info.get('rated_power'),
                module_info.get('technology'),
                params.get('num_cycles', 10),
                params.get('temp_min', -40),
                params.get('temp_max', 85),
                params.get('humidity_max', 85),
                'in_progress',
                'pending',
                test_data.get('test_result', {}).get('operator', 'Unknown'),
                datetime.now().isoformat()
            ))

            self.conn.commit()
            self._log_audit(test_id, 'CREATE_TEST', test_data.get('test_result', {}).get('operator'))
            logger.info(f"Created test: {test_id}")
            return test_id

        except sqlite3.Error as e:
            self.conn.rollback()
            logger.error(f"Error creating test: {e}")
            raise

    def update_test_status(self, test_id: str, status: str, pass_fail: str = None,
                          completed_at: str = None, reviewer: str = None):
        """Update test status and result"""
        try:
            query = "UPDATE tests SET status = ?"
            params = [status]

            if pass_fail:
                query += ", pass_fail = ?"
                params.append(pass_fail)
            if completed_at:
                query += ", completed_at = ?"
                params.append(completed_at)
            if reviewer:
                query += ", reviewer = ?"
                params.append(reviewer)

            query += " WHERE test_id = ?"
            params.append(test_id)

            self.cursor.execute(query, params)
            self.conn.commit()
            self._log_audit(test_id, 'UPDATE_STATUS', reviewer, {'status': status, 'pass_fail': pass_fail})
            logger.info(f"Updated test {test_id}: status={status}, pass_fail={pass_fail}")

        except sqlite3.Error as e:
            self.conn.rollback()
            logger.error(f"Error updating test status: {e}")
            raise

    def add_cycle(self, test_id: str, cycle_number: int, start_time: str = None) -> int:
        """Add a new cycle to a test"""
        try:
            self.cursor.execute("""
                INSERT INTO cycles (test_id, cycle_number, start_time, status)
                VALUES (?, ?, ?, ?)
            """, (test_id, cycle_number, start_time or datetime.now().isoformat(), 'in_progress'))

            cycle_id = self.cursor.lastrowid
            self.conn.commit()
            logger.info(f"Added cycle {cycle_number} to test {test_id}")
            return cycle_id

        except sqlite3.Error as e:
            self.conn.rollback()
            logger.error(f"Error adding cycle: {e}")
            raise

    def update_cycle_status(self, cycle_id: int, status: str, end_time: str = None, notes: str = None):
        """Update cycle status"""
        try:
            query = "UPDATE cycles SET status = ?"
            params = [status]

            if end_time:
                query += ", end_time = ?"
                params.append(end_time)
            if notes:
                query += ", notes = ?"
                params.append(notes)

            query += " WHERE cycle_id = ?"
            params.append(cycle_id)

            self.cursor.execute(query, params)
            self.conn.commit()
            logger.info(f"Updated cycle {cycle_id}: status={status}")

        except sqlite3.Error as e:
            self.conn.rollback()
            logger.error(f"Error updating cycle: {e}")
            raise

    def add_measurements(self, cycle_id: int, measurements: List[Dict]):
        """Batch insert measurements for a cycle"""
        try:
            data = [
                (
                    cycle_id,
                    m['timestamp'],
                    m['temperature'],
                    m['humidity'],
                    m.get('chamber_pressure')
                )
                for m in measurements
            ]

            self.cursor.executemany("""
                INSERT INTO measurements (cycle_id, timestamp, temperature, humidity, chamber_pressure)
                VALUES (?, ?, ?, ?, ?)
            """, data)

            self.conn.commit()
            logger.info(f"Added {len(measurements)} measurements to cycle {cycle_id}")

        except sqlite3.Error as e:
            self.conn.rollback()
            logger.error(f"Error adding measurements: {e}")
            raise

    def add_inspection(self, test_id: str, inspection_type: str, inspection_data: Dict):
        """Add pre-test or post-test inspection data"""
        try:
            visual = inspection_data.get('visual_inspection', {})
            electrical = inspection_data.get('electrical_parameters', {})

            self.cursor.execute("""
                INSERT INTO inspections (
                    test_id, inspection_type, visual_passed, defects,
                    voc, isc, vmp, imp, pmax, fill_factor, insulation_resistance,
                    degradation_percent, inspection_date, inspector
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                test_id,
                inspection_type,
                visual.get('passed'),
                json.dumps(visual.get('defects', [])),
                electrical.get('voc'),
                electrical.get('isc'),
                electrical.get('vmp'),
                electrical.get('imp'),
                electrical.get('pmax'),
                electrical.get('fill_factor'),
                inspection_data.get('insulation_resistance'),
                inspection_data.get('degradation_percent'),
                datetime.now().isoformat(),
                inspection_data.get('inspector', 'Unknown')
            ))

            self.conn.commit()
            self._log_audit(test_id, f'{inspection_type.upper()}_INSPECTION', inspection_data.get('inspector'))
            logger.info(f"Added {inspection_type} inspection for test {test_id}")

        except sqlite3.Error as e:
            self.conn.rollback()
            logger.error(f"Error adding inspection: {e}")
            raise

    def get_test(self, test_id: str) -> Optional[Dict]:
        """Retrieve complete test record with all related data"""
        try:
            # Get main test record
            self.cursor.execute("SELECT * FROM tests WHERE test_id = ?", (test_id,))
            test_row = self.cursor.fetchone()

            if not test_row:
                return None

            test_data = dict(test_row)

            # Get cycles
            self.cursor.execute("""
                SELECT * FROM cycles WHERE test_id = ? ORDER BY cycle_number
            """, (test_id,))
            cycles = [dict(row) for row in self.cursor.fetchall()]

            # Get measurements for each cycle
            for cycle in cycles:
                self.cursor.execute("""
                    SELECT * FROM measurements WHERE cycle_id = ? ORDER BY timestamp
                """, (cycle['cycle_id'],))
                cycle['measurements'] = [dict(row) for row in self.cursor.fetchall()]

            test_data['cycles'] = cycles

            # Get inspections
            self.cursor.execute("""
                SELECT * FROM inspections WHERE test_id = ?
            """, (test_id,))
            inspections = [dict(row) for row in self.cursor.fetchall()]
            test_data['inspections'] = inspections

            return test_data

        except sqlite3.Error as e:
            logger.error(f"Error retrieving test: {e}")
            raise

    def get_all_tests(self, status: str = None) -> List[Dict]:
        """Get all tests, optionally filtered by status"""
        try:
            if status:
                self.cursor.execute("SELECT * FROM tests WHERE status = ? ORDER BY created_at DESC", (status,))
            else:
                self.cursor.execute("SELECT * FROM tests ORDER BY created_at DESC")

            return [dict(row) for row in self.cursor.fetchall()]

        except sqlite3.Error as e:
            logger.error(f"Error retrieving tests: {e}")
            raise

    def get_module_history(self, serial_number: str) -> Dict:
        """Get complete test history for a module"""
        try:
            # Get module info
            self.cursor.execute("SELECT * FROM modules WHERE serial_number = ?", (serial_number,))
            module = self.cursor.fetchone()

            if not module:
                return None

            module_data = dict(module)

            # Get all tests for this module
            self.cursor.execute("""
                SELECT * FROM tests WHERE module_serial = ? ORDER BY created_at DESC
            """, (serial_number,))
            module_data['tests'] = [dict(row) for row in self.cursor.fetchall()]

            return module_data

        except sqlite3.Error as e:
            logger.error(f"Error retrieving module history: {e}")
            raise

    def get_audit_trail(self, test_id: str) -> List[Dict]:
        """Get complete audit trail for a test"""
        try:
            self.cursor.execute("""
                SELECT * FROM audit_log WHERE test_id = ? ORDER BY timestamp
            """, (test_id,))
            return [dict(row) for row in self.cursor.fetchall()]

        except sqlite3.Error as e:
            logger.error(f"Error retrieving audit trail: {e}")
            raise

    def _upsert_module(self, module_info: Dict):
        """Insert or update module record"""
        serial = module_info.get('serial_number')
        if not serial:
            return

        dimensions = module_info.get('dimensions', {})

        self.cursor.execute("""
            INSERT INTO modules (
                serial_number, manufacturer, model, rated_power, technology,
                length_mm, width_mm, thickness_mm, first_test_date, last_test_date, total_tests
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            ON CONFLICT(serial_number) DO UPDATE SET
                last_test_date = ?,
                total_tests = total_tests + 1
        """, (
            serial,
            module_info.get('manufacturer'),
            module_info.get('model'),
            module_info.get('rated_power'),
            module_info.get('technology'),
            dimensions.get('length_mm'),
            dimensions.get('width_mm'),
            dimensions.get('thickness_mm'),
            datetime.now().isoformat(),
            datetime.now().isoformat()
        ))

    def _log_audit(self, test_id: str, action: str, user: str = None, details: Dict = None):
        """Add audit log entry"""
        self.cursor.execute("""
            INSERT INTO audit_log (test_id, action, user, timestamp, details)
            VALUES (?, ?, ?, ?, ?)
        """, (
            test_id,
            action,
            user or 'System',
            datetime.now().isoformat(),
            json.dumps(details) if details else None
        ))

    @staticmethod
    def _generate_test_id() -> str:
        """Generate unique test ID in format HF001-YYYYMMDD-HHMMSS"""
        return f"HF001-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
