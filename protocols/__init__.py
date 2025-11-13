"""
Test Protocols Package

This package contains test protocol implementations for solar PV module testing
according to IEC 61215 and other relevant standards.

Available Protocols:
- DIEL-001: Dielectric Withstand Test (IEC 61215 MQT02)
"""

from .diel_001_dielectric import DIEL001Protocol
from .diel_001_validation import validate_test_parameters, validate_environment

__all__ = [
    'DIEL001Protocol',
    'validate_test_parameters',
    'validate_environment',
]

__version__ = '1.0.0'
