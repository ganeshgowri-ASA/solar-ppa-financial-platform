"""
Project-wide constants and configuration values.

This module defines constants used throughout the application for consistency
and maintainability.
"""

from enum import Enum
from typing import Dict, List, Tuple

# Version Information
APP_VERSION = "1.0.0"
APP_NAME = "Solar PPA Financial Platform"

# Default Map Configuration
DEFAULT_MAP_CENTER: Tuple[float, float] = (20.5937, 78.9629)  # India center
DEFAULT_ZOOM: int = 5
MIN_ZOOM: int = 3
MAX_ZOOM: int = 20

# Area Units
class AreaUnit(str, Enum):
    """Enumeration of supported area units."""
    SQUARE_METERS = "sqm"
    SQUARE_FEET = "sqft"
    ACRES = "acres"
    HECTARES = "hectares"

AREA_UNITS: List[str] = [unit.value for unit in AreaUnit]

# Conversion Factors (to square meters)
CONVERSION_FACTORS: Dict[str, float] = {
    AreaUnit.SQUARE_METERS: 1.0,
    AreaUnit.SQUARE_FEET: 0.092903,
    AreaUnit.ACRES: 4046.86,
    AreaUnit.HECTARES: 10000.0,
}

# Unit Display Names
UNIT_DISPLAY_NAMES: Dict[str, str] = {
    AreaUnit.SQUARE_METERS: "Square Meters (m²)",
    AreaUnit.SQUARE_FEET: "Square Feet (ft²)",
    AreaUnit.ACRES: "Acres",
    AreaUnit.HECTARES: "Hectares (ha)",
}

# Validation Constants
class ValidationLimits:
    """Validation limits for site survey data."""
    MIN_AREA_SQM: float = 100.0
    MAX_AREA_SQM: float = 10_000_000.0  # 10 sq km
    MIN_POLYGON_POINTS: int = 3
    MAX_POLYGON_POINTS: int = 1000
    MIN_LATITUDE: float = -90.0
    MAX_LATITUDE: float = 90.0
    MIN_LONGITUDE: float = -180.0
    MAX_LONGITUDE: float = 180.0
    MIN_SETBACK_M: float = 0.0
    MAX_SETBACK_M: float = 50.0
    DEFAULT_SETBACK_M: float = 5.0

# Database Constants
class DatabaseTables:
    """Database table names."""
    SITES = "sites"
    BOUNDARIES = "boundaries"
    SECTORS = "sectors"
    PROJECTS = "projects"

# Export Formats
class ExportFormat(str, Enum):
    """Supported export formats."""
    GEOJSON = "geojson"
    KML = "kml"
    CSV = "csv"
    SHAPEFILE = "shp"

EXPORT_FORMATS: List[str] = [fmt.value for fmt in ExportFormat]

# Map Tile Layers
class TileLayer(str, Enum):
    """Available map tile layers."""
    OPENSTREETMAP = "OpenStreetMap"
    SATELLITE = "Satellite"
    CARTODB_LIGHT = "CartoDB Light"
    CARTODB_DARK = "CartoDB Dark"

TILE_LAYER_URLS: Dict[str, str] = {
    TileLayer.OPENSTREETMAP: "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    TileLayer.SATELLITE: (
        "https://server.arcgisonline.com/ArcGIS/rest/services/"
        "World_Imagery/MapServer/tile/{z}/{y}/{x}"
    ),
    TileLayer.CARTODB_LIGHT: (
        "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
    ),
    TileLayer.CARTODB_DARK: (
        "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
    ),
}

# Drawing Tool Types
class DrawingTool(str, Enum):
    """Available drawing tools."""
    POLYGON = "polygon"
    RECTANGLE = "rectangle"
    CIRCLE = "circle"
    MARKER = "marker"

# Colors for Map Visualization
class MapColors:
    """Color scheme for map visualizations."""
    SITE_BOUNDARY = "#FF4B4B"
    SETBACK_BOUNDARY = "#FFA500"
    SECTOR = "#0066FF"
    SELECTED = "#00FF00"
    MARKER = "#FF0000"

# Session State Keys
class SessionKeys:
    """Keys for Streamlit session state."""
    CURRENT_SITE = "current_site"
    SITE_BOUNDARIES = "site_boundaries"
    SELECTED_LOCATION = "selected_location"
    MAP_CENTER = "map_center"
    MAP_ZOOM = "map_zoom"
    DRAWING_MODE = "drawing_mode"
    SECTORS = "sectors"
    EXPORT_DATA = "export_data"

# Error Messages
class ErrorMessages:
    """Standard error messages."""
    INVALID_COORDINATES = "Invalid coordinates provided"
    INVALID_POLYGON = "Invalid polygon geometry"
    AREA_TOO_SMALL = f"Site area must be at least {ValidationLimits.MIN_AREA_SQM} m²"
    AREA_TOO_LARGE = f"Site area cannot exceed {ValidationLimits.MAX_AREA_SQM} m²"
    NO_API_KEY = "Google Maps API key not configured"
    GEOCODING_FAILED = "Failed to geocode address"
    DATABASE_ERROR = "Database operation failed"
    EXPORT_FAILED = "Failed to export data"

# Success Messages
class SuccessMessages:
    """Standard success messages."""
    SITE_SAVED = "Site saved successfully"
    DATA_EXPORTED = "Data exported successfully"
    BOUNDARY_UPDATED = "Boundary updated successfully"
    SECTOR_CREATED = "Sector created successfully"

# File Paths
class FilePaths:
    """Standard file paths."""
    CONFIG_DIR = "config"
    DATA_DIR = "data"
    LOGS_DIR = "logs"
    EXPORTS_DIR = "exports"
    TEMP_DIR = "temp"

# API Configuration
class APIConfig:
    """API-related configuration."""
    TIMEOUT_SECONDS = 30
    MAX_RETRIES = 3
    RETRY_DELAY_SECONDS = 1
    RATE_LIMIT_PER_MINUTE = 60

# UI Configuration
class UIConfig:
    """UI-related configuration."""
    PAGE_TITLE = "Solar PPA Financial Platform"
    PAGE_ICON = "🌞"
    LAYOUT = "wide"
    SIDEBAR_STATE = "expanded"
