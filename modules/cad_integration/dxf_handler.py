"""DXF file handling using ezdxf."""

import ezdxf
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class DXFHandler:
    """Handle DXF file import/export."""

    def __init__(self):
        """Initialize DXF handler."""
        self.doc = None

    def create_new(self) -> ezdxf.document.Drawing:
        """Create new DXF document."""
        self.doc = ezdxf.new('R2010')
        return self.doc

    def load(self, filepath: str) -> ezdxf.document.Drawing:
        """Load existing DXF file."""
        try:
            self.doc = ezdxf.readfile(filepath)
            return self.doc
        except Exception as e:
            logger.error(f"Failed to load DXF: {e}")
            return None

    def save(self, filepath: str) -> bool:
        """Save DXF file."""
        if self.doc is None:
            return False
        try:
            self.doc.saveas(filepath)
            return True
        except Exception as e:
            logger.error(f"Failed to save DXF: {e}")
            return False

    def add_polyline(self, points: List[Tuple[float, float]], layer: str = '0'):
        """Add polyline to DXF."""
        if self.doc is None:
            self.create_new()

        msp = self.doc.modelspace()
        msp.add_lwpolyline(points, dxfattribs={'layer': layer})

    def add_rectangle(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        layer: str = '0'
    ):
        """Add rectangle to DXF."""
        points = [
            (x, y),
            (x + width, y),
            (x + width, y + height),
            (x, y + height),
            (x, y)
        ]
        self.add_polyline(points, layer)
