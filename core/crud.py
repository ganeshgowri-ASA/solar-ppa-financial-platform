"""
CRUD operations for all database entities.

This module provides:
- Create, Read, Update, Delete operations
- Filtering and pagination
- Soft delete support
- Relationship management
- Data validation
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Type, TypeVar

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from core import models, schemas

# Generic type for models
ModelType = TypeVar("ModelType")


# Generic CRUD operations

def create_entity(db: Session, model: Type[ModelType], data: Dict[str, Any]) -> ModelType:
    """
    Generic create operation for any model.

    Args:
        db: Database session
        model: SQLAlchemy model class
        data: Dictionary of field values

    Returns:
        Created model instance
    """
    db_obj = model(**data)
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def get_entity(
    db: Session,
    model: Type[ModelType],
    entity_id: int,
    include_deleted: bool = False,
) -> Optional[ModelType]:
    """
    Generic get operation by ID.

    Args:
        db: Database session
        model: SQLAlchemy model class
        entity_id: Entity ID
        include_deleted: Include soft-deleted entities

    Returns:
        Model instance or None
    """
    query = db.query(model).filter(model.id == entity_id)

    # Handle soft delete if model has is_deleted field
    if hasattr(model, "is_deleted") and not include_deleted:
        query = query.filter(model.is_deleted == False)

    return query.first()


def get_entities(
    db: Session,
    model: Type[ModelType],
    skip: int = 0,
    limit: int = 100,
    filters: Optional[Dict[str, Any]] = None,
    include_deleted: bool = False,
) -> List[ModelType]:
    """
    Generic list operation with filtering and pagination.

    Args:
        db: Database session
        model: SQLAlchemy model class
        skip: Number of records to skip
        limit: Maximum number of records to return
        filters: Dictionary of field filters
        include_deleted: Include soft-deleted entities

    Returns:
        List of model instances
    """
    query = db.query(model)

    # Handle soft delete
    if hasattr(model, "is_deleted") and not include_deleted:
        query = query.filter(model.is_deleted == False)

    # Apply filters
    if filters:
        for field, value in filters.items():
            if hasattr(model, field):
                query = query.filter(getattr(model, field) == value)

    return query.offset(skip).limit(limit).all()


def update_entity(
    db: Session,
    db_obj: ModelType,
    update_data: Dict[str, Any],
) -> ModelType:
    """
    Generic update operation.

    Args:
        db: Database session
        db_obj: Existing model instance
        update_data: Dictionary of fields to update

    Returns:
        Updated model instance
    """
    for field, value in update_data.items():
        if hasattr(db_obj, field):
            setattr(db_obj, field, value)

    db.commit()
    db.refresh(db_obj)
    return db_obj


def delete_entity(
    db: Session,
    db_obj: ModelType,
    soft_delete: bool = True,
) -> bool:
    """
    Generic delete operation.

    Args:
        db: Database session
        db_obj: Model instance to delete
        soft_delete: Use soft delete if available

    Returns:
        True if deleted successfully
    """
    if soft_delete and hasattr(db_obj, "is_deleted"):
        db_obj.is_deleted = True
        db_obj.deleted_at = datetime.utcnow()
        db.commit()
    else:
        db.delete(db_obj)
        db.commit()

    return True


# User CRUD operations

def create_user(db: Session, user: schemas.UserCreate, hashed_password: str) -> models.User:
    """Create a new user."""
    db_user = models.User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        hashed_password=hashed_password,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user(db: Session, user_id: int) -> Optional[models.User]:
    """Get user by ID."""
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Get user by email."""
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    """Get user by username."""
    return db.query(models.User).filter(models.User.username == username).first()


def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate) -> Optional[models.User]:
    """Update user information."""
    db_user = get_user(db, user_id)
    if not db_user:
        return None

    update_data = user_update.model_dump(exclude_unset=True)
    return update_entity(db, db_user, update_data)


def update_user_last_login(db: Session, user_id: int) -> None:
    """Update user's last login timestamp."""
    db_user = get_user(db, user_id)
    if db_user:
        db_user.last_login = datetime.utcnow()
        db.commit()


# Project CRUD operations

