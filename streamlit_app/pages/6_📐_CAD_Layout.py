"""
CAD Layout Designer Page for Solar PPA Financial Platform

This page provides comprehensive CAD integration for designing and
optimizing solar PV array layouts with DXF export capability.
"""

import streamlit as st
import sys
import os
from pathlib import Path
import json
import numpy as np

# Add modules to path
module_path = Path(__file__).parent.parent.parent / 'modules'
sys.path.insert(0, str(module_path))

# Import CAD integration modules
try:
    from cad_integration import CADIntegration
    from cad_integration.layout_generator import LayoutGenerator
    from cad_integration.array_optimizer import ArrayOptimizer
    from cad_integration.string_designer import StringDesigner
    from cad_integration.pathway_planner import PathwayPlanner
    from cad_integration.elevation_generator import ElevationGenerator
    CAD_AVAILABLE = True
except ImportError as e:
    st.error(f"CAD Integration modules not available: {e}")
    CAD_AVAILABLE = False

# Import CAD viewer component
sys.path.insert(0, str(Path(__file__).parent.parent / 'components'))
try:
    from cad_viewer import CADViewer
    VIEWER_AVAILABLE = True
except ImportError:
    VIEWER_AVAILABLE = False


def main():
    """Main function for CAD Layout Designer page."""
    st.set_page_config(
        page_title="CAD Layout Designer",
        page_icon="📐",
        layout="wide"
    )

    st.title("📐 AutoCAD Layout Designer")
    st.markdown("""
    Design and optimize solar PV array layouts with automated placement,
    electrical design, and DXF export for AutoCAD compatibility.
    """)

    if not CAD_AVAILABLE:
        st.error("CAD Integration is not available. Please install required dependencies.")
        st.code("pip install ezdxf>=1.1.0 shapely matplotlib")
        return

    # Initialize session state
    if 'layout_generated' not in st.session_state:
        st.session_state.layout_generated = False
    if 'current_layout' not in st.session_state:
        st.session_state.current_layout = None

    # Sidebar - Configuration
    st.sidebar.header("⚙️ Layout Configuration")

    # Site parameters
    st.sidebar.subheader("Site Parameters")

    site_input_method = st.sidebar.radio(
        "Site Boundary Input",
        ["Simple Rectangle", "Custom Coordinates", "Import DXF"]
    )

    if site_input_method == "Simple Rectangle":
        site_width = st.sidebar.number_input("Site Width (m)", value=100.0, min_value=10.0)
        site_length = st.sidebar.number_input("Site Length (m)", value=150.0, min_value=10.0)
        site_boundary = [
            (0, 0),
            (site_width, 0),
            (site_width, site_length),
            (0, site_length)
        ]
    elif site_input_method == "Custom Coordinates":
        st.sidebar.info("Enter coordinates as JSON array: [[x1,y1], [x2,y2], ...]")
        coords_text = st.sidebar.text_area(
            "Site Boundary Coordinates",
            value="[[0,0], [100,0], [100,150], [0,150]]"
        )
        try:
            site_boundary = json.loads(coords_text)
            site_boundary = [tuple(p) for p in site_boundary]
        except:
            st.sidebar.error("Invalid coordinate format")
            site_boundary = [(0, 0), (100, 0), (100, 150), (0, 150)]
    else:  # Import DXF
        uploaded_file = st.sidebar.file_uploader("Upload DXF File", type=['dxf'])
        if uploaded_file:
            st.sidebar.success("DXF file uploaded (import functionality to be implemented)")
        site_boundary = [(0, 0), (100, 0), (100, 150), (0, 150)]

    # Module parameters
    st.sidebar.subheader("Module Specifications")

    module_length = st.sidebar.number_input("Module Length (m)", value=2.0, min_value=0.5, max_value=3.0)
    module_width = st.sidebar.number_input("Module Width (m)", value=1.0, min_value=0.5, max_value=2.0)
    module_power = st.sidebar.number_input("Module Power (kW)", value=0.4, min_value=0.1, max_value=1.0)
    module_orientation = st.sidebar.selectbox("Orientation", ["landscape", "portrait", "tilted"])

    # Array parameters
    st.sidebar.subheader("Array Configuration")

    tilt_angle = st.sidebar.slider("Tilt Angle (°)", 0, 30, 15)
    gcr = st.sidebar.slider("Ground Coverage Ratio (GCR)", 0.3, 0.5, 0.4, 0.05)

    # Electrical configuration
    st.sidebar.subheader("Electrical Configuration")

    modules_per_string = st.sidebar.number_input("Modules per String", value=20, min_value=1, max_value=30)
    strings_per_inverter = st.sidebar.number_input("Strings per Inverter", value=10, min_value=1, max_value=20)

    # Setback requirements
    st.sidebar.subheader("Setbacks & Pathways")

    perimeter_setback = st.sidebar.number_input("Perimeter Setback (m)", value=5.0, min_value=0.0, max_value=20.0)
    pathway_width = st.sidebar.number_input("Pathway Width (m)", value=3.0, min_value=1.0, max_value=10.0)

    # Create configuration
    config = {
        'module_dimensions': {
            'length': module_length,
            'width': module_width,
            'thickness': 0.04
        },
        'module_power_kw': module_power,
        'tilt_angle': tilt_angle,
        'row_spacing_gcr': gcr,
        'orientation': module_orientation,
        'string_configuration': {
            'modules_per_string': modules_per_string,
            'strings_per_inverter': strings_per_inverter
        },
        'setback_distances': {
            'perimeter': perimeter_setback,
            'internal_pathway': pathway_width
        }
    }

    # Main content area
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📐 Layout Design",
        "⚡ Electrical Design",
        "🛣️ Pathways & Compliance",
        "📊 Drawings & Exports",
        "📈 Analytics"
    ])

    # Tab 1: Layout Design
    with tab1:
        st.header("Array Layout Design")

        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            if st.button("🚀 Generate Layout", type="primary", use_container_width=True):
                with st.spinner("Generating optimized layout..."):
                    try:
                        cad = CADIntegration(config)
                        layout = cad.generate_layout(
                            site_boundary=site_boundary,
                            obstacles=None,
                            target_capacity=None
                        )

                        st.session_state.current_layout = layout
                        st.session_state.layout_generated = True

                        st.success("✅ Layout generated successfully!")
                    except Exception as e:
                        st.error(f"Error generating layout: {e}")

        with col2:
            if st.button("🔄 Optimize", use_container_width=True):
                if st.session_state.layout_generated:
                    with st.spinner("Optimizing layout..."):
                        optimizer = ArrayOptimizer(config)
                        optimized = optimizer.optimize(st.session_state.current_layout)
                        st.session_state.current_layout = optimized
                        st.success("✅ Layout optimized!")
                else:
                    st.warning("Generate a layout first")

        with col3:
            if st.button("🗑️ Clear", use_container_width=True):
                st.session_state.layout_generated = False
                st.session_state.current_layout = None
                st.rerun()

        if st.session_state.layout_generated and st.session_state.current_layout:
            layout = st.session_state.current_layout

            # Display layout statistics
            st.subheader("Layout Statistics")

            col1, col2, col3, col4 = st.columns(4)
            stats = layout.get('statistics', {})

            with col1:
                st.metric("Module Count", f"{stats.get('module_count', 0):,}")
            with col2:
                st.metric("Total Capacity", f"{stats.get('total_dc_capacity_kw', 0):.1f} kW")
            with col3:
                st.metric("String Count", stats.get('string_count', 0))
            with col4:
                st.metric("GCR", f"{stats.get('ground_coverage_ratio', 0):.2f}")

            # Visualize layout
            st.subheader("Layout Visualization")

            if VIEWER_AVAILABLE:
                viewer = CADViewer()
                viewer.render_layout(layout)
            else:
                st.info("CAD Viewer component not available. Layout data available in JSON format.")

                with st.expander("View Layout Data"):
                    st.json({
                        'module_count': len(layout.get('modules', [])),
                        'row_count': len(layout.get('rows', [])),
                        'site_area': stats.get('site_area_m2', 0),
                        'module_area': stats.get('module_area_m2', 0)
                    })

    # Tab 2: Electrical Design
    with tab2:
        st.header("Electrical System Design")

        if st.session_state.layout_generated and st.session_state.current_layout:
            layout = st.session_state.current_layout

            if 'strings' in layout:
                strings_data = layout['strings']

                st.subheader("String Configuration")

                col1, col2, col3 = st.columns(3)
                elec_params = strings_data.get('electrical_params', {})

                with col1:
                    st.metric("Total Strings", elec_params.get('total_strings', 0))
                with col2:
                    st.metric("Inverters", elec_params.get('total_inverters', 0))
                with col3:
                    st.metric("System Efficiency", f"{elec_params.get('system_efficiency', 0)*100:.1f}%")

                # Cable lengths
                st.subheader("Cable Installation")
                cables = strings_data.get('cables', {})

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("DC Cable Length", f"{cables.get('dc_cable_length', 0):.0f} m")
                with col2:
                    st.metric("AC Cable Length", f"{cables.get('ac_cable_length', 0):.0f} m")
                with col3:
                    st.metric("Total Cable", f"{cables.get('total_length', 0):.0f} m")

                # Bill of Materials
                with st.expander("📋 Bill of Materials"):
                    st.subheader("Electrical Components BOM")

                    string_designer = StringDesigner(config)
                    bom = string_designer.generate_bill_of_materials(strings_data)

                    for item_name, item_data in bom.items():
                        if item_name != 'inverters' or 'breakdown' not in item_data:
                            st.write(f"**{item_name.replace('_', ' ').title()}**: {item_data['quantity']} {item_data['unit']} - {item_data['description']}")
                        else:
                            st.write(f"**Inverters**: {item_data['quantity']} {item_data['unit']}")
                            for inv_type, count in item_data.get('breakdown', {}).items():
                                st.write(f"  - {inv_type}: {count}")
            else:
                st.info("Generate layout to see electrical design")
        else:
            st.info("Generate a layout first to view electrical design")

    # Tab 3: Pathways & Compliance
    with tab3:
        st.header("Access Pathways & Code Compliance")

        if st.session_state.layout_generated and st.session_state.current_layout:
            layout = st.session_state.current_layout

            if 'pathways' in layout:
                pathways = layout['pathways']

                # Compliance status
                compliance = pathways.get('compliance', {})

                if compliance.get('compliant', False):
                    st.success("✅ Layout is compliant with fire and building codes")
                else:
                    st.warning("⚠️ Layout has compliance issues")

                # Display requirements met
                if compliance.get('requirements_met'):
                    st.subheader("Requirements Met")
                    for req in compliance['requirements_met']:
                        st.success(f"✓ {req}")

                # Display issues
                if compliance.get('issues'):
                    st.subheader("Compliance Issues")
                    for issue in compliance['issues']:
                        st.error(f"✗ {issue}")

                # Display warnings
                if compliance.get('warnings'):
                    st.subheader("Warnings")
                    for warning in compliance['warnings']:
                        st.warning(f"⚠ {warning}")

                # Pathway statistics
                st.subheader("Pathway Summary")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Pathway Length", f"{pathways.get('total_pathway_length', 0):.0f} m")
                with col2:
                    st.metric("Total Pathway Area", f"{pathways.get('total_pathway_area', 0):.0f} m²")
                with col3:
                    st.metric("Access Points", len(pathways.get('access_points', [])))

                # Pathway cost estimate
                with st.expander("💰 Pathway Cost Estimate"):
                    cost_per_m2 = st.number_input("Cost per m² ($)", value=50.0, min_value=10.0)

                    pathway_planner = PathwayPlanner(config)
                    cost_data = pathway_planner.calculate_pathway_cost(
                        pathways.get('paths', []),
                        cost_per_m2
                    )

                    st.metric("Total Pathway Cost", f"${cost_data['total_cost']:,.2f}")

                    st.write("**Cost Breakdown by Type:**")
                    for path_type, breakdown in cost_data['breakdown_by_type'].items():
                        st.write(f"- {path_type}: {breakdown['area_m2']:.0f} m² = ${breakdown['cost']:,.2f}")
            else:
                st.info("Pathway planning data not available")
        else:
            st.info("Generate a layout first to view pathway design")

    # Tab 4: Drawings & Exports
    with tab4:
        st.header("Technical Drawings & Exports")

        if st.session_state.layout_generated and st.session_state.current_layout:
            layout = st.session_state.current_layout

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Export Options")

                export_format = st.selectbox(
                    "Export Format",
                    ["DXF (AutoCAD)", "JSON (Data)", "PDF (Drawings)"]
                )

                include_elevations = st.checkbox("Include Elevation Views", value=True)
                include_sld = st.checkbox("Include Single Line Diagram", value=True)
                include_details = st.checkbox("Include Detail Drawings", value=True)

                if st.button("📥 Export Layout", type="primary", use_container_width=True):
                    with st.spinner("Generating export..."):
                        try:
                            if export_format == "DXF (AutoCAD)":
                                cad = CADIntegration(config)
                                export_path = "/tmp/solar_layout.dxf"

                                filepath = cad.export_to_dxf(
                                    layout,
                                    export_path,
                                    include_elevations=include_elevations,
                                    include_sld=include_sld
                                )

                                st.success(f"✅ DXF exported to: {filepath}")

                                # Provide download button
                                try:
                                    with open(filepath, 'rb') as f:
                                        st.download_button(
                                            "⬇️ Download DXF",
                                            f,
                                            file_name="solar_layout.dxf",
                                            mime="application/dxf"
                                        )
                                except:
                                    st.info("DXF file generated at: " + filepath)

                            elif export_format == "JSON (Data)":
                                # Export as JSON
                                # Filter out non-serializable data
                                export_data = {
                                    'modules': layout.get('modules', []),
                                    'statistics': layout.get('statistics', {}),
                                    'module_count': len(layout.get('modules', []))
                                }

                                json_str = json.dumps(export_data, indent=2)

                                st.download_button(
                                    "⬇️ Download JSON",
                                    json_str,
                                    file_name="solar_layout.json",
                                    mime="application/json"
                                )

                                st.success("✅ JSON data ready for download")

                            else:  # PDF
                                st.info("PDF export functionality coming soon!")

                        except Exception as e:
                            st.error(f"Export error: {e}")

            with col2:
                st.subheader("Drawing Package")

                st.write("**Available Drawings:**")
                st.write("- Site Layout Plan (E-001)")
                st.write("- Elevations and Sections (E-002)")
                st.write("- Single Line Diagram (E-003)")
                st.write("- Foundation & Mounting Details (E-004)")

                # Generate drawing package preview
                if st.button("📄 Generate Drawing Package"):
                    with st.spinner("Generating drawings..."):
                        try:
                            elev_gen = ElevationGenerator(config)
                            drawing_package = elev_gen.export_drawing_package(layout)

                            st.success("✅ Drawing package generated!")

                            with st.expander("View Drawing Package Details"):
                                st.json({
                                    'project_title': drawing_package['project_title'],
                                    'drawings': list(drawing_package['drawing_set'].keys()),
                                    'scale': drawing_package['scale'],
                                    'units': drawing_package['units']
                                })
                        except Exception as e:
                            st.error(f"Error generating drawings: {e}")
        else:
            st.info("Generate a layout first to export drawings")

    # Tab 5: Analytics
    with tab5:
        st.header("Layout Analytics & Optimization")

        if st.session_state.layout_generated and st.session_state.current_layout:
            layout = st.session_state.current_layout

            # Shading analysis
            st.subheader("Shading Analysis")

            optimizer = ArrayOptimizer(config)
            shading_analysis = optimizer.analyze_shading_optimization(layout)

            risk_level = shading_analysis.get('inter_row_shading_risk', 'unknown')

            if risk_level == 'low':
                st.success("✅ Low shading risk - Good row spacing")
            elif risk_level == 'medium':
                st.warning("⚠️ Medium shading risk - Consider increasing spacing")
            else:
                st.error("❌ High shading risk - Increase row spacing recommended")

            if shading_analysis.get('recommendations'):
                st.write("**Recommendations:**")
                for rec in shading_analysis['recommendations']:
                    st.write(f"- {rec}")

            # Optimization metrics
            if 'optimization_metrics' in layout:
                st.subheader("Optimization Results")

                metrics = layout['optimization_metrics']

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(
                        "Module Count Change",
                        metrics.get('module_count_improvement', 0),
                        delta=metrics.get('module_count_improvement', 0)
                    )
                with col2:
                    st.metric(
                        "Capacity Improvement",
                        f"{metrics.get('capacity_improvement_percent', 0):.1f}%"
                    )
                with col3:
                    st.metric(
                        "Final Capacity",
                        f"{metrics.get('optimized_capacity_kw', 0):.1f} kW"
                    )

            # Site utilization
            st.subheader("Site Utilization")

            stats = layout.get('statistics', {})
            site_area = stats.get('site_area_m2', 1)
            module_area = stats.get('module_area_m2', 0)
            utilization = (module_area / site_area * 100) if site_area > 0 else 0

            st.progress(min(utilization / 100, 1.0))
            st.write(f"**Site Utilization**: {utilization:.1f}%")

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Site Area", f"{site_area:,.0f} m²")
            with col2:
                st.metric("Module Area", f"{module_area:,.0f} m²")

        else:
            st.info("Generate a layout first to view analytics")


if __name__ == "__main__":
    main()
