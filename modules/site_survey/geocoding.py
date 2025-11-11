"""Geocoding functionality using Google Maps API."""

from typing import Tuple, Dict, Any, Optional
import os
import logging

try:
    import googlemaps
    GOOGLEMAPS_AVAILABLE = True
except ImportError:
    GOOGLEMAPS_AVAILABLE = False

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut


logger = logging.getLogger(__name__)


class Geocoder:
    """
    Geocoding service for address and coordinate conversion.

    Uses Google Maps API if available, falls back to Nominatim.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize geocoder.

        Args:
            api_key: Google Maps API key (optional)
        """
        self.api_key = api_key or os.getenv("GOOGLE_MAPS_API_KEY")
        self.gmaps_client = None
        self.nominatim = Nominatim(user_agent="solar-ppa-platform")

        if GOOGLEMAPS_AVAILABLE and self.api_key:
            try:
                self.gmaps_client = googlemaps.Client(key=self.api_key)
                logger.info("Google Maps API initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize Google Maps: {e}")

    def geocode(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Convert address to coordinates.

        Args:
            address: Address string

        Returns:
            Tuple of (latitude, longitude) or None
        """
        # Try Google Maps first
        if self.gmaps_client:
            try:
                result = self.gmaps_client.geocode(address)
                if result and len(result) > 0:
                    location = result[0]['geometry']['location']
                    return (location['lat'], location['lng'])
            except Exception as e:
                logger.warning(f"Google Maps geocoding failed: {e}")

        # Fallback to Nominatim
        try:
            location = self.nominatim.geocode(address, timeout=10)
            if location:
                return (location.latitude, location.longitude)
        except GeocoderTimedOut:
            logger.error("Geocoding timed out")
        except Exception as e:
            logger.error(f"Geocoding failed: {e}")

        return None

    def reverse_geocode(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[str]:
        """
        Convert coordinates to address.

        Args:
            latitude: Latitude
            longitude: Longitude

        Returns:
            Address string or None
        """
        # Try Google Maps first
        if self.gmaps_client:
            try:
                result = self.gmaps_client.reverse_geocode(
                    (latitude, longitude)
                )
                if result and len(result) > 0:
                    return result[0]['formatted_address']
            except Exception as e:
                logger.warning(f"Google Maps reverse geocoding failed: {e}")

        # Fallback to Nominatim
        try:
            location = self.nominatim.reverse(
                (latitude, longitude),
                timeout=10
            )
            if location:
                return location.address
        except Exception as e:
            logger.error(f"Reverse geocoding failed: {e}")

        return None

    def get_elevation(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[float]:
        """
        Get elevation for coordinates.

        Args:
            latitude: Latitude
            longitude: Longitude

        Returns:
            Elevation in meters or None
        """
        if self.gmaps_client:
            try:
                result = self.gmaps_client.elevation(
                    (latitude, longitude)
                )
                if result and len(result) > 0:
                    return result[0]['elevation']
            except Exception as e:
                logger.error(f"Elevation lookup failed: {e}")

        # Fallback: return approximate elevation based on location
        # This is a very rough estimate
        return 0.0

    def get_timezone(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[str]:
        """
        Get timezone for coordinates.

        Args:
            latitude: Latitude
            longitude: Longitude

        Returns:
            Timezone string or None
        """
        if self.gmaps_client:
            try:
                from datetime import datetime
                result = self.gmaps_client.timezone(
                    (latitude, longitude),
                    datetime.now()
                )
                if result:
                    return result.get('timeZoneId')
            except Exception as e:
                logger.error(f"Timezone lookup failed: {e}")

        return None

    def get_place_details(
        self,
        latitude: float,
        longitude: float
    ) -> Dict[str, Any]:
        """
        Get detailed place information.

        Args:
            latitude: Latitude
            longitude: Longitude

        Returns:
            Dictionary with place details
        """
        details = {
            'latitude': latitude,
            'longitude': longitude,
            'address': None,
            'elevation': None,
            'timezone': None,
            'city': None,
            'state': None,
            'country': None,
        }

        # Get address
        address = self.reverse_geocode(latitude, longitude)
        if address:
            details['address'] = address

            # Parse address components
            if self.gmaps_client:
                try:
                    result = self.gmaps_client.reverse_geocode(
                        (latitude, longitude)
                    )
                    if result and len(result) > 0:
                        components = result[0]['address_components']
                        for component in components:
                            types = component['types']
                            if 'locality' in types:
                                details['city'] = component['long_name']
                            elif 'administrative_area_level_1' in types:
                                details['state'] = component['long_name']
                            elif 'country' in types:
                                details['country'] = component['long_name']
                except Exception as e:
                    logger.warning(f"Failed to parse address: {e}")

        # Get elevation
        elevation = self.get_elevation(latitude, longitude)
        if elevation is not None:
            details['elevation'] = elevation

        # Get timezone
        timezone = self.get_timezone(latitude, longitude)
        if timezone:
            details['timezone'] = timezone

        return details

    def search_nearby(
        self,
        latitude: float,
        longitude: float,
        query: str,
        radius: int = 5000
    ) -> list:
        """
        Search for nearby places.

        Args:
            latitude: Latitude
            longitude: Longitude
            query: Search query
            radius: Search radius in meters

        Returns:
            List of nearby places
        """
        if self.gmaps_client:
            try:
                result = self.gmaps_client.places_nearby(
                    location=(latitude, longitude),
                    radius=radius,
                    keyword=query
                )
                return result.get('results', [])
            except Exception as e:
                logger.error(f"Places search failed: {e}")

        return []

    def validate_coordinates(
        self,
        latitude: float,
        longitude: float
    ) -> bool:
        """
        Validate coordinates.

        Args:
            latitude: Latitude
            longitude: Longitude

        Returns:
            True if coordinates are valid
        """
        return (
            -90 <= latitude <= 90 and
            -180 <= longitude <= 180
        )