def create_project(db: Session, project: schemas.ProjectCreate, owner_id: int) -> models.Project:
    """Create a new project."""
    project_data = project.model_dump()
    project_data["owner_id"] = owner_id
    return create_entity(db, models.Project, project_data)


def get_project(db: Session, project_id: int, include_deleted: bool = False) -> Optional[models.Project]:
    """Get project by ID."""
    return get_entity(db, models.Project, project_id, include_deleted)


def get_projects(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    owner_id: Optional[int] = None,
    status: Optional[str] = None,
) -> List[models.Project]:
    """Get list of projects with optional filters."""
    filters = {}
    if owner_id:
        filters["owner_id"] = owner_id
    if status:
        filters["status"] = status

    return get_entities(db, models.Project, skip, limit, filters)


def update_project(
    db: Session,
    project_id: int,
    project_update: schemas.ProjectUpdate,
) -> Optional[models.Project]:
    """Update project information."""
    db_project = get_project(db, project_id)
    if not db_project:
        return None

    update_data = project_update.model_dump(exclude_unset=True)
    return update_entity(db, db_project, update_data)


def delete_project(db: Session, project_id: int, soft_delete: bool = True) -> bool:
    """Delete project (soft delete by default)."""
    db_project = get_project(db, project_id)
    if not db_project:
        return False

    return delete_entity(db, db_project, soft_delete)


def create_project_version(db: Session, project_id: int, snapshot: Dict[str, Any], notes: Optional[str] = None) -> models.ProjectVersion:
    """Create a version snapshot of a project."""
    db_project = get_project(db, project_id)
    if not db_project:
        raise ValueError(f"Project {project_id} not found")

    version_data = {
        "project_id": project_id,
        "version_number": db_project.version,
        "snapshot": snapshot,
        "notes": notes,
    }

    # Increment project version
    db_project.version += 1
    db.commit()

    return create_entity(db, models.ProjectVersion, version_data)


# Site Survey CRUD operations

def create_site_survey(db: Session, survey: schemas.SiteSurveyCreate) -> models.SiteSurvey:
    """Create site survey."""
    return create_entity(db, models.SiteSurvey, survey.model_dump())


def get_site_survey(db: Session, project_id: int) -> Optional[models.SiteSurvey]:
    """Get site survey by project ID."""
    return db.query(models.SiteSurvey).filter(models.SiteSurvey.project_id == project_id).first()


def update_site_survey(
    db: Session,
    project_id: int,
    survey_update: schemas.SiteSurveyUpdate,
) -> Optional[models.SiteSurvey]:
    """Update site survey."""
    db_survey = get_site_survey(db, project_id)
    if not db_survey:
        return None

    update_data = survey_update.model_dump(exclude_unset=True)
    return update_entity(db, db_survey, update_data)


# Shadow Analysis CRUD operations

def create_shadow_analysis(db: Session, analysis: schemas.ShadowAnalysisCreate) -> models.ShadowAnalysis:
    """Create shadow analysis."""
    return create_entity(db, models.ShadowAnalysis, analysis.model_dump())


def get_shadow_analyses(db: Session, project_id: int) -> List[models.ShadowAnalysis]:
    """Get all shadow analyses for a project."""
    return db.query(models.ShadowAnalysis).filter(models.ShadowAnalysis.project_id == project_id).all()


def get_latest_shadow_analysis(db: Session, project_id: int) -> Optional[models.ShadowAnalysis]:
    """Get most recent shadow analysis for a project."""
    return (
        db.query(models.ShadowAnalysis)
        .filter(models.ShadowAnalysis.project_id == project_id)
        .order_by(models.ShadowAnalysis.analysis_date.desc())
        .first()
    )


# Risk Assessment CRUD operations

def create_risk_assessment(db: Session, assessment: schemas.RiskAssessmentCreate) -> models.RiskAssessment:
    """Create risk assessment."""
    return create_entity(db, models.RiskAssessment, assessment.model_dump())


def get_risk_assessment(db: Session, project_id: int) -> Optional[models.RiskAssessment]:
    """Get risk assessment by project ID."""
    return db.query(models.RiskAssessment).filter(models.RiskAssessment.project_id == project_id).first()


