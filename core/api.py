"""
FastAPI REST API endpoints.

This module provides:
- Authentication endpoints
- Project management endpoints
- CRUD endpoints for all entities
- Data export endpoints
- Health check and monitoring
"""

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from core import auth, crud, models, schemas
from core.database import get_db

# Create main router
api_router = APIRouter(prefix="/api", tags=["api"])

# Create sub-routers for different modules
auth_router = APIRouter(prefix="/auth", tags=["authentication"])
users_router = APIRouter(prefix="/users", tags=["users"])
projects_router = APIRouter(prefix="/projects", tags=["projects"])
site_surveys_router = APIRouter(prefix="/site-surveys", tags=["site_surveys"])
shadow_analyses_router = APIRouter(prefix="/shadow-analyses", tags=["shadow_analyses"])
risk_assessments_router = APIRouter(prefix="/risk-assessments", tags=["risk_assessments"])
weather_router = APIRouter(prefix="/weather", tags=["weather"])
solar_potential_router = APIRouter(prefix="/solar-potential", tags=["solar_potential"])
layouts_router = APIRouter(prefix="/layouts", tags=["layouts"])
components_router = APIRouter(prefix="/components", tags=["components"])
financial_router = APIRouter(prefix="/financial-models", tags=["financial_models"])


# ============================================================================
# Authentication Endpoints
# ============================================================================

@auth_router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db),
):
    """Register a new user."""
    return auth.register_user(db, user_data)


@auth_router.post("/login", response_model=schemas.Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Login with username and password."""
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth.create_user_token(user)
    return {"access_token": access_token, "token_type": "bearer"}


@auth_router.get("/me", response_model=schemas.UserResponse)
def get_current_user_info(
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get current user information."""
    return current_user


# ============================================================================
# User Management Endpoints
# ============================================================================

@users_router.get("/", response_model=List[schemas.UserResponse])
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_superuser),
):
    """List all users (superuser only)."""
    return crud.get_entities(db, models.User, skip, limit)


