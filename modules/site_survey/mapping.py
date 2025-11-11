"""Mapping functionality using Folium."""

from typing import List, Tuple, Dict, Any, Optional
import folium
from folium import plugins
import json


class MapGenerator:
    """
    Map generator using Folium for interactive maps.

    Supports polygon drawing, markers, and various map layers.
    """

    def __init__(
        self,
        center: Tuple[float, float] = (20.5937, 78.9629),
        zoom: int = 5
    ):
        """
        Initialize map generator.

        Args:
            center: Map center (latitude, longitude)
            zoom: Initial zoom level
        """
        self.center = center
        self.zoom = zoom
        self.map: Optional[folium.Map] = None

    def create_base_map(
        self,
        tiles: str = "OpenStreetMap",
        attribution: Optional[str] = None
    ) -> folium.Map:
        """
        Create base map.

        Args:
            tiles: Tile layer (OpenStreetMap, Stamen Terrain, etc.)
            attribution: Attribution text

        Returns:
            Folium Map object
        """
        self.map = folium.Map(
            location=self.center,
            zoom_start=self.zoom,
            tiles=tiles,
            attribution=attribution
        )

        # Add layer control
        folium.LayerControl().add_to(self.map)

        return self.map

    def add_satellite_layer(self) -> None:
        """Add satellite imagery layer."""
        if self.map is None:
            raise ValueError("Map not initialized. Call create_base_map() first.")

        folium.TileLayer(
            tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
            attr='Esri',
            name='Satellite',
            overlay=False,
            control=True
        ).add_to(self.map)

    def add_terrain_layer(self) -> None:
        """Add terrain layer."""
        if self.map is None:
            raise ValueError("Map not initialized.")

        folium.TileLayer(
            tiles='Stamen Terrain',
            name='Terrain',
            overlay=False,
            control=True
        ).add_to(self.map)

    def add_polygon(
        self,
        coordinates: List[Tuple[float, float]],
        color: str = "#3388ff",
        fill_color: str = "#3388ff",
        fill_opacity: float = 0.4,
        weight: int = 2,
        popup_text: Optional[str] = None
    ) -> None:
        """
        Add polygon to map.

        Args:
            coordinates: List of (latitude, longitude) tuples
            color: Border color
            fill_color: Fill color
            fill_opacity: Fill opacity (0-1)
            weight: Border weight
            popup_text: Popup text on click
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        polygon = folium.Polygon(
            locations=coordinates,
            color=color,
            fill=True,
            fillColor=fill_color,
            fillOpacity=fill_opacity,
            weight=weight,
            popup=popup_text
        )
        polygon.add_to(self.map)

    def add_rectangle(
        self,
        bounds: List[Tuple[float, float]],
        color: str = "#3388ff",
        fill_opacity: float = 0.4
    ) -> None:
        """
        Add rectangle to map.

        Args:
            bounds: [[south, west], [north, east]]
            color: Rectangle color
            fill_opacity: Fill opacity (0-1)
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        folium.Rectangle(
            bounds=bounds,
            color=color,
            fill=True,
            fillOpacity=fill_opacity
        ).add_to(self.map)

    def add_marker(
        self,
        location: Tuple[float, float],
        popup_text: str = "",
        icon_color: str = "blue",
        icon: str = "info-sign"
    ) -> None:
        """
        Add marker to map.

        Args:
            location: (latitude, longitude)
            popup_text: Popup text
            icon_color: Icon color
            icon: Icon name
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        folium.Marker(
            location=location,
            popup=popup_text,
            icon=folium.Icon(color=icon_color, icon=icon)
        ).add_to(self.map)

    def add_circle_marker(
        self,
        location: Tuple[float, float],
        radius: float = 10,
        color: str = "#3388ff",
        fill_color: str = "#3388ff",
        popup_text: str = ""
    ) -> None:
        """
        Add circle marker to map.

        Args:
            location: (latitude, longitude)
            radius: Circle radius in pixels
            color: Border color
            fill_color: Fill color
            popup_text: Popup text
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        folium.CircleMarker(
            location=location,
            radius=radius,
            color=color,
            fillColor=fill_color,
            fillOpacity=0.6,
            popup=popup_text
        ).add_to(self.map)

    def add_drawing_tools(self) -> None:
        """Add drawing tools to map."""
        if self.map is None:
            raise ValueError("Map not initialized.")

        draw = plugins.Draw(
            export=True,
            filename='site_boundary.geojson',
            position='topleft',
            draw_options={
                'polyline': False,
                'rectangle': True,
                'polygon': True,
                'circle': False,
                'marker': True,
                'circlemarker': False,
            },
            edit_options={'edit': True}
        )
        draw.add_to(self.map)

    def add_fullscreen(self) -> None:
        """Add fullscreen button."""
        if self.map is None:
            raise ValueError("Map not initialized.")

        plugins.Fullscreen(
            position='topleft',
            title='Fullscreen',
            title_cancel='Exit Fullscreen',
            force_separate_button=True
        ).add_to(self.map)

    def add_measure_control(self) -> None:
        """Add measurement tools."""
        if self.map is None:
            raise ValueError("Map not initialized.")

        plugins.MeasureControl(
            position='bottomleft',
            primary_length_unit='meters',
            secondary_length_unit='kilometers',
            primary_area_unit='sqmeters',
            secondary_area_unit='acres'
        ).add_to(self.map)

    def add_minimap(self) -> None:
        """Add minimap."""
        if self.map is None:
            raise ValueError("Map not initialized.")

        minimap = plugins.MiniMap(toggle_display=True)
        minimap.add_to(self.map)

    def add_mouse_position(self) -> None:
        """Add mouse position display."""
        if self.map is None:
            raise ValueError("Map not initialized.")

        plugins.MousePosition(
            position='bottomright',
            separator=' | ',
            prefix='Coordinates:'
        ).add_to(self.map)

    def add_heat_map(
        self,
        points: List[Tuple[float, float, float]],
        min_opacity: float = 0.4,
        radius: int = 15
    ) -> None:
        """
        Add heat map layer.

        Args:
            points: List of (lat, lon, intensity) tuples
            min_opacity: Minimum opacity
            radius: Heat radius
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        plugins.HeatMap(
            points,
            min_opacity=min_opacity,
            radius=radius
        ).add_to(self.map)

    def fit_bounds(
        self,
        coordinates: List[Tuple[float, float]]
    ) -> None:
        """
        Fit map to coordinates bounds.

        Args:
            coordinates: List of (latitude, longitude) tuples
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        if len(coordinates) > 0:
            self.map.fit_bounds(coordinates)

    def save_map(self, filepath: str) -> None:
        """
        Save map to HTML file.

        Args:
            filepath: Output file path
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        self.map.save(filepath)

    def get_html(self) -> str:
        """
        Get map HTML representation.

        Returns:
            HTML string
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        return self.map._repr_html_()

    def add_project_info(
        self,
        location: Tuple[float, float],
        project_data: Dict[str, Any]
    ) -> None:
        """
        Add project information popup.

        Args:
            location: Popup location (latitude, longitude)
            project_data: Project information dictionary
        """
        if self.map is None:
            raise ValueError("Map not initialized.")

        # Create HTML popup
        html = f"""
        <div style="font-family: Arial, sans-serif; width: 250px;">
            <h4 style="color: #2C3E50; margin-bottom: 10px;">
                {project_data.get('name', 'Solar Project')}
            </h4>
            <table style="width: 100%; font-size: 12px;">
                <tr>
                    <td><b>Location:</b></td>
                    <td>{project_data.get('location', 'N/A')}</td>
                </tr>
                <tr>
                    <td><b>Area:</b></td>
                    <td>{project_data.get('area', 'N/A')}</td>
                </tr>
                <tr>
                    <td><b>Capacity:</b></td>
                    <td>{project_data.get('capacity', 'N/A')}</td>
                </tr>
                <tr>
                    <td><b>Elevation:</b></td>
                    <td>{project_data.get('elevation', 'N/A')}</td>
                </tr>
            </table>
        </div>
        """

        popup = folium.Popup(html, max_width=300)
        folium.Marker(
            location=location,
            popup=popup,
            icon=folium.Icon(color='green', icon='sun', prefix='fa')
        ).add_to(self.map)

    def create_complete_map(
        self,
        center: Tuple[float, float],
        coordinates: Optional[List[Tuple[float, float]]] = None,
        project_data: Optional[Dict[str, Any]] = None
    ) -> folium.Map:
        """
        Create complete map with all features.

        Args:
            center: Map center (latitude, longitude)
            coordinates: Site boundary coordinates
            project_data: Project information

        Returns:
            Folium Map object
        """
        self.center = center
        self.create_base_map()
        self.add_satellite_layer()
        self.add_terrain_layer()
        self.add_drawing_tools()
        self.add_fullscreen()
        self.add_measure_control()
        self.add_mouse_position()

        if coordinates and len(coordinates) >= 3:
            self.add_polygon(coordinates)
            self.fit_bounds(coordinates)

        if project_data:
            self.add_project_info(center, project_data)

        return self.map
