"""Initial database schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all database tables."""

    # Create project_status enum
    op.execute("CREATE TYPE project_status AS ENUM ('draft', 'in_progress', 'completed', 'archived')")

    # Create component_type enum
    op.execute("CREATE TYPE component_type AS ENUM ('module', 'inverter', 'transformer', 'cable', 'structure', 'other')")

    # Create component_status enum
    op.execute("CREATE TYPE component_status AS ENUM ('proposed', 'approved', 'ordered', 'delivered')")

    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, default=False),
        sa.Column('last_login', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_users_id', 'users', ['id'])
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)
    op.create_index('ix_users_created_at', 'users', ['created_at'])

    # Projects table
    op.create_table(
        'projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('location', sa.String(length=500), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('status', sa.Enum('draft', 'in_progress', 'completed', 'archived', name='project_status'), nullable=False, default='draft'),
        sa.Column('owner_id', sa.Integer(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False, default=1),
        sa.Column('client_name', sa.String(length=255), nullable=True),
        sa.Column('project_type', sa.String(length=100), nullable=True),
        sa.Column('capacity_kw', sa.Float(), nullable=True),
        sa.Column('estimated_cost', sa.Float(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, default=False),
        sa.Column('deleted_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_projects_id', 'projects', ['id'])
    op.create_index('ix_projects_name', 'projects', ['name'])
    op.create_index('ix_projects_status', 'projects', ['status'])
    op.create_index('ix_projects_owner_id', 'projects', ['owner_id'])
    op.create_index('ix_projects_is_deleted', 'projects', ['is_deleted'])
    op.create_index('ix_projects_created_at', 'projects', ['created_at'])
    op.create_index('ix_projects_owner_status', 'projects', ['owner_id', 'status'])
    op.create_index('ix_projects_location', 'projects', ['latitude', 'longitude'])

    # Project versions table
    op.create_table(
        'project_versions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('version_number', sa.Integer(), nullable=False),
        sa.Column('snapshot', sa.JSON(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_by_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id', 'version_number', name='uq_project_version')
    )
    op.create_index('ix_project_versions_id', 'project_versions', ['id'])
    op.create_index('ix_project_versions_project_id', 'project_versions', ['project_id'])
    op.create_index('ix_project_versions_created_at', 'project_versions', ['created_at'])

    # Site surveys table
    op.create_table(
        'site_surveys',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('boundary', sa.JSON(), nullable=True),
        sa.Column('area_sqm', sa.Float(), nullable=True),
        sa.Column('area_acres', sa.Float(), nullable=True),
        sa.Column('terrain_type', sa.String(length=100), nullable=True),
        sa.Column('soil_type', sa.String(length=100), nullable=True),
        sa.Column('slope_degrees', sa.Float(), nullable=True),
        sa.Column('orientation', sa.Float(), nullable=True),
        sa.Column('grid_connection_distance_m', sa.Float(), nullable=True),
        sa.Column('road_access', sa.Boolean(), default=True),
        sa.Column('survey_date', sa.DateTime(), nullable=True),
        sa.Column('surveyor_name', sa.String(length=255), nullable=True),
        sa.Column('survey_method', sa.String(length=100), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('attachments', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id')
    )
    op.create_index('ix_site_surveys_id', 'site_surveys', ['id'])
    op.create_index('ix_site_surveys_project_id', 'site_surveys', ['project_id'])
    op.create_index('ix_site_surveys_created_at', 'site_surveys', ['created_at'])

    # Shadow analyses table
    op.create_table(
        'shadow_analyses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('analysis_date', sa.DateTime(), nullable=False),
        sa.Column('time_period_start', sa.DateTime(), nullable=True),
        sa.Column('time_period_end', sa.DateTime(), nullable=True),
        sa.Column('total_shading_loss_percent', sa.Float(), nullable=True),
        sa.Column('morning_shading_loss_percent', sa.Float(), nullable=True),
        sa.Column('afternoon_shading_loss_percent', sa.Float(), nullable=True),
        sa.Column('seasonal_variation', sa.JSON(), nullable=True),
        sa.Column('nearby_structures', sa.JSON(), nullable=True),
        sa.Column('vegetation', sa.JSON(), nullable=True),
        sa.Column('terrain_shading', sa.JSON(), nullable=True),
        sa.Column('simulation_tool', sa.String(length=100), nullable=True),
        sa.Column('analysis_method', sa.String(length=100), nullable=True),
        sa.Column('confidence_level', sa.Float(), nullable=True),
        sa.Column('detailed_results', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_shadow_analyses_id', 'shadow_analyses', ['id'])
    op.create_index('ix_shadow_analyses_project_id', 'shadow_analyses', ['project_id'])
    op.create_index('ix_shadow_analysis_project_date', 'shadow_analyses', ['project_id', 'analysis_date'])
    op.create_index('ix_shadow_analyses_created_at', 'shadow_analyses', ['created_at'])

    # Risk assessments table
    op.create_table(
        'risk_assessments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('assessment_date', sa.DateTime(), nullable=False),
        sa.Column('overall_risk_score', sa.Float(), nullable=True),
        sa.Column('flood_risk_score', sa.Float(), nullable=True),
        sa.Column('earthquake_risk_score', sa.Float(), nullable=True),
        sa.Column('cyclone_risk_score', sa.Float(), nullable=True),
        sa.Column('lightning_risk_score', sa.Float(), nullable=True),
        sa.Column('hail_risk_score', sa.Float(), nullable=True),
        sa.Column('fire_risk_score', sa.Float(), nullable=True),
        sa.Column('historical_events', sa.JSON(), nullable=True),
        sa.Column('recommended_measures', sa.JSON(), nullable=True),
        sa.Column('implemented_measures', sa.JSON(), nullable=True),
        sa.Column('insurance_requirements', sa.JSON(), nullable=True),
        sa.Column('estimated_insurance_cost', sa.Float(), nullable=True),
        sa.Column('proximity_to_hazards', sa.JSON(), nullable=True),
        sa.Column('vulnerability_assessment', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id')
    )
    op.create_index('ix_risk_assessments_id', 'risk_assessments', ['id'])
    op.create_index('ix_risk_assessments_project_id', 'risk_assessments', ['project_id'])
    op.create_index('ix_risk_assessments_created_at', 'risk_assessments', ['created_at'])

    # Weather data table
    op.create_table(
        'weather_data',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('data_source', sa.String(length=100), nullable=False),
        sa.Column('data_type', sa.String(length=50), nullable=False),
        sa.Column('start_date', sa.DateTime(), nullable=True),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.Column('fetch_date', sa.DateTime(), nullable=False),
        sa.Column('avg_temperature_c', sa.Float(), nullable=True),
        sa.Column('avg_irradiance_kwh_m2_day', sa.Float(), nullable=True),
        sa.Column('avg_wind_speed_ms', sa.Float(), nullable=True),
        sa.Column('avg_humidity_percent', sa.Float(), nullable=True),
        sa.Column('avg_precipitation_mm', sa.Float(), nullable=True),
        sa.Column('annual_ghi_kwh_m2', sa.Float(), nullable=True),
        sa.Column('annual_dni_kwh_m2', sa.Float(), nullable=True),
        sa.Column('annual_dhi_kwh_m2', sa.Float(), nullable=True),
        sa.Column('time_series_data', sa.JSON(), nullable=True),
        sa.Column('monthly_statistics', sa.JSON(), nullable=True),
        sa.Column('data_quality_score', sa.Float(), nullable=True),
        sa.Column('missing_data_percent', sa.Float(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_weather_data_id', 'weather_data', ['id'])
    op.create_index('ix_weather_data_project_id', 'weather_data', ['project_id'])
    op.create_index('ix_weather_data_project_source', 'weather_data', ['project_id', 'data_source'])
    op.create_index('ix_weather_data_date_range', 'weather_data', ['start_date', 'end_date'])
    op.create_index('ix_weather_data_created_at', 'weather_data', ['created_at'])

    # Solar potentials table
    op.create_table(
        'solar_potentials',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('calculation_date', sa.DateTime(), nullable=False),
        sa.Column('calculation_method', sa.String(length=100), nullable=True),
        sa.Column('system_capacity_kw', sa.Float(), nullable=False),
        sa.Column('system_capacity_kwp', sa.Float(), nullable=True),
        sa.Column('annual_generation_kwh', sa.Float(), nullable=True),
        sa.Column('annual_generation_kwh_kwp', sa.Float(), nullable=True),
        sa.Column('capacity_factor_percent', sa.Float(), nullable=True),
        sa.Column('performance_ratio_percent', sa.Float(), nullable=True),
        sa.Column('shading_loss_percent', sa.Float(), nullable=True),
        sa.Column('soiling_loss_percent', sa.Float(), nullable=True),
        sa.Column('temperature_loss_percent', sa.Float(), nullable=True),
        sa.Column('inverter_loss_percent', sa.Float(), nullable=True),
        sa.Column('dc_cable_loss_percent', sa.Float(), nullable=True),
        sa.Column('ac_cable_loss_percent', sa.Float(), nullable=True),
        sa.Column('transformer_loss_percent', sa.Float(), nullable=True),
        sa.Column('total_losses_percent', sa.Float(), nullable=True),
        sa.Column('monthly_generation', sa.JSON(), nullable=True),
        sa.Column('hourly_generation_profile', sa.JSON(), nullable=True),
        sa.Column('degradation_rate_percent_year', sa.Float(), default=0.5),
        sa.Column('projected_25_year_generation', sa.JSON(), nullable=True),
        sa.Column('p50_generation_kwh', sa.Float(), nullable=True),
        sa.Column('p90_generation_kwh', sa.Float(), nullable=True),
        sa.Column('confidence_interval', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id')
    )
    op.create_index('ix_solar_potentials_id', 'solar_potentials', ['id'])
    op.create_index('ix_solar_potentials_project_id', 'solar_potentials', ['project_id'])
    op.create_index('ix_solar_potentials_created_at', 'solar_potentials', ['created_at'])

    # Layouts table
    op.create_table(
        'layouts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('layout_name', sa.String(length=255), nullable=False),
        sa.Column('layout_version', sa.Integer(), default=1, nullable=False),
        sa.Column('is_active', sa.Boolean(), default=True, nullable=False),
        sa.Column('dxf_file_path', sa.String(length=500), nullable=True),
        sa.Column('pdf_file_path', sa.String(length=500), nullable=True),
        sa.Column('thumbnail_path', sa.String(length=500), nullable=True),
        sa.Column('total_modules', sa.Integer(), nullable=True),
        sa.Column('modules_per_string', sa.Integer(), nullable=True),
        sa.Column('number_of_strings', sa.Integer(), nullable=True),
        sa.Column('module_orientation', sa.String(length=50), nullable=True),
        sa.Column('tilt_angle', sa.Float(), nullable=True),
        sa.Column('azimuth', sa.Float(), nullable=True),
        sa.Column('row_spacing_m', sa.Float(), nullable=True),
        sa.Column('total_array_area_sqm', sa.Float(), nullable=True),
        sa.Column('ground_coverage_ratio', sa.Float(), nullable=True),
        sa.Column('design_parameters', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, default=False),
        sa.Column('deleted_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_layouts_id', 'layouts', ['id'])
    op.create_index('ix_layouts_project_id', 'layouts', ['project_id'])
    op.create_index('ix_layouts_is_deleted', 'layouts', ['is_deleted'])
    op.create_index('ix_layouts_project_active', 'layouts', ['project_id', 'is_active'])
    op.create_index('ix_layouts_created_at', 'layouts', ['created_at'])

    # Components table
    op.create_table(
        'components',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('component_type', sa.Enum('module', 'inverter', 'transformer', 'cable', 'structure', 'other', name='component_type'), nullable=False),
        sa.Column('component_category', sa.String(length=100), nullable=True),
        sa.Column('manufacturer', sa.String(length=255), nullable=True),
        sa.Column('model', sa.String(length=255), nullable=True),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('unit_price', sa.Float(), nullable=True),
        sa.Column('total_price', sa.Float(), nullable=True),
        sa.Column('specifications', sa.JSON(), nullable=True),
        sa.Column('module_power_wp', sa.Float(), nullable=True),
        sa.Column('module_efficiency_percent', sa.Float(), nullable=True),
        sa.Column('module_technology', sa.String(length=100), nullable=True),
        sa.Column('inverter_power_kw', sa.Float(), nullable=True),
        sa.Column('inverter_efficiency_percent', sa.Float(), nullable=True),
        sa.Column('inverter_type', sa.String(length=100), nullable=True),
        sa.Column('supplier', sa.String(length=255), nullable=True),
        sa.Column('lead_time_days', sa.Integer(), nullable=True),
        sa.Column('warranty_years', sa.Integer(), nullable=True),
        sa.Column('selection_status', sa.Enum('proposed', 'approved', 'ordered', 'delivered', name='component_status'), default='proposed', nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_components_id', 'components', ['id'])
    op.create_index('ix_components_project_id', 'components', ['project_id'])
    op.create_index('ix_components_component_type', 'components', ['component_type'])
    op.create_index('ix_components_project_type', 'components', ['project_id', 'component_type'])
    op.create_index('ix_components_created_at', 'components', ['created_at'])

    # Financial models table
    op.create_table(
        'financial_models',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('model_date', sa.DateTime(), nullable=False),
        sa.Column('model_version', sa.Integer(), default=1, nullable=False),
        sa.Column('module_cost', sa.Float(), nullable=True),
        sa.Column('inverter_cost', sa.Float(), nullable=True),
        sa.Column('structure_cost', sa.Float(), nullable=True),
        sa.Column('electrical_bos_cost', sa.Float(), nullable=True),
        sa.Column('installation_cost', sa.Float(), nullable=True),
        sa.Column('land_cost', sa.Float(), nullable=True),
        sa.Column('development_cost', sa.Float(), nullable=True),
        sa.Column('total_capex', sa.Float(), nullable=True),
        sa.Column('capex_per_watt', sa.Float(), nullable=True),
        sa.Column('annual_om_cost', sa.Float(), nullable=True),
        sa.Column('annual_insurance_cost', sa.Float(), nullable=True),
        sa.Column('annual_land_lease', sa.Float(), nullable=True),
        sa.Column('annual_admin_cost', sa.Float(), nullable=True),
        sa.Column('total_annual_opex', sa.Float(), nullable=True),
        sa.Column('ppa_tariff', sa.Float(), nullable=True),
        sa.Column('escalation_rate_percent', sa.Float(), nullable=True),
        sa.Column('ppa_duration_years', sa.Integer(), nullable=True),
        sa.Column('project_irr_percent', sa.Float(), nullable=True),
        sa.Column('equity_irr_percent', sa.Float(), nullable=True),
        sa.Column('npv', sa.Float(), nullable=True),
        sa.Column('payback_period_years', sa.Float(), nullable=True),
        sa.Column('lcoe', sa.Float(), nullable=True),
        sa.Column('equity_percent', sa.Float(), nullable=True),
        sa.Column('debt_percent', sa.Float(), nullable=True),
        sa.Column('debt_interest_rate_percent', sa.Float(), nullable=True),
        sa.Column('debt_tenure_years', sa.Integer(), nullable=True),
        sa.Column('cash_flow_projections', sa.JSON(), nullable=True),
        sa.Column('sensitivity_analysis', sa.JSON(), nullable=True),
        sa.Column('assumptions', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id')
    )
    op.create_index('ix_financial_models_id', 'financial_models', ['id'])
    op.create_index('ix_financial_models_project_id', 'financial_models', ['project_id'])
    op.create_index('ix_financial_models_created_at', 'financial_models', ['created_at'])

    # Audit logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('action', sa.String(length=50), nullable=False),
        sa.Column('entity_type', sa.String(length=100), nullable=False),
        sa.Column('entity_id', sa.Integer(), nullable=True),
        sa.Column('changes', sa.JSON(), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.Column('request_id', sa.String(length=100), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audit_logs_id', 'audit_logs', ['id'])
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'])
    op.create_index('ix_audit_logs_user_id', 'audit_logs', ['user_id'])
    op.create_index('ix_audit_logs_entity_type', 'audit_logs', ['entity_type'])
    op.create_index('ix_audit_logs_entity', 'audit_logs', ['entity_type', 'entity_id'])
    op.create_index('ix_audit_logs_user_timestamp', 'audit_logs', ['user_id', 'timestamp'])


def downgrade() -> None:
    """Drop all database tables."""

    op.drop_table('audit_logs')
    op.drop_table('financial_models')
    op.drop_table('components')
    op.drop_table('layouts')
    op.drop_table('solar_potentials')
    op.drop_table('weather_data')
    op.drop_table('risk_assessments')
    op.drop_table('shadow_analyses')
    op.drop_table('site_surveys')
    op.drop_table('project_versions')
    op.drop_table('projects')
    op.drop_table('users')

    op.execute("DROP TYPE IF EXISTS component_status")
    op.execute("DROP TYPE IF EXISTS component_type")
    op.execute("DROP TYPE IF EXISTS project_status")