def update_risk_assessment(
    db: Session,
    project_id: int,
    assessment_update: schemas.RiskAssessmentUpdate,
) -> Optional[models.RiskAssessment]:
    """Update risk assessment."""
    db_assessment = get_risk_assessment(db, project_id)
    if not db_assessment:
        return None

    update_data = assessment_update.model_dump(exclude_unset=True)
    return update_entity(db, db_assessment, update_data)


# Weather Data CRUD operations

def create_weather_data(db: Session, weather: schemas.WeatherDataCreate) -> models.WeatherData:
    """Create weather data entry."""
    return create_entity(db, models.WeatherData, weather.model_dump())


def get_weather_data(db: Session, project_id: int, data_source: Optional[str] = None) -> List[models.WeatherData]:
    """Get weather data for a project."""
    query = db.query(models.WeatherData).filter(models.WeatherData.project_id == project_id)

    if data_source:
        query = query.filter(models.WeatherData.data_source == data_source)

    return query.all()


def get_latest_weather_data(db: Session, project_id: int) -> Optional[models.WeatherData]:
    """Get most recent weather data for a project."""
    return (
        db.query(models.WeatherData)
        .filter(models.WeatherData.project_id == project_id)
        .order_by(models.WeatherData.fetch_date.desc())
        .first()
    )


# Solar Potential CRUD operations

def create_solar_potential(db: Session, potential: schemas.SolarPotentialCreate) -> models.SolarPotential:
    """Create solar potential calculation."""
    return create_entity(db, models.SolarPotential, potential.model_dump())


def get_solar_potential(db: Session, project_id: int) -> Optional[models.SolarPotential]:
    """Get solar potential by project ID."""
    return db.query(models.SolarPotential).filter(models.SolarPotential.project_id == project_id).first()


def update_solar_potential(
    db: Session,
    project_id: int,
    potential_update: schemas.SolarPotentialUpdate,
) -> Optional[models.SolarPotential]:
    """Update solar potential."""
    db_potential = get_solar_potential(db, project_id)
    if not db_potential:
        return None

    update_data = potential_update.model_dump(exclude_unset=True)
    return update_entity(db, db_potential, update_data)


# Layout CRUD operations

def create_layout(db: Session, layout: schemas.LayoutCreate) -> models.Layout:
    """Create layout design."""
    return create_entity(db, models.Layout, layout.model_dump())


def get_layout(db: Session, layout_id: int) -> Optional[models.Layout]:
    """Get layout by ID."""
    return get_entity(db, models.Layout, layout_id)


def get_layouts(db: Session, project_id: int, active_only: bool = True) -> List[models.Layout]:
    """Get layouts for a project."""
    query = db.query(models.Layout).filter(models.Layout.project_id == project_id)

    if active_only:
        query = query.filter(models.Layout.is_active == True)

    return query.filter(models.Layout.is_deleted == False).all()


def update_layout(db: Session, layout_id: int, layout_update: schemas.LayoutUpdate) -> Optional[models.Layout]:
    """Update layout."""
    db_layout = get_layout(db, layout_id)
    if not db_layout:
        return None

    update_data = layout_update.model_dump(exclude_unset=True)
    return update_entity(db, db_layout, update_data)


def delete_layout(db: Session, layout_id: int) -> bool:
    """Delete layout (soft delete)."""
    db_layout = get_layout(db, layout_id)
    if not db_layout:
        return False

    return delete_entity(db, db_layout, soft_delete=True)


# Component CRUD operations

def create_component(db: Session, component: schemas.ComponentCreate) -> models.Component:
    """Create component."""
    return create_entity(db, models.Component, component.model_dump())


def get_component(db: Session, component_id: int) -> Optional[models.Component]:
    """Get component by ID."""
    return get_entity(db, models.Component, component_id)


def get_components(
    db: Session,
    project_id: int,
    component_type: Optional[str] = None,
) -> List[models.Component]:
    """Get components for a project."""
    query = db.query(models.Component).filter(models.Component.project_id == project_id)

    if component_type:
        query = query.filter(models.Component.component_type == component_type)

    return query.all()


