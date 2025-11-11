"""
Comprehensive tests for database and backend services.

Tests cover:
- Database connection and session management
- CRUD operations for all entities
- Authentication and authorization
- Data validation
- Relationships and cascading
"""

import os
from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core import auth, crud, models, schemas
from core.database import Base, init_db


# Test database configuration
TEST_DATABASE_URL = "sqlite:///./test_solar_ppa.db"


@pytest.fixture(scope="function")
def db_engine():
    """Create a test database engine."""
    # Set test database URL
    os.environ["DATABASE_URL"] = TEST_DATABASE_URL

    # Create engine and tables
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)

    yield engine

    # Cleanup
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

    # Remove test database file
    if os.path.exists("./test_solar_ppa.db"):
        os.remove("./test_solar_ppa.db")


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create a test database session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = SessionLocal()

    yield session

    session.close()


@pytest.fixture
def test_user(db_session: Session):
    """Create a test user."""
    user_data = schemas.UserCreate(
        email="test@example.com",
        username="testuser",
        full_name="Test User",
        password="testpassword123",
    )
    hashed_password = auth.hash_password(user_data.password)
    user = crud.create_user(db_session, user_data, hashed_password)
    return user


@pytest.fixture
def test_project(db_session: Session, test_user):
    """Create a test project."""
    project_data = schemas.ProjectCreate(
        name="Test Solar Project",
        description="A test solar PV project",
        location="Test City, Test State",
        latitude=40.7128,
        longitude=-74.0060,
        capacity_kw=1000.0,
        estimated_cost=1000000.0,
    )
    project = crud.create_project(db_session, project_data, test_user.id)
    return project


# ============================================================================
# User Tests
# ============================================================================

class TestUserOperations:
    """Tests for user CRUD operations."""

    def test_create_user(self, db_session: Session):
        """Test creating a new user."""
        user_data = schemas.UserCreate(
            email="newuser@example.com",
            username="newuser",
            full_name="New User",
            password="password123",
        )
        hashed_password = auth.hash_password(user_data.password)
        user = crud.create_user(db_session, user_data, hashed_password)

        assert user.id is not None
        assert user.email == "newuser@example.com"
        assert user.username == "newuser"
        assert user.is_active is True
        assert user.is_superuser is False

    def test_get_user_by_id(self, db_session: Session, test_user):
        """Test getting a user by ID."""
        user = crud.get_user(db_session, test_user.id)

        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email

    def test_get_user_by_email(self, db_session: Session, test_user):
        """Test getting a user by email."""
        user = crud.get_user_by_email(db_session, test_user.email)

        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email

    def test_get_user_by_username(self, db_session: Session, test_user):
        """Test getting a user by username."""
        user = crud.get_user_by_username(db_session, test_user.username)

        assert user is not None
        assert user.id == test_user.id
        assert user.username == test_user.username

    def test_update_user(self, db_session: Session, test_user):
        """Test updating user information."""
        update_data = schemas.UserUpdate(full_name="Updated Name")
        updated_user = crud.update_user(db_session, test_user.id, update_data)

        assert updated_user.full_name == "Updated Name"

    def test_password_hashing(self):
        """Test password hashing and verification."""
        password = "testpassword123"
        hashed = auth.hash_password(password)

        assert hashed != password
        assert auth.verify_password(password, hashed) is True
        assert auth.verify_password("wrongpassword", hashed) is False


# ============================================================================
# Project Tests
# ============================================================================

class TestProjectOperations:
    """Tests for project CRUD operations."""

    def test_create_project(self, db_session: Session, test_user):
        """Test creating a new project."""
        project_data = schemas.ProjectCreate(
            name="New Solar Project",
            description="Test description",
            location="Test Location",
            capacity_kw=500.0,
        )
        project = crud.create_project(db_session, project_data, test_user.id)

        assert project.id is not None
        assert project.name == "New Solar Project"
        assert project.owner_id == test_user.id
        assert project.status == "draft"
        assert project.version == 1

    def test_get_project(self, db_session: Session, test_project):
        """Test getting a project by ID."""
        project = crud.get_project(db_session, test_project.id)

        assert project is not None
        assert project.id == test_project.id
        assert project.name == test_project.name

    def test_get_projects_by_owner(self, db_session: Session, test_user, test_project):
        """Test getting projects by owner."""
        projects = crud.get_projects(db_session, owner_id=test_user.id)

        assert len(projects) >= 1
        assert all(p.owner_id == test_user.id for p in projects)

    def test_update_project(self, db_session: Session, test_project):
        """Test updating project information."""
        update_data = schemas.ProjectUpdate(
            name="Updated Project Name",
            status="in_progress",
        )
        updated_project = crud.update_project(db_session, test_project.id, update_data)

        assert updated_project.name == "Updated Project Name"
        assert updated_project.status == "in_progress"

    def test_soft_delete_project(self, db_session: Session, test_project):
        """Test soft deleting a project."""
        result = crud.delete_project(db_session, test_project.id, soft_delete=True)

        assert result is True

        # Project should still exist but be marked as deleted
        project = crud.get_project(db_session, test_project.id, include_deleted=True)
        assert project.is_deleted is True


