"""
CAD Viewer Component for visualizing solar array layouts.

This component provides interactive visualization of:
- Module layouts
- Row configurations
- Electrical strings
- Pathways
- Equipment placement
"""

import streamlit as st
from typing import Dict, List, Any, Optional
import numpy as np

try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches
    from matplotlib.patches import Rectangle, Polygon, Circle
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    st.warning("Matplotlib not available. Install with: pip install matplotlib")


class CADViewer:
    """
    Viewer component for CAD layouts.

    Provides visualization methods for solar array layouts
    using matplotlib for rendering.
    """

    def __init__(self):
        """Initialize CAD Viewer."""
        self.fig = None
        self.ax = None

    def render_layout(
        self,
        layout: Dict[str, Any],
        show_modules: bool = True,
        show_strings: bool = False,
        show_pathways: bool = True,
        show_equipment: bool = True
    ) -> None:
        """
        Render complete layout visualization.

        Args:
            layout: Layout dictionary from CADIntegration
            show_modules: Display module rectangles
            show_strings: Display electrical string connections
            show_pathways: Display access pathways
            show_equipment: Display equipment locations
        """
        if not MATPLOTLIB_AVAILABLE:
            st.error("Matplotlib is required for visualization")
            return

        # Create figure
        self.fig, self.ax = plt.subplots(figsize=(12, 10))

        # Plot site boundary
        if 'site_boundary' in layout:
            self._plot_site_boundary(layout['site_boundary'])

        # Plot modules
        if show_modules and 'modules' in layout:
            self._plot_modules(layout['modules'])

        # Plot strings
        if show_strings and 'strings' in layout:
            strings_data = layout.get('strings', {})
            if isinstance(strings_data, dict) and 'strings' in strings_data:
                self._plot_strings(strings_data['strings'])

        # Plot pathways
        if show_pathways and 'pathways' in layout:
            self._plot_pathways(layout['pathways'])

        # Plot equipment
        if show_equipment and 'strings' in layout:
            strings_data = layout.get('strings', {})
            if 'inverters' in strings_data:
                self._plot_equipment(strings_data['inverters'])

        # Configure plot
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlabel('Distance (m)', fontsize=10)
        self.ax.set_ylabel('Distance (m)', fontsize=10)
        self.ax.set_title('Solar Array Layout - Plan View', fontsize=12, fontweight='bold')

        # Add legend
        self.ax.legend(loc='upper right', fontsize=8)

        # Display in Streamlit
        st.pyplot(self.fig)

        # Close figure to free memory
        plt.close(self.fig)

    def _plot_site_boundary(self, boundary: List[tuple]) -> None:
        """Plot site boundary polygon."""
        if not boundary:
            return

        # Extract x and y coordinates
        x_coords = [p[0] for p in boundary] + [boundary[0][0]]
        y_coords = [p[1] for p in boundary] + [boundary[0][1]]

        # Plot boundary
        self.ax.plot(
            x_coords, y_coords,
            'k-',
            linewidth=2,
            label='Site Boundary'
        )

        # Fill with light color
        self.ax.fill(x_coords, y_coords, color='lightgray', alpha=0.2)

    def _plot_modules(self, modules: List[Dict]) -> None:
        """Plot module rectangles."""
        if not modules:
            return

        # Plot first module with label for legend
        first = True

        for module in modules:
            corners = module.get('corners', [])

            if corners and len(corners) >= 4:
                # Create polygon for module
                poly = Polygon(
                    corners,
                    facecolor='steelblue',
                    edgecolor='darkblue',
                    alpha=0.6,
                    linewidth=0.5,
                    label='Modules' if first else None
                )
                self.ax.add_patch(poly)
                first = False

        # Add module count annotation
        module_count = len(modules)
        self.ax.text(
            0.02, 0.98,
            f'Modules: {module_count:,}',
            transform=self.ax.transAxes,
            fontsize=10,
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
        )

    def _plot_strings(self, strings: List[Dict]) -> None:
        """Plot electrical string connections."""
        if not strings:
            return

        first = True

        for string in strings:
            positions = string.get('module_positions', [])

            if positions and len(positions) > 1:
                # Extract x and y coordinates
                x_coords = [p[0] for p in positions]
                y_coords = [p[1] for p in positions]

                # Plot string connection line
                self.ax.plot(
                    x_coords, y_coords,
                    'r--',
                    linewidth=1,
                    alpha=0.5,
                    label='String Connections' if first else None
                )
                first = False

    def _plot_pathways(self, pathways: Dict[str, Any]) -> None:
        """Plot access pathways."""
        paths = pathways.get('paths', [])

        if not paths:
            return

        first = True

        for pathway in paths:
            path_type = pathway.get('type', 'unknown')
            points = pathway.get('points', [])
            width = pathway.get('width', 3.0)

            if points and len(points) >= 2:
                x_coords = [p[0] for p in points]
                y_coords = [p[1] for p in points]

                # Color based on pathway type
                color = 'green' if path_type == 'perimeter' else 'orange'

                # Plot pathway centerline
                self.ax.plot(
                    x_coords, y_coords,
                    color=color,
                    linewidth=3,
                    alpha=0.6,
                    label=f'{path_type.replace("_", " ").title()} Pathway' if first else None
                )
                first = False

    def _plot_equipment(self, equipment_list: List[Dict]) -> None:
        """Plot equipment locations (inverters, transformers, etc.)."""
        if not equipment_list:
            return

        first = True

        for equipment in equipment_list:
            position = equipment.get('position', (0, 0))
            eq_type = equipment.get('type', 'equipment')
            eq_id = equipment.get('id', 0)

            # Plot equipment as circle
            circle = Circle(
                position,
                radius=2.0,
                facecolor='red',
                edgecolor='darkred',
                alpha=0.7,
                linewidth=2,
                label='Equipment (Inverters)' if first else None
            )
            self.ax.add_patch(circle)
            first = False

            # Add label
            self.ax.text(
                position[0], position[1],
                f'INV-{eq_id}',
                fontsize=6,
                ha='center',
                va='center',
                color='white',
                fontweight='bold'
            )

    def render_elevation(
        self,
        elevation_data: Dict[str, Any]
    ) -> None:
        """
        Render elevation view.

        Args:
            elevation_data: Elevation view data from ElevationGenerator
        """
        if not MATPLOTLIB_AVAILABLE:
            st.error("Matplotlib is required for visualization")
            return

        # Create figure
        self.fig, self.ax = plt.subplots(figsize=(14, 6))

        # Plot lines
        lines = elevation_data.get('lines', [])
        for line in lines:
            if len(line) >= 2:
                x_coords = [p[0] for p in line]
                y_coords = [p[1] for p in line]
                self.ax.plot(x_coords, y_coords, 'k-', linewidth=1.5)

        # Add dimensions
        dimensions = elevation_data.get('dimensions', [])
        for dim in dimensions:
            position = dim.get('position', (0, 0))
            label = dim.get('label', '')

            self.ax.annotate(
                label,
                xy=position,
                fontsize=8,
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5)
            )

        # Configure plot
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlabel('Distance (m)', fontsize=10)
        self.ax.set_ylabel('Height (m)', fontsize=10)

        title = elevation_data.get('title', 'Elevation View')
        scale = elevation_data.get('scale', '1:100')
        self.ax.set_title(f'{title} (Scale: {scale})', fontsize=12, fontweight='bold')

        # Add notes
        notes = elevation_data.get('notes', [])
        if notes:
            notes_text = '\n'.join(notes)
            self.ax.text(
                0.98, 0.02,
                notes_text,
                transform=self.ax.transAxes,
                fontsize=7,
                verticalalignment='bottom',
                horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
            )

        # Display in Streamlit
        st.pyplot(self.fig)

        # Close figure
        plt.close(self.fig)

    def render_single_line_diagram(
        self,
        sld_data: Dict[str, Any]
    ) -> None:
        """
        Render electrical single line diagram.

        Args:
            sld_data: Single line diagram data from ElevationGenerator
        """
        if not MATPLOTLIB_AVAILABLE:
            st.error("Matplotlib is required for visualization")
            return

        # Create figure
        self.fig, self.ax = plt.subplots(figsize=(14, 8))

        # Plot components
        components = sld_data.get('components', [])
        for component in components:
            position = component.get('position', (0, 0))
            comp_type = component.get('type', 'component')
            label = component.get('label', '')
            symbol = component.get('symbol', 'component')

            # Draw component symbol (simplified)
            if symbol == 'pv_string':
                # PV string symbol (triangle)
                triangle = Polygon(
                    [(position[0]-1, position[1]-1),
                     (position[0]+1, position[1]-1),
                     (position[0], position[1]+1)],
                    facecolor='gold',
                    edgecolor='black'
                )
                self.ax.add_patch(triangle)
            elif symbol == 'inverter':
                # Inverter symbol (rectangle)
                rect = Rectangle(
                    (position[0]-1.5, position[1]-1),
                    3, 2,
                    facecolor='lightblue',
                    edgecolor='black',
                    linewidth=2
                )
                self.ax.add_patch(rect)
            elif symbol == 'grid':
                # Grid symbol (circle with wave)
                circle = Circle(
                    position, 2,
                    facecolor='lightgreen',
                    edgecolor='black',
                    linewidth=2
                )
                self.ax.add_patch(circle)
            else:
                # Default symbol (square)
                rect = Rectangle(
                    (position[0]-1, position[1]-1),
                    2, 2,
                    facecolor='lightgray',
                    edgecolor='black'
                )
                self.ax.add_patch(rect)

            # Add label
            self.ax.text(
                position[0], position[1]-2.5,
                label,
                fontsize=7,
                ha='center',
                va='top'
            )

        # Plot connections
        connections = sld_data.get('connections', [])
        for connection in connections:
            start = connection.get('start', (0, 0))
            end = connection.get('end', (0, 0))
            conn_type = connection.get('type', 'dc')

            # Line style based on connection type
            if conn_type == 'ac':
                linestyle = '-'
                color = 'red'
                linewidth = 2
            else:
                linestyle = '--'
                color = 'blue'
                linewidth = 1.5

            self.ax.plot(
                [start[0], end[0]],
                [start[1], end[1]],
                linestyle=linestyle,
                color=color,
                linewidth=linewidth
            )

        # Configure plot
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.2)
        self.ax.set_xlabel('')
        self.ax.set_ylabel('')

        title = sld_data.get('title', 'Single Line Diagram')
        self.ax.set_title(title, fontsize=14, fontweight='bold')

        # Remove axis ticks
        self.ax.set_xticks([])
        self.ax.set_yticks([])

        # Add summary
        summary = sld_data.get('summary', {})
        summary_text = (
            f"Total DC Power: {summary.get('total_dc_power_kw', 0):.0f} kW\n"
            f"Total AC Power: {summary.get('total_ac_power_kw', 0):.0f} kW\n"
            f"Strings: {summary.get('total_strings', 0)}\n"
            f"Inverters: {summary.get('total_inverters', 0)}"
        )

        self.ax.text(
            0.02, 0.98,
            summary_text,
            transform=self.ax.transAxes,
            fontsize=9,
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9)
        )

        # Add legend
        legend = sld_data.get('legend', [])
        if legend:
            legend_text = 'Legend:\n' + '\n'.join([
                f"  {item['symbol']}: {item['label']}"
                for item in legend
            ])

            self.ax.text(
                0.98, 0.98,
                legend_text,
                transform=self.ax.transAxes,
                fontsize=8,
                verticalalignment='top',
                horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
            )

        # Display in Streamlit
        st.pyplot(self.fig)

        # Close figure
        plt.close(self.fig)

    def render_comparison(
        self,
        layout1: Dict[str, Any],
        layout2: Dict[str, Any],
        labels: tuple = ("Original", "Optimized")
    ) -> None:
        """
        Render side-by-side comparison of two layouts.

        Args:
            layout1: First layout dictionary
            layout2: Second layout dictionary
            labels: Tuple of labels for the two layouts
        """
        if not MATPLOTLIB_AVAILABLE:
            st.error("Matplotlib is required for visualization")
            return

        # Create figure with two subplots
        self.fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

        # Plot first layout
        self.ax = ax1
        self._plot_single_layout(layout1, labels[0])

        # Plot second layout
        self.ax = ax2
        self._plot_single_layout(layout2, labels[1])

        # Display in Streamlit
        st.pyplot(self.fig)

        # Close figure
        plt.close(self.fig)

    def _plot_single_layout(self, layout: Dict[str, Any], title: str) -> None:
        """Helper method to plot a single layout."""
        # Plot site boundary
        if 'site_boundary' in layout:
            self._plot_site_boundary(layout['site_boundary'])

        # Plot modules
        if 'modules' in layout:
            self._plot_modules(layout['modules'])

        # Configure subplot
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlabel('Distance (m)')
        self.ax.set_ylabel('Distance (m)')
        self.ax.set_title(title, fontweight='bold')
