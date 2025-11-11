# DXF Templates

This directory contains DXF template files for solar PV array layouts.

## Generating the Template

To generate the layout template DXF file, run:

```bash
python create_template.py
```

This will create `layout_template.dxf` with standardized layers including:
- SITE_BOUNDARY
- MODULES
- STRINGS
- PATHWAYS
- FOUNDATIONS
- CABLES
- EQUIPMENT
- DIMENSIONS
- TEXT
- ELEVATIONS
- SECTIONS

## Using Templates

Templates can be imported and used as starting points for new solar array layouts. They include properly configured layers, colors, and linetypes compatible with AutoCAD and other CAD software.

## Requirements

- ezdxf >= 1.1.0

Install with:
```bash
pip install ezdxf>=1.1.0
```
