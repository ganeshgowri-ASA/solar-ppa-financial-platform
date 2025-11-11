"""
Location selector for site survey module.

This module provides functionality for location selection using:
- Address geocoding
- Reverse geocoding (coordinates to address)
- Google Maps API integration
- Coordinate validation
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import googlemaps
from loguru import logger

from core.constants import ErrorMessages
from core.utils import load_api_keys, validate_coordinates


@dataclass
class Location:
    """Data class for location information."""

    latitude: float
    longitude: float
    address: Optional[str] = None
    place_id: Optional[str] = None
    formatted_address: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert location to dictionary."""
        return {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "address": self.address,
            "place_id": self.place_id,
            "formatted_address": self.formatted_address,
        }


class LocationSelector:
    """
    Location selector for geocoding and reverse geocoding operations.
    
    Provides methods to:
    - Geocode addresses to coordinates
    - Reverse geocode coordinates to addresses
    - Validate coordinates
    - Search for places
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize location selector with Google Maps API key.

        Args:
            api_key: Google Maps API key (loaded from config if None)
        
        Raises:
            ValueError: If API key is not provided and not found in config
        """
        if api_key is None:
            # Load from config
            keys = load_api_keys()
            if "google_maps" in keys and "api_key" in keys["google_maps"]:
                api_key = keys["google_maps"]["api_key"]
            else:
                logger.error("Google Maps API key not found in configuration")
                api_key = None

        self.api_key = api_key
        self.gmaps_client = None
        
        if self.api_key and self.api_key != "YOUR_GOOGLE_MAPS_API_KEY_HERE":
            try:
                self.gmaps_client = googlemaps.Client(key=self.api_key)
                logger.info("Google Maps client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Google Maps client: {e}")
                self.gmaps_client = None
        else:
            logger.warning(
                "Google Maps API key not configured. "
                "Geocoding features will be disabled."
            )

    def geocode_address(self, address: str) -> Optional[Location]:
        """
        Geocode an address to geographic coordinates.

        Args:
            address: Address string to geocode

        Returns:
            Location object or None if geocoding fails
        """
        if not self.gmaps_client:
            logger.error(ErrorMessages.NO_API_KEY)
            return None

        try:
            logger.info(f"Geocoding address: {address}")
            results = self.gmaps_client.geocode(address)
            
            if not results:
                logger.warning(f"No results found for address: {address}")
                return None

            result = results[0]
            geometry = result["geometry"]["location"]
            
            location = Location(
                latitude=geometry["lat"],
                longitude=geometry["lng"],
                address=address,
                place_id=result.get("place_id"),
                formatted_address=result.get("formatted_address"),
            )
            
            logger.info(
                f"Geocoded successfully: {location.latitude}, {location.longitude}"
            )
            return location

        except Exception as e:
            logger.error(f"Error geocoding address: {e}")
            return None

    def reverse_geocode(
        self, latitude: float, longitude: float
    ) -> Optional[Location]:
        """
        Reverse geocode coordinates to an address.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            Location object or None if reverse geocoding fails
        """
        # Validate coordinates
        is_valid, error_msg = validate_coordinates(latitude, longitude)
        if not is_valid:
            logger.error(f"Invalid coordinates: {error_msg}")
            return None

        if not self.gmaps_client:
            # Return location without address if API not available
            return Location(latitude=latitude, longitude=longitude)

        try:
            logger.info(f"Reverse geocoding: {latitude}, {longitude}")
            results = self.gmaps_client.reverse_geocode((latitude, longitude))
            
            if not results:
                logger.warning("No results found for coordinates")
                return Location(latitude=latitude, longitude=longitude)

            result = results[0]
            
            location = Location(
                latitude=latitude,
                longitude=longitude,
                place_id=result.get("place_id"),
                formatted_address=result.get("formatted_address"),
                address=result.get("formatted_address"),
            )
            
            logger.info(f"Reverse geocoded: {location.formatted_address}")
            return location

        except Exception as e:
            logger.error(f"Error reverse geocoding: {e}")
            return Location(latitude=latitude, longitude=longitude)

    def search_places(
        self, query: str, location: Optional[Tuple[float, float]] = None, radius: int = 5000
    ) -> list:
        """
        Search for places using Google Places API.

        Args:
            query: Search query
            location: Center location (latitude, longitude) for proximity search
            radius: Search radius in meters

        Returns:
            List of place results
        """
        if not self.gmaps_client:
            logger.error(ErrorMessages.NO_API_KEY)
            return []

        try:
            logger.info(f"Searching places: {query}")
            
            if location:
                results = self.gmaps_client.places_nearby(
                    location=location, radius=radius, keyword=query
                )
            else:
                results = self.gmaps_client.places(query=query)
            
            places = results.get("results", [])
            logger.info(f"Found {len(places)} places")
            return places

        except Exception as e:
            logger.error(f"Error searching places: {e}")
            return []

    def validate_location(
        self, latitude: float, longitude: float
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a location's coordinates.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            Tuple of (is_valid, error_message)
        """
        return validate_coordinates(latitude, longitude)

    def get_place_details(self, place_id: str) -> Optional[Dict]:
        """
        Get detailed information about a place.

        Args:
            place_id: Google Place ID

        Returns:
            Place details dictionary or None if request fails
        """
        if not self.gmaps_client:
            logger.error(ErrorMessages.NO_API_KEY)
            return None

        try:
            logger.info(f"Getting place details for: {place_id}")
            result = self.gmaps_client.place(place_id)
            return result.get("result")

        except Exception as e:
            logger.error(f"Error getting place details: {e}")
            return None

    @staticmethod
    def format_coordinates(
        latitude: float, longitude: float, decimals: int = 6
    ) -> str:
        """
        Format coordinates as string.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            decimals: Number of decimal places

        Returns:
            Formatted coordinate string
        """
        return f"{latitude:.{decimals}f}, {longitude:.{decimals}f}"

    @staticmethod
    def parse_coordinates(coord_string: str) -> Optional[Tuple[float, float]]:
        """
        Parse coordinate string to latitude/longitude tuple.

        Args:
            coord_string: Coordinate string (e.g., "12.34, 56.78")

        Returns:
            Tuple of (latitude, longitude) or None if parsing fails
        """
        try:
            parts = coord_string.split(",")
            if len(parts) != 2:
                return None

            latitude = float(parts[0].strip())
            longitude = float(parts[1].strip())

            is_valid, _ = validate_coordinates(latitude, longitude)
            if not is_valid:
                return None

            return (latitude, longitude)

        except (ValueError, AttributeError):
            return None