@users_router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get user by ID."""
    auth.require_user_access(user_id, current_user)

    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@users_router.patch("/{user_id}", response_model=schemas.UserResponse)
def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update user information."""
    auth.require_user_access(user_id, current_user)

    # If updating password, hash it
    update_data = user_update.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = auth.hash_password(update_data.pop("password"))

    user = crud.update_user(db, user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


# ============================================================================
# Project Management Endpoints
# ============================================================================

@projects_router.post("/", response_model=schemas.ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create a new project."""
    return crud.create_project(db, project, current_user.id)


@projects_router.get("/", response_model=List[schemas.ProjectResponse])
def list_projects(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """List projects for current user."""
    # Superusers can see all projects
    owner_id = None if current_user.is_superuser else current_user.id
    return crud.get_projects(db, skip, limit, owner_id, status)


@projects_router.get("/{project_id}", response_model=schemas.ProjectResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get project by ID."""
    auth.require_project_access(db, project_id, current_user)

    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@projects_router.patch("/{project_id}", response_model=schemas.ProjectResponse)
def update_project(
    project_id: int,
    project_update: schemas.ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update project."""
    auth.require_project_access(db, project_id, current_user)

    project = crud.update_project(db, project_id, project_update)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@projects_router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Delete project (soft delete)."""
    auth.require_project_access(db, project_id, current_user)

    if not crud.delete_project(db, project_id):
        raise HTTPException(status_code=404, detail="Project not found")


@projects_router.get("/{project_id}/export")
def export_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Export complete project data."""
    auth.require_project_access(db, project_id, current_user)

    project_data = crud.export_project(db, project_id)
    if not project_data:
        raise HTTPException(status_code=404, detail="Project not found")

    return project_data


# ============================================================================
# Site Survey Endpoints
# ============================================================================

@site_surveys_router.post("/", response_model=schemas.SiteSurveyResponse, status_code=status.HTTP_201_CREATED)
def create_site_survey(
    survey: schemas.SiteSurveyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create site survey."""
    auth.require_project_access(db, survey.project_id, current_user)
    return crud.create_site_survey(db, survey)


@site_surveys_router.get("/project/{project_id}", response_model=schemas.SiteSurveyResponse)
def get_site_survey(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get site survey for a project."""
    auth.require_project_access(db, project_id, current_user)

    survey = crud.get_site_survey(db, project_id)
    if not survey:
        raise HTTPException(status_code=404, detail="Site survey not found")

    return survey


@site_surveys_router.patch("/project/{project_id}", response_model=schemas.SiteSurveyResponse)
def update_site_survey(
    project_id: int,
    survey_update: schemas.SiteSurveyUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update site survey."""
    auth.require_project_access(db, project_id, current_user)

    survey = crud.update_site_survey(db, project_id, survey_update)
    if not survey:
        raise HTTPException(status_code=404, detail="Site survey not found")

    return survey


# ============================================================================
# Shadow Analysis Endpoints
# ============================================================================

@shadow_analyses_router.post("/", response_model=schemas.ShadowAnalysisResponse, status_code=status.HTTP_201_CREATED)
def create_shadow_analysis(
    analysis: schemas.ShadowAnalysisCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create shadow analysis."""
    auth.require_project_access(db, analysis.project_id, current_user)
    return crud.create_shadow_analysis(db, analysis)


@shadow_analyses_router.get("/project/{project_id}", response_model=List[schemas.ShadowAnalysisResponse])
def get_shadow_analyses(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get all shadow analyses for a project."""
    auth.require_project_access(db, project_id, current_user)
    return crud.get_shadow_analyses(db, project_id)


@shadow_analyses_router.get("/project/{project_id}/latest", response_model=schemas.ShadowAnalysisResponse)
def get_latest_shadow_analysis(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get latest shadow analysis for a project."""
    auth.require_project_access(db, project_id, current_user)

    analysis = crud.get_latest_shadow_analysis(db, project_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Shadow analysis not found")

    return analysis


# ============================================================================
# Risk Assessment Endpoints
# ============================================================================

@risk_assessments_router.post("/", response_model=schemas.RiskAssessmentResponse, status_code=status.HTTP_201_CREATED)
def create_risk_assessment(
    assessment: schemas.RiskAssessmentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create risk assessment."""
    auth.require_project_access(db, assessment.project_id, current_user)
    return crud.create_risk_assessment(db, assessment)


@risk_assessments_router.get("/project/{project_id}", response_model=schemas.RiskAssessmentResponse)
def get_risk_assessment(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get risk assessment for a project."""
    auth.require_project_access(db, project_id, current_user)

    assessment = crud.get_risk_assessment(db, project_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Risk assessment not found")

    return assessment


@risk_assessments_router.patch("/project/{project_id}", response_model=schemas.RiskAssessmentResponse)
def update_risk_assessment(
    project_id: int,
    assessment_update: schemas.RiskAssessmentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update risk assessment."""
    auth.require_project_access(db, project_id, current_user)

    assessment = crud.update_risk_assessment(db, project_id, assessment_update)
    if not assessment:
        raise HTTPException(status_code=404, detail="Risk assessment not found")

    return assessment


# ============================================================================
# Weather Data Endpoints
# ============================================================================

@weather_router.post("/", response_model=schemas.WeatherDataResponse, status_code=status.HTTP_201_CREATED)
def create_weather_data(
    weather: schemas.WeatherDataCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create weather data entry."""
    auth.require_project_access(db, weather.project_id, current_user)
    return crud.create_weather_data(db, weather)


@weather_router.get("/project/{project_id}", response_model=List[schemas.WeatherDataResponse])
def get_weather_data(
    project_id: int,
    data_source: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get weather data for a project."""
    auth.require_project_access(db, project_id, current_user)
    return crud.get_weather_data(db, project_id, data_source)


@weather_router.get("/project/{project_id}/latest", response_model=schemas.WeatherDataResponse)
def get_latest_weather_data(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get latest weather data for a project."""
    auth.require_project_access(db, project_id, current_user)

    weather = crud.get_latest_weather_data(db, project_id)
    if not weather:
        raise HTTPException(status_code=404, detail="Weather data not found")

    return weather


# ============================================================================
# Solar Potential Endpoints
# ============================================================================

@solar_potential_router.post("/", response_model=schemas.SolarPotentialResponse, status_code=status.HTTP_201_CREATED)
def create_solar_potential(
    potential: schemas.SolarPotentialCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create solar potential calculation."""
    auth.require_project_access(db, potential.project_id, current_user)
    return crud.create_solar_potential(db, potential)


@solar_potential_router.get("/project/{project_id}", response_model=schemas.SolarPotentialResponse)
def get_solar_potential(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get solar potential for a project."""
    auth.require_project_access(db, project_id, current_user)

    potential = crud.get_solar_potential(db, project_id)
    if not potential:
        raise HTTPException(status_code=404, detail="Solar potential not found")

    return potential


@solar_potential_router.patch("/project/{project_id}", response_model=schemas.SolarPotentialResponse)
def update_solar_potential(
    project_id: int,
    potential_update: schemas.SolarPotentialUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update solar potential."""
    auth.require_project_access(db, project_id, current_user)

    potential = crud.update_solar_potential(db, project_id, potential_update)
    if not potential:
        raise HTTPException(status_code=404, detail="Solar potential not found")

    return potential


# ============================================================================
# Layout Endpoints
# ============================================================================

@layouts_router.post("/", response_model=schemas.LayoutResponse, status_code=status.HTTP_201_CREATED)
def create_layout(
    layout: schemas.LayoutCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create layout design."""
    auth.require_project_access(db, layout.project_id, current_user)
    return crud.create_layout(db, layout)


@layouts_router.get("/project/{project_id}", response_model=List[schemas.LayoutResponse])
def get_layouts(
    project_id: int,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get layouts for a project."""
    auth.require_project_access(db, project_id, current_user)
    return crud.get_layouts(db, project_id, active_only)


@layouts_router.get("/{layout_id}", response_model=schemas.LayoutResponse)
def get_layout(
    layout_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get layout by ID."""
    layout = crud.get_layout(db, layout_id)
    if not layout:
        raise HTTPException(status_code=404, detail="Layout not found")

    auth.require_project_access(db, layout.project_id, current_user)
    return layout


@layouts_router.patch("/{layout_id}", response_model=schemas.LayoutResponse)
def update_layout(
    layout_id: int,
    layout_update: schemas.LayoutUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update layout."""
    layout = crud.get_layout(db, layout_id)
    if not layout:
        raise HTTPException(status_code=404, detail="Layout not found")

    auth.require_project_access(db, layout.project_id, current_user)
    return crud.update_layout(db, layout_id, layout_update)


@layouts_router.delete("/{layout_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_layout(
    layout_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Delete layout."""
    layout = crud.get_layout(db, layout_id)
    if not layout:
        raise HTTPException(status_code=404, detail="Layout not found")

    auth.require_project_access(db, layout.project_id, current_user)
    crud.delete_layout(db, layout_id)


# ============================================================================
# Component Endpoints
# ============================================================================

@components_router.post("/", response_model=schemas.ComponentResponse, status_code=status.HTTP_201_CREATED)
def create_component(
    component: schemas.ComponentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create component."""
    auth.require_project_access(db, component.project_id, current_user)
    return crud.create_component(db, component)


@components_router.get("/project/{project_id}", response_model=List[schemas.ComponentResponse])
def get_components(
    project_id: int,
    component_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get components for a project."""
    auth.require_project_access(db, project_id, current_user)
    return crud.get_components(db, project_id, component_type)


@components_router.patch("/{component_id}", response_model=schemas.ComponentResponse)
def update_component(
    component_id: int,
    component_update: schemas.ComponentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update component."""
    component = crud.get_component(db, component_id)
    if not component:
        raise HTTPException(status_code=404, detail="Component not found")

    auth.require_project_access(db, component.project_id, current_user)
    return crud.update_component(db, component_id, component_update)


@components_router.delete("/{component_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_component(
    component_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Delete component."""
    component = crud.get_component(db, component_id)
    if not component:
        raise HTTPException(status_code=404, detail="Component not found")

    auth.require_project_access(db, component.project_id, current_user)
    crud.delete_component(db, component_id)


# ============================================================================
# Financial Model Endpoints
# ============================================================================

@financial_router.post("/", response_model=schemas.FinancialModelResponse, status_code=status.HTTP_201_CREATED)
def create_financial_model(
    model: schemas.FinancialModelCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Create financial model."""
    auth.require_project_access(db, model.project_id, current_user)
    return crud.create_financial_model(db, model)


@financial_router.get("/project/{project_id}", response_model=schemas.FinancialModelResponse)
def get_financial_model(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Get financial model for a project."""
    auth.require_project_access(db, project_id, current_user)

    model = crud.get_financial_model(db, project_id)
    if not model:
        raise HTTPException(status_code=404, detail="Financial model not found")

    return model


@financial_router.patch("/project/{project_id}", response_model=schemas.FinancialModelResponse)
def update_financial_model(
    project_id: int,
    model_update: schemas.FinancialModelUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    """Update financial model."""
    auth.require_project_access(db, project_id, current_user)

    model = crud.update_financial_model(db, project_id, model_update)
    if not model:
        raise HTTPException(status_code=404, detail="Financial model not found")

    return model


# ============================================================================
# Include all routers in the main API router
# ============================================================================

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(projects_router)
api_router.include_router(site_surveys_router)
api_router.include_router(shadow_analyses_router)
api_router.include_router(risk_assessments_router)
api_router.include_router(weather_router)
api_router.include_router(solar_potential_router)
api_router.include_router(layouts_router)
api_router.include_router(components_router)
api_router.include_router(financial_router)


# ============================================================================
# Health Check
# ============================================================================

@api_router.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Health check endpoint."""
    return {
        "status": "healthy",
        "database": "connected",
    }
