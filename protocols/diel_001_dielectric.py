"""
DIEL-001 Dielectric Withstand Test Protocol

Implementation of IEC 61215 MQT02 Dielectric Withstand Test for photovoltaic modules.
This module provides test execution, simulation, data collection, and reporting capabilities.
"""

from typing import Dict, List, Tuple, Any
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from utils.config import DIEL_001_CONFIG
from .diel_001_validation import (
    validate_test_parameters,
    validate_environment,
    validate_test_results,
    validate_test_sequence
)


class DIEL001Protocol:
    """
    DIEL-001 Dielectric Withstand Test Protocol (IEC 61215 MQT02)

    This class implements the complete test protocol including:
    - Test parameter calculation and validation
    - Test sequence execution (simulation)
    - Data collection and logging
    - Result analysis and reporting
    - Traceability and quality assurance
    """

    def __init__(self):
        """Initialize the DIEL-001 test protocol."""
        self.protocol_id = DIEL_001_CONFIG['protocol_id']
        self.protocol_name = DIEL_001_CONFIG['protocol_name']
        self.standard = DIEL_001_CONFIG['standard']
        self.version = DIEL_001_CONFIG['version']
        self.test_date = datetime.now()
        self.config = DIEL_001_CONFIG

    def calculate_test_voltage(self, system_voltage: float) -> Dict[str, Any]:
        """
        Calculate required test voltage based on module system voltage.

        Args:
            system_voltage: Maximum system voltage in volts

        Returns:
            Dictionary containing:
                - test_voltage: Calculated test voltage (V)
                - base_voltage: Base voltage component (V)
                - system_voltage_component: System voltage component (V)
                - formula: Formula used for calculation
        """
        config_voltage = self.config['voltage']
        base = config_voltage['base_voltage']
        multiplier = config_voltage['multiplier']

        test_voltage = base + (multiplier * system_voltage)

        return {
            'test_voltage': test_voltage,
            'base_voltage': base,
            'system_voltage_component': multiplier * system_voltage,
            'multiplier': multiplier,
            'formula': f"{base} + ({multiplier} × {system_voltage}) = {test_voltage}V"
        }

    def generate_voltage_profile(
        self,
        test_voltage: float,
        duration: float,
        ramp_rate: float = None
    ) -> pd.DataFrame:
        """
        Generate voltage profile for the test sequence.

        Args:
            test_voltage: Target test voltage (V)
            duration: Test hold duration (seconds)
            ramp_rate: Voltage ramp rate (V/s), uses config default if None

        Returns:
            DataFrame with columns: time, voltage, phase
        """
        if ramp_rate is None:
            ramp_rate = self.config['voltage']['ramp_rate']

        config_seq = self.config['sequence']

        # Calculate ramp times
        ramp_up_time = test_voltage / ramp_rate
        ramp_down_time = test_voltage / ramp_rate

        # Time points
        times = []
        voltages = []
        phases = []

        # Ramp-up phase
        t_ramp_up = np.linspace(0, ramp_up_time, int(ramp_up_time) + 1)
        v_ramp_up = np.linspace(0, test_voltage, len(t_ramp_up))
        times.extend(t_ramp_up.tolist())
        voltages.extend(v_ramp_up.tolist())
        phases.extend(['ramp_up'] * len(t_ramp_up))

        # Hold phase
        t_hold = np.linspace(
            ramp_up_time,
            ramp_up_time + duration,
            int(duration) + 1
        )
        v_hold = np.full(len(t_hold), test_voltage)
        times.extend(t_hold.tolist())
        voltages.extend(v_hold.tolist())
        phases.extend(['hold'] * len(t_hold))

        # Ramp-down phase
        t_ramp_down = np.linspace(
            ramp_up_time + duration,
            ramp_up_time + duration + ramp_down_time,
            int(ramp_down_time) + 1
        )
        v_ramp_down = np.linspace(test_voltage, 0, len(t_ramp_down))
        times.extend(t_ramp_down.tolist())
        voltages.extend(v_ramp_down.tolist())
        phases.extend(['ramp_down'] * len(t_ramp_down))

        return pd.DataFrame({
            'time': times,
            'voltage': voltages,
            'phase': phases
        })

    def simulate_leakage_current(
        self,
        voltage_profile: pd.DataFrame,
        insulation_quality: float = 0.95,
        add_noise: bool = True
    ) -> pd.DataFrame:
        """
        Simulate leakage current measurements during test.

        Args:
            voltage_profile: DataFrame with time and voltage data
            insulation_quality: Quality factor (0-1), higher is better
            add_noise: Whether to add realistic measurement noise

        Returns:
            DataFrame with columns: time, voltage, leakage_current, phase
        """
        config_electrical = self.config['electrical']
        max_leakage = config_electrical['max_leakage_current']

        # Base leakage current proportional to voltage and inversely to quality
        base_leakage = (voltage_profile['voltage'] / 5000) * max_leakage * (1 - insulation_quality)

        # Add realistic variations
        if add_noise:
            # Random noise (±10%)
            # Convert to numpy array for proper random generation
            base_leakage_array = base_leakage.values
            noise = np.random.normal(0, np.abs(base_leakage_array * 0.1))

            # Slight drift over time (aging effect simulation)
            drift = np.linspace(0, np.mean(base_leakage_array) * 0.05, len(base_leakage))

            leakage_current = base_leakage + noise + drift
        else:
            leakage_current = base_leakage

        # Ensure non-negative
        leakage_current = np.maximum(leakage_current, 0)

        # Add transient spikes during ramp-up (realistic behavior)
        ramp_up_mask = voltage_profile['phase'] == 'ramp_up'
        if ramp_up_mask.any():
            spike_indices = np.where(ramp_up_mask)[0][:3]  # First 3 points
            for idx in spike_indices:
                if isinstance(leakage_current, pd.Series):
                    leakage_current.iloc[idx] *= 1.5
                else:
                    leakage_current[idx] *= 1.5

        result = voltage_profile.copy()
        result['leakage_current'] = leakage_current

        return result

    def run_test_simulation(
        self,
        module_specs: Dict[str, Any],
        environmental_conditions: Dict[str, float],
        test_parameters: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Execute complete dielectric withstand test simulation.

        Args:
            module_specs: Module specifications
                - serial_number: Module serial number
                - model: Module model
                - system_voltage: Maximum system voltage (V)
                - manufacturer: Module manufacturer
                - insulation_quality: Quality factor for simulation (0-1)
            environmental_conditions: Environmental conditions
                - temperature: Temperature (°C)
                - humidity: Relative humidity (%)
                - pressure: Atmospheric pressure (kPa)
            test_parameters: Optional test parameters override
                - test_voltage: Test voltage (V)
                - test_duration: Test duration (s)
                - frequency: Test frequency (Hz)

        Returns:
            Dictionary containing complete test results
        """
        # Extract module info
        serial_number = module_specs.get('serial_number', 'UNKNOWN')
        model = module_specs.get('model', 'UNKNOWN')
        system_voltage = module_specs.get('system_voltage', 600)
        insulation_quality = module_specs.get('insulation_quality', 0.95)

        # Calculate test voltage
        voltage_calc = self.calculate_test_voltage(system_voltage)
        test_voltage = voltage_calc['test_voltage']

        # Override with custom parameters if provided
        if test_parameters:
            test_voltage = test_parameters.get('test_voltage', test_voltage)

        # Prepare parameters for validation
        params_to_validate = {
            'system_voltage': system_voltage,
            'test_voltage': test_voltage,
            'test_duration': test_parameters.get('test_duration', self.config['duration']['nominal']) if test_parameters else self.config['duration']['nominal'],
            'frequency': test_parameters.get('frequency', self.config['electrical']['frequency']) if test_parameters else self.config['electrical']['frequency']
        }

        # Validate parameters
        param_validation = validate_test_parameters(params_to_validate)
        if not param_validation['valid']:
            return {
                'status': 'error',
                'errors': param_validation['errors'],
                'message': 'Test parameters validation failed'
            }

        # Validate environmental conditions
        env_validation = validate_environment(environmental_conditions)
        if not env_validation['valid']:
            return {
                'status': 'error',
                'errors': env_validation['errors'],
                'message': 'Environmental conditions out of specification'
            }

        # Use validated parameters
        validated_params = param_validation['validated_parameters']

        # Generate voltage profile
        voltage_profile = self.generate_voltage_profile(
            validated_params['test_voltage'],
            validated_params['test_duration'],
            validated_params['ramp_rate']
        )

        # Simulate leakage current
        test_data = self.simulate_leakage_current(
            voltage_profile,
            insulation_quality=insulation_quality,
            add_noise=True
        )

        # Calculate test metrics
        max_leakage = test_data['leakage_current'].max()
        avg_leakage = test_data['leakage_current'].mean()
        hold_phase_data = test_data[test_data['phase'] == 'hold']
        hold_max_leakage = hold_phase_data['leakage_current'].max() if len(hold_phase_data) > 0 else max_leakage
        hold_avg_leakage = hold_phase_data['leakage_current'].mean() if len(hold_phase_data) > 0 else avg_leakage

        # Simulate post-test insulation resistance
        # Higher quality = higher insulation resistance
        base_insulation = 500  # MΩ
        post_test_insulation = base_insulation * insulation_quality * (1 + np.random.normal(0, 0.05))

        # Check for breakdown (very rare with good quality)
        breakdown_threshold = 0.5
        breakdown_occurred = insulation_quality < breakdown_threshold

        # Prepare results for validation
        test_results = {
            'max_leakage_current': max_leakage,
            'avg_leakage_current': avg_leakage,
            'breakdown_occurred': breakdown_occurred,
            'post_test_insulation': post_test_insulation
        }

        # Validate test results
        result_validation = validate_test_results(test_results)

        # Compile complete results
        complete_results = {
            'status': 'completed',
            'test_info': {
                'protocol_id': self.protocol_id,
                'protocol_name': self.protocol_name,
                'standard': self.standard,
                'version': self.version,
                'test_date': self.test_date.isoformat(),
                'test_operator': module_specs.get('operator', 'System')
            },
            'module_info': {
                'serial_number': serial_number,
                'model': model,
                'manufacturer': module_specs.get('manufacturer', 'Unknown'),
                'system_voltage': system_voltage
            },
            'test_parameters': {
                'test_voltage': validated_params['test_voltage'],
                'calculated_voltage': voltage_calc['test_voltage'],
                'voltage_formula': voltage_calc['formula'],
                'test_duration': validated_params['test_duration'],
                'frequency': validated_params['frequency'],
                'ramp_rate': validated_params['ramp_rate']
            },
            'environmental_conditions': {
                'temperature': environmental_conditions.get('temperature'),
                'humidity': environmental_conditions.get('humidity'),
                'pressure': environmental_conditions.get('pressure'),
                'conditions_status': env_validation['status']
            },
            'test_measurements': {
                'max_leakage_current': round(max_leakage, 2),
                'avg_leakage_current': round(avg_leakage, 2),
                'hold_phase_max_leakage': round(hold_max_leakage, 2),
                'hold_phase_avg_leakage': round(hold_avg_leakage, 2),
                'post_test_insulation': round(post_test_insulation, 1),
                'breakdown_occurred': breakdown_occurred
            },
            'test_result': {
                'result': result_validation['test_result'],
                'risk_score': round(result_validation['risk_score'], 3),
                'risk_level': result_validation['risk_level'],
                'reasons': result_validation['pass_fail_reasons'],
                'recommendations': result_validation['recommendations']
            },
            'validation': {
                'parameters': param_validation,
                'environment': env_validation,
                'results': result_validation
            },
            'raw_data': test_data.to_dict('records'),
            'data_summary': {
                'total_samples': len(test_data),
                'test_duration_actual': test_data['time'].max(),
                'phases': test_data['phase'].unique().tolist()
            }
        }

        return complete_results

    def generate_test_report_html(self, test_results: Dict[str, Any]) -> str:
        """
        Generate HTML test report.

        Args:
            test_results: Complete test results dictionary

        Returns:
            HTML string containing formatted test report
        """
        if test_results.get('status') == 'error':
            return self._generate_error_report_html(test_results)

        test_info = test_results['test_info']
        module_info = test_results['module_info']
        test_params = test_results['test_parameters']
        env_cond = test_results['environmental_conditions']
        measurements = test_results['test_measurements']
        result = test_results['test_result']

        # Determine result color
        result_colors = {
            'PASS': '#2ECC71',
            'MARGINAL': '#F39C12',
            'FAIL': '#E74C3C'
        }
        result_color = result_colors.get(result['result'], '#95A5A6')

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>DIEL-001 Test Report - {module_info['serial_number']}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 1000px;
                    margin: 40px auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .report-container {{
                    background-color: white;
                    padding: 40px;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .header {{
                    text-align: center;
                    border-bottom: 3px solid #004E89;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .header h1 {{
                    color: #004E89;
                    margin: 0;
                    font-size: 28px;
                }}
                .header h2 {{
                    color: #666;
                    margin: 10px 0 0 0;
                    font-size: 18px;
                    font-weight: normal;
                }}
                .result-banner {{
                    background-color: {result_color};
                    color: white;
                    padding: 20px;
                    text-align: center;
                    border-radius: 5px;
                    margin: 20px 0;
                    font-size: 24px;
                    font-weight: bold;
                }}
                .section {{
                    margin: 30px 0;
                }}
                .section h3 {{
                    color: #004E89;
                    border-bottom: 2px solid #004E89;
                    padding-bottom: 10px;
                    margin-bottom: 15px;
                }}
                .info-grid {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 15px;
                    margin: 15px 0;
                }}
                .info-item {{
                    display: flex;
                    justify-content: space-between;
                    padding: 10px;
                    background-color: #f8f9fa;
                    border-radius: 4px;
                }}
                .info-label {{
                    font-weight: bold;
                    color: #555;
                }}
                .info-value {{
                    color: #000;
                }}
                .metric-card {{
                    background-color: #f8f9fa;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 10px 0;
                    border-left: 4px solid #004E89;
                }}
                .metric-label {{
                    font-size: 14px;
                    color: #666;
                    margin-bottom: 5px;
                }}
                .metric-value {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #000;
                }}
                .metric-unit {{
                    font-size: 16px;
                    color: #666;
                }}
                .recommendations {{
                    background-color: #E8F4F8;
                    padding: 20px;
                    border-radius: 5px;
                    border-left: 4px solid #3498DB;
                }}
                .recommendations ul {{
                    margin: 10px 0;
                    padding-left: 20px;
                }}
                .recommendations li {{
                    margin: 8px 0;
                    color: #333;
                }}
                .footer {{
                    margin-top: 40px;
                    padding-top: 20px;
                    border-top: 2px solid #ddd;
                    text-align: center;
                    color: #666;
                    font-size: 12px;
                }}
                .risk-indicator {{
                    display: inline-block;
                    padding: 5px 15px;
                    border-radius: 20px;
                    font-weight: bold;
                    background-color: {result_color};
                    color: white;
                }}
            </style>
        </head>
        <body>
            <div class="report-container">
                <div class="header">
                    <h1>{test_info['protocol_name']}</h1>
                    <h2>{test_info['standard']} - Test Report</h2>
                </div>

                <div class="result-banner">
                    TEST RESULT: {result['result']}
                </div>

                <div class="section">
                    <h3>Module Information</h3>
                    <div class="info-grid">
                        <div class="info-item">
                            <span class="info-label">Serial Number:</span>
                            <span class="info-value">{module_info['serial_number']}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Model:</span>
                            <span class="info-value">{module_info['model']}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Manufacturer:</span>
                            <span class="info-value">{module_info['manufacturer']}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">System Voltage:</span>
                            <span class="info-value">{module_info['system_voltage']}V</span>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <h3>Test Information</h3>
                    <div class="info-grid">
                        <div class="info-item">
                            <span class="info-label">Test Date:</span>
                            <span class="info-value">{test_info['test_date'][:19]}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Protocol Version:</span>
                            <span class="info-value">{test_info['version']}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Test Operator:</span>
                            <span class="info-value">{test_info['test_operator']}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Standard:</span>
                            <span class="info-value">{test_info['standard']}</span>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <h3>Test Parameters</h3>
                    <div class="metric-card">
                        <div class="metric-label">Test Voltage</div>
                        <div class="metric-value">
                            {test_params['test_voltage']} <span class="metric-unit">V</span>
                        </div>
                        <div style="margin-top: 5px; font-size: 12px; color: #666;">
                            Formula: {test_params['voltage_formula']}
                        </div>
                    </div>
                    <div class="info-grid">
                        <div class="info-item">
                            <span class="info-label">Test Duration:</span>
                            <span class="info-value">{test_params['test_duration']}s</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Frequency:</span>
                            <span class="info-value">{test_params['frequency']} Hz</span>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <h3>Environmental Conditions</h3>
                    <div class="info-grid">
                        <div class="info-item">
                            <span class="info-label">Temperature:</span>
                            <span class="info-value">{env_cond['temperature']}°C</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Humidity:</span>
                            <span class="info-value">{env_cond['humidity']}%RH</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Pressure:</span>
                            <span class="info-value">{env_cond['pressure']} kPa</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Status:</span>
                            <span class="info-value">{env_cond['conditions_status'].upper()}</span>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <h3>Test Measurements</h3>
                    <div class="metric-card">
                        <div class="metric-label">Maximum Leakage Current</div>
                        <div class="metric-value">
                            {measurements['max_leakage_current']} <span class="metric-unit">μA</span>
                        </div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Average Leakage Current</div>
                        <div class="metric-value">
                            {measurements['avg_leakage_current']} <span class="metric-unit">μA</span>
                        </div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Post-Test Insulation Resistance</div>
                        <div class="metric-value">
                            {measurements['post_test_insulation']} <span class="metric-unit">MΩ</span>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <h3>Test Result Analysis</h3>
                    <div class="metric-card">
                        <div class="metric-label">Risk Score</div>
                        <div class="metric-value">
                            {result['risk_score']} <span class="risk-indicator">{result['risk_level'].upper()}</span>
                        </div>
                    </div>
                    <div class="recommendations">
                        <h4 style="margin-top: 0; color: #004E89;">Reasons:</h4>
                        <ul>
                            {''.join([f"<li>{reason}</li>" for reason in result['reasons']])}
                        </ul>
                    </div>
                </div>

                <div class="section">
                    <div class="recommendations">
                        <h4 style="margin-top: 0; color: #004E89;">Recommendations:</h4>
                        <ul>
                            {''.join([f"<li>{rec}</li>" for rec in result['recommendations']])}
                        </ul>
                    </div>
                </div>

                <div class="footer">
                    <p>This report was generated automatically by the Solar PPA Financial Platform</p>
                    <p>{test_info['protocol_id']} - {test_info['protocol_name']} - Version {test_info['version']}</p>
                    <p>© 2025 Solar PPA Platform. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """

        return html

    def _generate_error_report_html(self, error_results: Dict[str, Any]) -> str:
        """Generate HTML report for test errors."""
        errors = error_results.get('errors', ['Unknown error'])
        message = error_results.get('message', 'Test could not be completed')

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>DIEL-001 Test Error Report</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 40px auto;
                    padding: 20px;
                }}
                .error-container {{
                    background-color: #FEE;
                    border: 2px solid #E74C3C;
                    border-radius: 5px;
                    padding: 30px;
                }}
                h1 {{
                    color: #E74C3C;
                }}
                ul {{
                    color: #C0392B;
                }}
            </style>
        </head>
        <body>
            <div class="error-container">
                <h1>Test Error</h1>
                <p><strong>{message}</strong></p>
                <h3>Errors:</h3>
                <ul>
                    {''.join([f"<li>{error}</li>" for error in errors])}
                </ul>
            </div>
        </body>
        </html>
        """
        return html

    def export_test_data_csv(self, test_results: Dict[str, Any]) -> str:
        """
        Export test data to CSV format.

        Args:
            test_results: Complete test results dictionary

        Returns:
            CSV string containing test data
        """
        if 'raw_data' not in test_results:
            return ""

        df = pd.DataFrame(test_results['raw_data'])
        return df.to_csv(index=False)
