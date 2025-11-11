"""
Script to create DXF layout template file.

This script generates a template DXF file with standard layers
and setup for solar PV array layouts.
"""

import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from modules.cad_integration.dxf_handler import DXFHandler
except ImportError:
    print("Error: Could not import DXFHandler. Make sure ezdxf is installed.")
    print("Run: pip install ezdxf>=1.1.0")
    sys.exit(1)


def create_template():
    """Create and save DXF template file."""
    handler = DXFHandler()

    # Get template path
    template_dir = os.path.dirname(os.path.abspath(__file__))
    template_path = os.path.join(template_dir, 'layout_template.dxf')

    # Create template
    print("Creating DXF template...")
    handler.create_template(template_path)

    print(f"Template created successfully: {template_path}")
    print("\nTemplate includes the following layers:")
    for layer_name in handler.LAYERS.keys():
        print(f"  - {layer_name}")


if __name__ == '__main__':
    create_template()