# ============================================================================
# Site Survey Tests
# ============================================================================

class TestSiteSurveyOperations:
    """Tests for site survey CRUD operations."""

    def test_create_site_survey(self, db_session: Session, test_project):
        """Test creating a site survey."""
        survey_data = schemas.SiteSurveyCreate(
            project_id=test_project.id,
            area_sqm=10000.0,
            terrain_type="flat",
            slope_degrees=5.0,
        )
        survey = crud.create_site_survey(db_session, survey_data)

        assert survey.id is not None
        assert survey.project_id == test_project.id
        assert survey.area_sqm == 10000.0

    def test_get_site_survey(self, db_session: Session, test_project):
        """Test getting a site survey by project ID."""
        # Create survey first
        survey_data = schemas.SiteSurveyCreate(
            project_id=test_project.id,
            area_sqm=15000.0,
        )
        created_survey = crud.create_site_survey(db_session, survey_data)

        # Get survey
        survey = crud.get_site_survey(db_session, test_project.id)

        assert survey is not None
        assert survey.project_id == test_project.id
        assert survey.area_sqm == 15000.0


# ============================================================================
# Shadow Analysis Tests
# ============================================================================

class TestShadowAnalysisOperations:
    """Tests for shadow analysis CRUD operations."""

    def test_create_shadow_analysis(self, db_session: Session, test_project):
        """Test creating a shadow analysis."""
        analysis_data = schemas.ShadowAnalysisCreate(
            project_id=test_project.id,
            analysis_date=datetime.utcnow(),
            total_shading_loss_percent=15.5,
            morning_shading_loss_percent=10.0,
            afternoon_shading_loss_percent=5.0,
        )
        analysis = crud.create_shadow_analysis(db_session, analysis_data)

        assert analysis.id is not None
        assert analysis.project_id == test_project.id
        assert analysis.total_shading_loss_percent == 15.5

    def test_get_shadow_analyses(self, db_session: Session, test_project):
        """Test getting shadow analyses for a project."""
        # Create multiple analyses
        for i in range(3):
            analysis_data = schemas.ShadowAnalysisCreate(
                project_id=test_project.id,
                analysis_date=datetime.utcnow(),
                total_shading_loss_percent=10.0 + i,
            )
            crud.create_shadow_analysis(db_session, analysis_data)

        # Get all analyses
        analyses = crud.get_shadow_analyses(db_session, test_project.id)

        assert len(analyses) == 3


# ============================================================================
# Component Tests
# ============================================================================

class TestComponentOperations:
    """Tests for component CRUD operations."""

    def test_create_component(self, db_session: Session, test_project):
        """Test creating a component."""
        component_data = schemas.ComponentCreate(
            project_id=test_project.id,
            component_type="module",
            manufacturer="Test Manufacturer",
            model="TEST-500W",
            quantity=2000,
            unit_price=150.0,
            module_power_wp=500.0,
        )
        component = crud.create_component(db_session, component_data)

        assert component.id is not None
        assert component.project_id == test_project.id
        assert component.component_type == "module"
        assert component.quantity == 2000

    def test_get_components_by_type(self, db_session: Session, test_project):
        """Test getting components filtered by type."""
        # Create modules
        for i in range(2):
            crud.create_component(
                db_session,
                schemas.ComponentCreate(
                    project_id=test_project.id,
                    component_type="module",
                    quantity=1000,
                ),
            )

        # Create inverters
        crud.create_component(
            db_session,
            schemas.ComponentCreate(
                project_id=test_project.id,
                component_type="inverter",
                quantity=10,
            ),
        )

        # Get only modules
        modules = crud.get_components(db_session, test_project.id, component_type="module")

        assert len(modules) == 2
        assert all(c.component_type == "module" for c in modules)


# ============================================================================
# Financial Model Tests
# ============================================================================