def update_component(
    db: Session,
    component_id: int,
    component_update: schemas.ComponentUpdate,
) -> Optional[models.Component]:
    """Update component."""
    db_component = get_component(db, component_id)
    if not db_component:
        return None

    update_data = component_update.model_dump(exclude_unset=True)
    return update_entity(db, db_component, update_data)


def delete_component(db: Session, component_id: int) -> bool:
    """Delete component."""
    db_component = get_component(db, component_id)
    if not db_component:
        return False

    db.delete(db_component)
    db.commit()
    return True


# Financial Model CRUD operations

def create_financial_model(db: Session, model: schemas.FinancialModelCreate) -> models.FinancialModel:
    """Create financial model."""
    return create_entity(db, models.FinancialModel, model.model_dump())


def get_financial_model(db: Session, project_id: int) -> Optional[models.FinancialModel]:
    """Get financial model by project ID."""
    return db.query(models.FinancialModel).filter(models.FinancialModel.project_id == project_id).first()


def update_financial_model(
    db: Session,
    project_id: int,
    model_update: schemas.FinancialModelUpdate,
) -> Optional[models.FinancialModel]:
    """Update financial model."""
    db_model = get_financial_model(db, project_id)
    if not db_model:
        return None

    update_data = model_update.model_dump(exclude_unset=True)
    return update_entity(db, db_model, update_data)


# Audit Log operations

def create_audit_log(
    db: Session,
    user_id: Optional[int],
    action: str,
    entity_type: str,
    entity_id: Optional[int] = None,
    changes: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> models.AuditLog:
    """Create audit log entry."""
    log_data = {
        "user_id": user_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "changes": changes,
        "ip_address": ip_address,
        "user_agent": user_agent,
    }
    return create_entity(db, models.AuditLog, log_data)


def get_audit_logs(
    db: Session,
    entity_type: Optional[str] = None,
    entity_id: Optional[int] = None,
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[models.AuditLog]:
    """Get audit logs with filters."""
    query = db.query(models.AuditLog)

    if entity_type:
        query = query.filter(models.AuditLog.entity_type == entity_type)
    if entity_id:
        query = query.filter(models.AuditLog.entity_id == entity_id)
    if user_id:
        query = query.filter(models.AuditLog.user_id == user_id)

    return query.order_by(models.AuditLog.timestamp.desc()).offset(skip).limit(limit).all()


# Project Export

def export_project(db: Session, project_id: int) -> Optional[Dict[str, Any]]:
    """
    Export complete project data including all related entities.

    Args:
        db: Database session
        project_id: Project ID to export

    Returns:
        Dictionary with all project data or None if project not found
    """
    project = get_project(db, project_id)
    if not project:
        return None

    # Convert to dict using Pydantic
    project_dict = schemas.ProjectResponse.model_validate(project).model_dump()

    # Get all related data
    site_survey = get_site_survey(db, project_id)
    shadow_analyses = get_shadow_analyses(db, project_id)
    risk_assessment = get_risk_assessment(db, project_id)
    weather_data = get_weather_data(db, project_id)
    solar_potential = get_solar_potential(db, project_id)
    layouts = get_layouts(db, project_id, active_only=False)
    components = get_components(db, project_id)
    financial_model = get_financial_model(db, project_id)

    return {
        "project": project_dict,
        "site_survey": schemas.SiteSurveyResponse.model_validate(site_survey).model_dump() if site_survey else None,
        "shadow_analyses": [schemas.ShadowAnalysisResponse.model_validate(a).model_dump() for a in shadow_analyses],
        "risk_assessment": schemas.RiskAssessmentResponse.model_validate(risk_assessment).model_dump() if risk_assessment else None,
        "weather_data": [schemas.WeatherDataResponse.model_validate(w).model_dump() for w in weather_data],
        "solar_potential": schemas.SolarPotentialResponse.model_validate(solar_potential).model_dump() if solar_potential else None,
        "layouts": [schemas.LayoutResponse.model_validate(l).model_dump() for l in layouts],
        "components": [schemas.ComponentResponse.model_validate(c).model_dump() for c in components],
        "financial_model": schemas.FinancialModelResponse.model_validate(financial_model).model_dump() if financial_model else None,
    }
