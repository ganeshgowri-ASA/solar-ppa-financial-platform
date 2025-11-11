"""
Session state management utilities for Streamlit application.

This module provides helpers for managing Streamlit session state
and ensuring data persistence across reruns.
"""

from typing import Any, Dict, Optional

import streamlit as st
from loguru import logger

from core.constants import SessionKeys


def init_session_state(defaults: Optional[Dict[str, Any]] = None) -> None:
    """
    Initialize session state with default values.

    Args:
        defaults: Dictionary of default values to set
    """
    if defaults:
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
                logger.debug(f"Initialized session state key: {key}")


def get_session_value(key: str, default: Any = None) -> Any:
    """
    Get value from session state.

    Args:
        key: Session state key
        default: Default value if key doesn't exist

    Returns:
        Value from session state or default
    """
    return st.session_state.get(key, default)


def set_session_value(key: str, value: Any) -> None:
    """
    Set value in session state.

    Args:
        key: Session state key
        value: Value to set
    """
    st.session_state[key] = value
    logger.debug(f"Set session state key: {key}")


def clear_session_state(keys: Optional[list] = None) -> None:
    """
    Clear session state keys.

    Args:
        keys: List of keys to clear (clears all if None)
    """
    if keys is None:
        # Clear all keys
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        logger.info("Cleared all session state")
    else:
        # Clear specified keys
        for key in keys:
            if key in st.session_state:
                del st.session_state[key]
                logger.debug(f"Cleared session state key: {key}")


def has_session_value(key: str) -> bool:
    """
    Check if session state has a key.

    Args:
        key: Session state key

    Returns:
        True if key exists
    """
    return key in st.session_state


def update_session_values(updates: Dict[str, Any]) -> None:
    """
    Update multiple session state values.

    Args:
        updates: Dictionary of key-value pairs to update
    """
    for key, value in updates.items():
        st.session_state[key] = value
    logger.debug(f"Updated {len(updates)} session state keys")


def get_site_data() -> Optional[Dict]:
    """
    Get current site data from session state.

    Returns:
        Site data dictionary or None
    """
    return get_session_value(SessionKeys.CURRENT_SITE)


def set_site_data(site_data: Dict) -> None:
    """
    Set current site data in session state.

    Args:
        site_data: Site data dictionary
    """
    set_session_value(SessionKeys.CURRENT_SITE, site_data)


def get_boundaries() -> Optional[Dict]:
    """
    Get site boundaries from session state.

    Returns:
        Boundaries dictionary or None
    """
    return get_session_value(SessionKeys.SITE_BOUNDARIES)


def set_boundaries(boundaries: Dict) -> None:
    """
    Set site boundaries in session state.

    Args:
        boundaries: Boundaries dictionary
    """
    set_session_value(SessionKeys.SITE_BOUNDARIES, boundaries)


def get_map_state() -> tuple:
    """
    Get map center and zoom from session state.

    Returns:
        Tuple of (center, zoom)
    """
    center = get_session_value(SessionKeys.MAP_CENTER, [20.5937, 78.9629])
    zoom = get_session_value(SessionKeys.MAP_ZOOM, 5)
    return center, zoom


def set_map_state(center: list, zoom: int) -> None:
    """
    Set map center and zoom in session state.

    Args:
        center: Map center [lat, lon]
        zoom: Map zoom level
    """
    set_session_value(SessionKeys.MAP_CENTER, center)
    set_session_value(SessionKeys.MAP_ZOOM, zoom)


def clear_site_data() -> None:
    """Clear all site-related data from session state."""
    clear_session_state([
        SessionKeys.CURRENT_SITE,
        SessionKeys.SITE_BOUNDARIES,
        SessionKeys.SECTORS,
        SessionKeys.EXPORT_DATA,
    ])
    logger.info("Cleared site data from session")


class SessionStateManager:
    """
    Context manager for session state operations.
    
    Provides a clean interface for managing session state
    within a specific context.
    """

    def __init__(self, key_prefix: str = ""):
        """
        Initialize session state manager.

        Args:
            key_prefix: Prefix for all keys managed by this instance
        """
        self.key_prefix = key_prefix

    def _prefixed_key(self, key: str) -> str:
        """Get prefixed key name."""
        return f"{self.key_prefix}{key}" if self.key_prefix else key

    def get(self, key: str, default: Any = None) -> Any:
        """Get value with prefixed key."""
        return get_session_value(self._prefixed_key(key), default)

    def set(self, key: str, value: Any) -> None:
        """Set value with prefixed key."""
        set_session_value(self._prefixed_key(key), value)

    def has(self, key: str) -> bool:
        """Check if prefixed key exists."""
        return has_session_value(self._prefixed_key(key))

    def clear(self, key: str) -> None:
        """Clear prefixed key."""
        clear_session_state([self._prefixed_key(key)])

    def clear_all(self) -> None:
        """Clear all keys with this prefix."""
        if self.key_prefix:
            keys_to_clear = [
                key for key in st.session_state.keys()
                if key.startswith(self.key_prefix)
            ]
            clear_session_state(keys_to_clear)
        else:
            clear_session_state()