class TestFinancialModelOperations:
    """Tests for financial model CRUD operations."""

    def test_create_financial_model(self, db_session: Session, test_project):
        """Test creating a financial model."""
        model_data = schemas.FinancialModelCreate(
            project_id=test_project.id,
            model_date=datetime.utcnow(),
            total_capex=1000000.0,
            total_annual_opex=50000.0,
            ppa_tariff=0.08,
            ppa_duration_years=25,
            project_irr_percent=12.5,
        )
        model = crud.create_financial_model(db_session, model_data)

        assert model.id is not None
        assert model.project_id == test_project.id
        assert model.total_capex == 1000000.0
        assert model.project_irr_percent == 12.5

    def test_update_financial_model(self, db_session: Session, test_project):
        """Test updating a financial model."""
        # Create model
        model_data = schemas.FinancialModelCreate(
            project_id=test_project.id,
            model_date=datetime.utcnow(),
            total_capex=1000000.0,
        )
        crud.create_financial_model(db_session, model_data)

        # Update model
        update_data = schemas.FinancialModelUpdate(
            total_capex=1200000.0,
            project_irr_percent=13.0,
        )
        updated_model = crud.update_financial_model(db_session, test_project.id, update_data)

        assert updated_model.total_capex == 1200000.0
        assert updated_model.project_irr_percent == 13.0


# ============================================================================
# Authentication Tests
# ============================================================================

class TestAuthentication:
    """Tests for authentication functionality."""

    def test_authenticate_user_success(self, db_session: Session, test_user):
        """Test successful user authentication."""
        user = auth.authenticate_user(db_session, test_user.username, "testpassword123")

        assert user is not None
        assert user.id == test_user.id

    def test_authenticate_user_wrong_password(self, db_session: Session, test_user):
        """Test authentication with wrong password."""
        user = auth.authenticate_user(db_session, test_user.username, "wrongpassword")

        assert user is None

    def test_authenticate_user_not_found(self, db_session: Session):
        """Test authentication with non-existent user."""
        user = auth.authenticate_user(db_session, "nonexistent", "password")

        assert user is None

    def test_create_and_decode_token(self, test_user):
        """Test JWT token creation and decoding."""
        token = auth.create_user_token(test_user)

        assert token is not None
        assert isinstance(token, str)

        # Decode token
        token_data = auth.decode_access_token(token)

        assert token_data is not None
        assert token_data.user_id == test_user.id
        assert token_data.username == test_user.username


# ============================================================================
# Project Export Tests
# ============================================================================

class TestProjectExport:
    """Tests for project export functionality."""

    def test_export_complete_project(self, db_session: Session, test_project):
        """Test exporting a complete project with all related data."""
        # Add related data
        crud.create_site_survey(
            db_session,
            schemas.SiteSurveyCreate(
                project_id=test_project.id,
                area_sqm=20000.0,
            ),
        )

        crud.create_solar_potential(
            db_session,
            schemas.SolarPotentialCreate(
                project_id=test_project.id,
                calculation_date=datetime.utcnow(),
                system_capacity_kw=1000.0,
                annual_generation_kwh=1500000.0,
            ),
        )

        # Export project
        export_data = crud.export_project(db_session, test_project.id)

        assert export_data is not None
        assert export_data["project"]["id"] == test_project.id
        assert export_data["site_survey"] is not None
        assert export_data["solar_potential"] is not None


# ============================================================================
# Integration Tests
# ============================================================================

class TestIntegration:
    """Integration tests for complete workflows."""

    def test_complete_project_workflow(self, db_session: Session, test_user):
        """Test a complete project creation and data entry workflow."""
        # 1. Create project
        project_data = schemas.ProjectCreate(
            name="Integration Test Project",
            location="Test City",
            capacity_kw=1000.0,
        )
        project = crud.create_project(db_session, project_data, test_user.id)
        assert project.id is not None

        # 2. Add site survey
        survey_data = schemas.SiteSurveyCreate(
            project_id=project.id,
            area_sqm=25000.0,
            terrain_type="flat",
        )
        survey = crud.create_site_survey(db_session, survey_data)
        assert survey.project_id == project.id

        # 3. Add shadow analysis
        analysis_data = schemas.ShadowAnalysisCreate(
            project_id=project.id,
            analysis_date=datetime.utcnow(),
            total_shading_loss_percent=12.0,
        )
        analysis = crud.create_shadow_analysis(db_session, analysis_data)
        assert analysis.project_id == project.id

        # 4. Add components
        module_data = schemas.ComponentCreate(
            project_id=project.id,
            component_type="module",
            quantity=2000,
            unit_price=150.0,
        )
        module = crud.create_component(db_session, module_data)
        assert module.project_id == project.id

        # 5. Add financial model
        financial_data = schemas.FinancialModelCreate(
            project_id=project.id,
            model_date=datetime.utcnow(),
            total_capex=1000000.0,
            ppa_tariff=0.08,
        )
        financial = crud.create_financial_model(db_session, financial_data)
        assert financial.project_id == project.id

        # 6. Export and verify
        export_data = crud.export_project(db_session, project.id)
        assert export_data is not None
        assert len(export_data["components"]) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
